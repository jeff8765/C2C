## HzGrow.py - Horizons patch 16.1 "Sun Room" (r16-census, 2026-12-08): the ONE-TIME pass that lays the Sun room into a
## game whose map the engine (rebuilt19) grew from 164 x 164 to 188 x 164 while the save was read.
##
## Contract: HorizonsDev\content\r16\grow\INTERFACE_GROW.md section 3. Rule: Contrib\HzSolLayout.py (shared with the
## map script C2C_Sol.py revision 5). Design: grow\LAYOUT_SUNROOM.md + decision 28. Build paper grow\layout\LAYOUT_BUILD.md.
##
## THE HOOK. <events module="HzGrow"/> in Assets\Config\init.xml, in the fence "horizons-sunroom", BEFORE every other
## Horizons events module: BUG calls the handlers of an event in registration order (BugEventManager.py 195-207,
## 299-305), so this module's OnLoad / BeginGameTurn / BeginActivePlayerTurn handlers run before any other Horizons
## module reads its plot-indexed records. HzGrowRemap (r16-py) registers nothing; it is called from here.
##
## THE PASS (once per game; its record is SdToolKit ("Horizons", "sunroom")):
##   1. tests: map script C2C_Sol, grid 188 x 164, record not done. A game being STARTED is marked "new" at GameStart
##      (a new game is never a grown save); a loaded game without a record whose new Sun centre (169, 70) already is
##      TERRAIN_SUN was laid out by the v5 script: "new" as well. Nothing else is ever marked new.
##   2. HzGrowRemap.remapAll(164, 164, 188) - the grid IS wider, painted or not; any entry not ok: STOP before any plot
##      is written, retry at the next load;
##   3. refusal (nothing painted) while the round-16 record ("Horizons", "sunward") holds a field or a quarry;
##   4. the old layout is proven against the map (the Earth option of the save first, then the two others);
##   5. the painting, in HzSolLayout.Room.paintPlan() order: copies of Venus and Mercury (the old discs are read and
##      kept in the record first), the bands, features / rocks / resources, the new Sun, the old Sun cleared, rings 1-3
##      cleaned. EVERY write goes through the rule-11 guard (_free): never a city plot or one of its 8 neighbours, never
##      an owned or improved plot, never a plot with a unit. Skipped plots are kept in the record and painted at later
##      loads (bands without random features);
##   6. HzGrowRemap.afterPaint();
##   7. the done flag ("st" = "done"), or "pend" while skipped plots are left.
## Review 16.1 (grow\REVIEW_161.md): the refusal is tested only before the painting began (G1); "pend" also while an
## afterPaint entry is not ok (G2); a retry leaves plots that carry the swarm's features since (G3); a copy waits while
## its source plot cannot be cleared (G4).
## Safe to run twice: a done game is never touched again; an interrupted pass resumes from its record (the copies are
## taken from the record, never re-read from plots that may be cleared already).
##
## Defensive: every entry point catches its own exceptions; the first failure of each goes to PythonErr.log; the log of
## the pass is kept in the record (last 200 lines) and written to PythonDbg.log.
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all().

from CvPythonExtensions import *
import sys

VERSION = 1
RECORD_MOD = "Horizons"
RECORD_KEY = "sunroom"
SUNWARD_KEY = "sunward"
OLD_W = 164
NEW_W = 188
GRID_H = 164
LOG_MAX = 200

# what each kind of plot is painted with (C2C_Sol.py revision 4, BACKGROUND, lines 805-810)
BACKGROUND = {4: "TERRAIN_INNER_SOLAR_SYSTEM", 5: "TERRAIN_INNER_SOLAR_SYSTEM", 6: "TERRAIN_INNER_SOLAR_SYSTEM",
	7: "TERRAIN_OUTER_SOLAR_SYSTEM", 8: "TERRAIN_TRANSNEPTUNIAN_SPACE", 9: "TERRAIN_TRANSNEPTUNIAN_SPACE"}
# the script's own shares (C2C_Sol.py revision 4, lines 811-814 and 985-995)
ASTEROID_SURFACE_PERMILLE = 15
MIN_ASTEROID_SURFACE = 6
KBO_PAIR_PERCENT = 3
MIN_KBO_PAIRS = 1
NEA_PERCENT = 5
MIN_NEA = 4
BELT_PERCENT = 16
MIN_BELT = 8
OUTER_ASTEROID_PERCENT = 1
MIN_OUTER_ASTEROIDS = 4
TNO_ASTEROID_PERCENT = 5
MIN_TNO_ASTEROIDS = 4
SEDNOID_PERCENT = 2
SPACE_VARIETY = 0

_errors = []
_session = {"decided": False}


# ---------------------------------------------------------------------------------------------- 1. small helpers
def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzGrow: %s failed (%s: %s) - nothing more is done now; further failures of it are not logged\n"
			% (where, getattr(t, "__name__", t), v))
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


def _say(rec, line):
	try:
		sys.stdout.write("HzGrow: %s\n" % line)
	except:
		pass
	if rec is not None:
		l = rec.get("log")
		if l is None:
			l = []
			rec["log"] = l
		l.append(line)
		if len(l) > LOG_MAX:
			del l[0:len(l) - LOG_MAX]


def _tell(text):
	"one message to the player"
	try:
		CyInterface().addImmediateMessage(text, "")
	except:
		pass


def _load():
	import SdToolKit
	rec = SdToolKit.sdGetGlobal(RECORD_MOD, RECORD_KEY)
	if rec is None or type(rec) != type({}):
		rec = {}
	return rec


def _store(rec):
	import SdToolKit
	SdToolKit.sdSetGlobal(RECORD_MOD, RECORD_KEY, rec)


def _isSol(map):
	try:
		s = str(map.getMapScriptName())
	except:
		return False
	s = s.replace("\\", "/").split("/")[-1].lower()
	if s.find(".") >= 0:
		s = s[:s.find(".")]
	return s == "c2c_sol"


def _ids(names, getter):
	out = {}
	for s in names:
		out[s] = getter(s)
	return out


def _randInt(rand, n):
	if n <= 1:
		return 0
	if n <= 65535:
		return rand.get(n, "HzGrow")
	return (rand.get(65535, "HzGrow") * 65535 + rand.get(65535, "HzGrow")) % n


def _shuffled(l, rand):
	"a copy of l in random order (map RNG)"
	l = l[:]
	n = len(l)
	for k in range(n):
		j = k + _randInt(rand, n - k)
		t = l[j]
		l[j] = l[k]
		l[k] = t
	return l


# ---------------------------------------------------------------------------------------------- 2. the guard
def _free(map, W, H, x, y):
	"""Rule 11: never a city plot or one of its 8 neighbours, never an owned or improved plot, never under a unit."""
	p = map.plot(x, y)
	if p.isCity() or p.getOwner() != -1 or p.getImprovementType() != -1 or p.getNumUnits() > 0:
		return False
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx == 0 and dy == 0:
				continue
			xx = x + dx
			yy = y + dy
			if xx < 0 or yy < 0 or xx >= W or yy >= H:
				continue
			if map.plot(xx, yy).isCity():
				return False
	return True


# ---------------------------------------------------------------------------------------------- 3. the events
def onGameStart(argsList):
	"""A game being started is never a grown save: on a C2C_Sol map the record says 'new' at once."""
	try:
		map = CyMap()
		if not _isSol(map):
			return
		rec = _load()
		if rec.get("st"):
			return
		rec.update({"v": VERSION, "st": "new", "n": 0, "pend": [],
			"how": "GameStart (grid %d x %d, %d custom map options)" % (map.getGridWidth(), map.getGridHeight(),
			map.getNumCustomMapOptions())})
		_say(rec, "new game on a C2C_Sol map: already laid out by the map script, nothing to paint")
		_store(rec)
		_session["decided"] = True
	except:
		_log("GameStart")


def onLoad(argsList):
	_session["decided"] = False
	_attempt("load")


def onPulse(argsList):
	if not _session["decided"]:
		_attempt("first turn pulse")


def _attempt(sWhen):
	try:
		try:
			if not CyGame().isFinalInitialized():
				return		# the first turn pulse tries again
		except:
			pass
		_session["decided"] = True
		run(sWhen)
	except:
		_session["decided"] = False		# an exception left the attempt: the first turn pulse tries again
		_log("pass (%s)" % sWhen)


class HzGrow:
	"""BUG <events module="HzGrow"/>: created once with the event manager (init.xml, BEFORE the other Horizons modules)."""

	def __init__(self, eventManager):
		for ev, fn in (("OnLoad", onLoad), ("GameStart", onGameStart), ("BeginGameTurn", onPulse),
				("BeginActivePlayerTurn", onPulse)):
			try:
				eventManager.addEventHandler(ev, fn)
			except:
				_log("register %s" % ev)


# ---------------------------------------------------------------------------------------------- 4. the pass
def status():
	"(state, record) for the bench and the History screen; never raises"
	try:
		rec = _load()
		return (rec.get("st", ""), rec)
	except:
		return ("", {})


def run(sWhen="call"):
	"""The pass (see the header). Returns the state it left: '' (not a grown Sol game), 'new', 'done', 'pend',
	'refused', 'stopped'."""
	map = CyMap()
	if not _isSol(map):
		return ""
	W = map.getGridWidth()
	H = map.getGridHeight()
	if W != NEW_W or H != GRID_H:
		return ""
	rec = _load()
	st = rec.get("st", "")
	if st == "done" or st == "new":
		return st
	try:
		import HzSolLayout as L
	except:
		_log("import HzSolLayout")
		return "stopped"
	if (OLD_W, NEW_W - OLD_W) != tuple(L.GROW):
		_say(rec, "HzSolLayout.GROW %s is not (164, 24): nothing done" % (L.GROW,))
		_store(rec)
		return "stopped"
	rec["v"] = VERSION
	rec["n"] = rec.get("n", 0) + 1
	gc = CyGlobalContext()
	T = _ids(("TERRAIN_SUN", "TERRAIN_MERCURY", "TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM",
		"TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_ASTEROID_SURFACE", "TERRAIN_KUIPER_BELT_OBJECT", "TERRAIN_VENUS"),
		gc.getInfoTypeForString)
	for s in ("TERRAIN_SUN", "TERRAIN_MERCURY", "TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM",
			"TERRAIN_TRANSNEPTUNIAN_SPACE"):
		if T[s] < 0:
			_say(rec, "%s is not in the game: nothing done" % s)
			rec["st"] = "stopped"
			_store(rec)
			return "stopped"

	if not st:
		# (b) of the contract: already laid out by the v5 script? (the Sun's place is the same for the three options)
		for o in (0, 1, 2):
			(sx, sy, rS) = L.place(OLD_W, NEW_W - OLD_W, o)[0]
			if map.plot(sx, sy).getTerrainType() == T["TERRAIN_SUN"]:
				rec.update({"v": VERSION, "st": "new", "pend": [],
					"how": "load: the new Sun's centre (%d, %d) is TERRAIN_SUN" % (sx, sy)})
				_say(rec, "this map already has the Sun room (made by the v5 map script): nothing to paint")
				_store(rec)
				return "new"

	# 2. the records first: the grid IS wider now, whether or not the room gets painted
	try:
		import HzGrowRemap
		lRes = HzGrowRemap.remapAll(OLD_W, GRID_H, NEW_W)
	except:
		_log("HzGrowRemap.remapAll")
		lRes = [("HzGrowRemap", 0, False, "missing or raised an exception")]
	bad = []
	for t in lRes:
		try:
			(sName, iEntries, bOk, sNote) = t
		except:
			bad.append("%r" % (t,))
			continue
		_say(rec, "remap %s: %s entries, %s %s" % (sName, iEntries, bOk and "ok" or "NOT OK", sNote))
		if not bOk:
			bad.append(sName)
	if bad:
		rec["st"] = "stopped"
		_say(rec, "%s: STOPPED before painting - records not remapped: %s" % (sWhen, ", ".join([str(b) for b in bad])))
		_store(rec)
		_tell("Sun Room: some records of this game could not be moved to the wider map (%s); nothing was painted. "
			"It is tried again at the next load." % ", ".join([str(b) for b in bad]))
		return "stopped"

	# 3. refusal: the swarm stands on the old Sun (the records are remapped all the same). Only before the painting
	# began (review 16.1, REVIEW_161 G1): once the room is painted, afterPaint restarts the swarm's search on the NEW
	# Sun, so fields seen at a later retry ("pend", "painting") stand on the new Sun - no reason to refuse.
	sw = None
	if st in ("", "refused", "stopped") and not rec.get("copy"):
		try:
			import SdToolKit
			sw = SdToolKit.sdGetGlobal(RECORD_MOD, SUNWARD_KEY)
		except:
			sw = None
	if type(sw) == type({}) and (sw.get("f") or sw.get("q")):
		rec["st"] = "refused"
		_say(rec, "%s: refused - the round-16 record holds %d fields and %d quarries on the old Sun"
			% (sWhen, len(sw.get("f") or {}), len(sw.get("q") or {})))
		_store(rec)
		_tell("Sun Room: this game's Dyson swarm has already begun around the old Sun, so the new Sun was NOT laid out. "
			"The map keeps its extra columns unpainted.")
		return "refused"

	# 4. the old layout, proven against the map (first attempt only: later ones go by the record)
	if st in ("", "refused", "stopped") and not rec.get("copy"):
		opt = _proveOld(L, map, T, rec)
		if opt < 0:
			rec["st"] = "stopped"
			_store(rec)
			_tell("Sun Room: the old Sun, Mercury or Venus are not where the map script put them - the new room was NOT "
				"laid out (see PythonDbg.log). It is tried again at the next load.")
			return "stopped"
		rec["opt"] = opt
	opt = rec.get("opt", 0)

	# 5. the painting
	room = L.Room(OLD_W, NEW_W - OLD_W, opt)
	if st == "pend":
		lPend = rec.get("pend") or []
		(nDone, lSkip) = paint(L, room, map, T, rec, lPend)
		_say(rec, "%s: %d pending plots painted, %d still skipped" % (sWhen, nDone, len(lSkip)))
	else:
		(nDone, lSkip) = paint(L, room, map, T, rec, None)
		_say(rec, "%s: painted %d plots, %d skipped by the guard" % (sWhen, nDone, len(lSkip)))
	rec["pend"] = lSkip

	# 6. Earthworks' (and the swarm's) rescan. Review 16.1 (REVIEW_161 G2): an entry that is not ok (Deep Time's
	# baseline not re-frozen, the swarm's search not restarted) keeps the pass open - "pend", retried at the next load
	# (afterPaint may run again: each of its steps is safe twice). A result that is not a list counts as ok.
	bAfterOk = True
	try:
		import HzGrowRemap
		lAfter = HzGrowRemap.afterPaint()
		if type(lAfter) == type([]):
			for t in lAfter:
				try:
					if not t[2]:
						bAfterOk = False
						_say(rec, "afterPaint %s NOT OK: %s" % (t[0], t[3]))
				except:
					bAfterOk = False
	except:
		bAfterOk = False
		_log("HzGrowRemap.afterPaint")
		_say(rec, "HzGrowRemap.afterPaint failed (see PythonErr.log)")

	# 7. the flag
	if lSkip:
		rec["st"] = "pend"
		_tell("Sun Room: the new Sun, Mercury and Venus are laid out; %d plots next to units, cities or borders were left "
			"and are painted at a later load." % len(lSkip))
	elif not bAfterOk:
		if not rec.get("toldDone"):
			_tell("Sun Room: the map has grown east - the new, larger Sun stands there with Mercury and Venus beside it.")
			rec["toldDone"] = 1
		rec["st"] = "pend"
		_say(rec, "%s: painted, but afterPaint is not complete - tried again at the next load" % sWhen)
	else:
		rec["st"] = "done"
		if "copy" in rec:
			del rec["copy"]
		if "res" in rec:
			del rec["res"]
		if not rec.get("toldDone"):
			_tell("Sun Room: the map has grown east - the new, larger Sun stands there with Mercury and Venus beside it.")
			rec["toldDone"] = 1
	_store(rec)
	return rec["st"]


def _proveOld(L, map, T, rec):
	"""The Earth option whose revision-4 layout is the map's: every old Sun plot TERRAIN_SUN and no other TERRAIN_SUN in
	the square, Mercury's plots TERRAIN_MERCURY, Venus' plots a Venus terrain. -1 if no option fits."""
	gc = CyGlobalContext()
	N = OLD_W
	tSun = T["TERRAIN_SUN"]
	lSun = []
	for y in range(N):
		for x in range(N):
			if map.plot(x, y).getTerrainType() == tSun:
				lSun.append(y * N + x)
	lSun.sort()
	try:
		iSaved = int(map.getCustomMapOption(0))
	except:
		iSaved = -1
	lTry = []
	if iSaved in (0, 1, 2):
		lTry.append(iSaved)
	for o in (0, 1, 2):
		if not o in lTry:
			lTry.append(o)
	venusNames = {}
	for t in range(gc.getNumTerrainInfos()):
		if gc.getTerrainInfo(t).getType().find("VENUS") >= 0:
			venusNames[t] = 1
	for o in lTry:
		g = L.SolGeometry(N, N, o)
		lOld = g.bodyPlots["SUN"][:]
		lOld.sort()
		if lOld != lSun:
			continue
		bOk = True
		for i in g.bodyPlots["MERCURY"]:
			if map.plot(i % N, i // N).getTerrainType() != T["TERRAIN_MERCURY"]:
				bOk = False
		for i in g.bodyPlots["VENUS"]:
			if not map.plot(i % N, i // N).getTerrainType() in venusNames:
				bOk = False
		if bOk:
			_say(rec, "old layout proven: Earth option %d (saved value %d), old Sun %d plots" % (o, iSaved, len(lSun)))
			return o
	_say(rec, "old layout NOT proven: %d TERRAIN_SUN plots in the square, saved Earth option %d, none of the three "
		"layouts matches" % (len(lSun), iSaved))
	return -1


# ---------------------------------------------------------------------------------------------- 5. the painting
def paint(L, room, map, T, rec, lOnly):
	"""Write the plan (all of it, or only the plot indices in lOnly - a later load's retry). Returns (plots written,
	[skipped indices])."""
	gc = CyGlobalContext()
	W = room.W
	H = room.H
	N = room.N
	plan = room.paintPlan()
	rings = room.rings()
	rand = CyGame().getMapRand()
	ePlot = {0: PlotTypes.PLOT_PEAK, 1: PlotTypes.PLOT_HILLS, 2: PlotTypes.PLOT_LAND, 3: PlotTypes.PLOT_OCEAN}
	only = None
	if lOnly is not None:
		only = {}
		for i in lOnly:
			only[i] = 1

	# the copies and the resource census are taken ONCE and kept in the record (a resumed pass uses them)
	copy = rec.get("copy")
	if copy is None:
		copy = {}
		for (i, role, k, b, s) in plan:
			if s >= 0:
				p = map.plot(s % W, s // W)
				copy[i] = (int(p.getPlotType()), int(p.getTerrainType()), int(p.getFeatureType()),
					int(p.getFeatureVariety()), int(p.getBonusType(-1)), str(p.getScriptData()))
		rec["copy"] = copy
		rec["res"] = _census(room, map)
		rec["st"] = "painting"
		_store(rec)
	res = rec.get("res") or []

	# review 16.1 (REVIEW_161 G3): a retry leaves a plot that carries one of the swarm's features (a field or a berth
	# laid on the new Sun's ring since the painting) as it is - dropped from the retry, never written
	swFeat = {}
	if only is not None:
		try:
			for f in range(gc.getNumFeatureInfos()):
				if gc.getFeatureInfo(f).getType().startswith("FEATURE_HZ_SW_"):
					swFeat[f] = 1
		except:
			swFeat = {}

	nDone = 0
	lSkip = []
	lKept = []
	stripBand = {}		# kind -> [index] of painted band plots in the new columns (for the resources)
	featCand = {}		# kind -> [index] of painted band plots outside rings 1-3 (for the features)
	for (i, role, k, b, s) in plan:
		if only is not None and not i in only:
			continue
		x = i % W
		y = i // W
		if not _free(map, W, H, x, y):
			lSkip.append(i)
			continue
		# review 16.1 (REVIEW_161 G4): a copy waits while its SOURCE plot cannot be cleared (a unit, a border, a city
		# beside it) - else the body, its natural wonder and its resource would stand twice. A source already
		# painted by an earlier pass (not in this retry) no longer holds anything: the copy goes ahead.
		if (role == "venus" or role == "mercury") and s >= 0 and (only is None or s in only) and \
				not _free(map, W, H, s % W, s // W):
			lSkip.append(i)
			continue
		p = map.plot(x, y)
		if swFeat and p.getFeatureType() in swFeat:
			lKept.append(i)
			continue
		if role == "venus" or role == "mercury":
			c = copy.get(i)
			if c is None:
				lSkip.append(i)
				continue
			(iPt, iTer, iFeat, iVar, iBonus, sData) = c
			_write(p, ePlot, iPt, iTer, iFeat, iVar)
			if p.getBonusType(-1) != iBonus:
				p.setBonusType(iBonus)
			if p.getScriptData() != sData:
				p.setScriptData(sData)
		elif role == "mercury_rim" or role == "venus_rim":
			t = T["TERRAIN_MERCURY"]
			if role == "venus_rim" and T["TERRAIN_VENUS"] >= 0:
				t = T["TERRAIN_VENUS"]
			_write(p, ePlot, 2, t, -1, 0)
			_noBonus(p)
		elif role == "sun":
			_write(p, ePlot, 2, T["TERRAIN_SUN"], -1, 0)
			_noBonus(p)
		elif role == "clean":
			if p.getFeatureType() != -1:
				p.setFeatureType(-1, 0)
			_noBonus(p)
		else:	# band, old_disc, old_sun: the band's own space
			_write(p, ePlot, 2, T[BACKGROUND[k]], -1, 0)
			iBonus = p.getBonusType(-1)
			if iBonus >= 0:
				if x >= N or role == "old_sun" or i in rings or not p.canHaveBonus(iBonus, False):
					p.setBonusType(-1)
			if role == "old_disc" and p.getScriptData() != "":
				p.setScriptData("")		# it moved with the copy
			if not i in rings:
				if not k in featCand:
					featCand[k] = []
				featCand[k].append(i)
			if role == "band" and x >= N:
				if not k in stripBand:
					stripBand[k] = []
				stripBand[k].append(i)
			if only is not None and k == L.K_OORT:
				_feature(p, gc.getInfoTypeForString("FEATURE_OORT_CLOUD"))	# a retry lays only the cloud
		nDone += 1

	if lKept:
		rec["kept"] = (rec.get("kept") or []) + lKept
		_say(rec, "%d pending plots carry the swarm's features now - left as they are: %s" % (len(lKept),
			", ".join([str(i) for i in lKept[:20]])))
	if only is None:
		planned = {}
		for t in plan:
			planned[t[0]] = 1
		_features(L, room, map, T, rand, featCand, planned, rec)
		_resources(room, map, rand, res, stripBand, rings, rec)
	return (nDone, lSkip)


def _write(p, ePlot, iPt, iTer, iFeat, iVar):
	if p.getFeatureType() != -1:
		p.setFeatureType(-1, 0)
	if int(p.getPlotType()) != iPt:
		p.setPlotType(ePlot[iPt], True, True)
	if p.getTerrainType() != iTer:
		p.setTerrainType(iTer, True, True)
	if iFeat >= 0:
		p.setFeatureType(iFeat, iVar)


def _noBonus(p):
	if p.getBonusType(-1) != -1:
		p.setBonusType(-1)


def _feature(p, iFeature):
	if iFeature >= 0 and p.getFeatureType() == -1 and p.canHaveFeature(iFeature):
		p.setFeatureType(iFeature, SPACE_VARIETY)
		return 1
	return 0


def _scatter(map, W, l, iFeature, iCount, rand):
	if iFeature < 0 or iCount <= 0:
		return 0
	n = 0
	for i in _shuffled(l, rand):
		if n >= iCount:
			break
		n += _feature(map.plot(i % W, i // W), iFeature)
	return n


def _features(L, room, map, T, rand, featCand, planned, rec):
	"""The script's shares on the painted band plots of each kind (rings 1-3 excluded): belt rocks up to the whole belt's
	quota, asteroids, Kuiper-belt pairs, sednoids, the Oort cloud on every Oort plot."""
	gc = CyGlobalContext()
	W = room.W
	fAst = gc.getInfoTypeForString("FEATURE_ASTEROIDS")
	fOort = gc.getInfoTypeForString("FEATURE_OORT_CLOUD")
	fSed = gc.getInfoTypeForString("FEATURE_SEDNOID")
	out = {}
	# belt rocks: the script's quota for the WHOLE belt, less the rocks the untouched belt keeps
	lBelt = featCand.get(L.K_BELT, [])
	tRock = T["TERRAIN_ASTEROID_SURFACE"]
	if tRock >= 0 and lBelt:
		iBeltAll = 0
		iKept = 0
		for i in range(W * room.H):
			if room.kind[i] == L.K_BELT:
				iBeltAll += 1
				if not i in planned and map.plot(i % W, i // W).getTerrainType() == tRock:
					iKept += 1
		iQuota = max(MIN_ASTEROID_SURFACE, (iBeltAll * ASTEROID_SURFACE_PERMILLE) // 1000)
		iNew = max(0, iQuota - iKept)
		lRocks = _shuffled(lBelt, rand)[:iNew]
		for i in lRocks:
			map.plot(i % W, i // W).setTerrainType(tRock, True, True)
		out["rocks"] = "%d new (quota %d for %d belt plots, %d kept)" % (len(lRocks), iQuota, iBeltAll, iKept)
	l = featCand.get(L.K_NEA, [])
	out["nea asteroids"] = _scatter(map, W, l, fAst, max(MIN_NEA, (len(l) * NEA_PERCENT) // 100), rand)
	out["belt asteroids"] = _scatter(map, W, lBelt, fAst, max(MIN_BELT, (len(lBelt) * BELT_PERCENT) // 100), rand)
	l = featCand.get(L.K_OUTER, [])
	out["outer asteroids"] = _scatter(map, W, l, fAst, max(MIN_OUTER_ASTEROIDS, (len(l) * OUTER_ASTEROID_PERCENT) // 100), rand)
	l = featCand.get(L.K_TNO, [])
	tKBO = T["TERRAIN_KUIPER_BELT_OBJECT"]
	if tKBO >= 0 and l:
		tno = {}
		for i in l:
			tno[i] = 1
		iPairs = max(MIN_KBO_PAIRS, (len(l) * KBO_PAIR_PERCENT) // 100)
		n = 0
		for i in _shuffled(l, rand)[:iPairs]:
			map.plot(i % W, i // W).setTerrainType(tKBO, True, True)
			n += 1
			if (i % W) + 1 < W and (i + 1) in tno:
				map.plot((i + 1) % W, (i + 1) // W).setTerrainType(tKBO, True, True)
				n += 1
		out["kuiper pairs"] = "%d pairs, %d plots" % (iPairs, n)
	out["tno asteroids"] = _scatter(map, W, l, fAst, max(MIN_TNO_ASTEROIDS, (len(l) * TNO_ASTEROID_PERCENT) // 100), rand)
	if l:
		out["sednoids"] = _scatter(map, W, l, fSed, max(1, (len(l) * SEDNOID_PERCENT) // 100), rand)
	l = featCand.get(L.K_OORT, [])
	out["oort cloud"] = _scatter(map, W, l, fOort, len(l), rand)
	keys = list(out.keys())
	keys.sort()
	_say(rec, "features: " + ", ".join(["%s %s" % (k, out[k]) for k in keys]))


def _census(room, map):
	"""[(bonus, plots, [kinds])]: every bonus type on the old map's space plots (band kinds, no body) before painting."""
	N = room.N
	W = room.W
	d = {}
	for y in range(N):
		for x in range(N):
			k = room.oldKind[y * N + x]
			if k < 4 or k > 9:
				continue
			b = map.plot(x, y).getBonusType(-1)
			if b < 0:
				continue
			if not b in d:
				d[b] = [0, {}]
			d[b][0] += 1
			d[b][1][k] = 1
	out = []
	keys = list(d.keys())
	keys.sort()
	for b in keys:
		kinds = list(d[b][1].keys())
		kinds.sort()
		out.append((b, d[b][0], kinds))
	return out


def _resources(room, map, rand, res, stripBand, rings, rec):
	"""Per bonus type of the old space: round(count x new plots / old plots) on random painted plots of the new columns
	of a band where that type stands today, wherever canHaveBonus allows (dropped otherwise)."""
	W = room.W
	nNew = room.k * room.H
	nOld = room.N * room.N
	iAsked = 0
	iPut = 0
	used = {}
	for (b, iCount, kinds) in res:
		n = int(floor(iCount * nNew / float(nOld) + 0.5))
		if n <= 0:
			continue
		iAsked += n
		lCand = []
		for k in kinds:
			for i in stripBand.get(k, []):
				if not i in rings:
					lCand.append(i)
		lCand.sort()
		m = 0
		for i in _shuffled(lCand, rand):
			if m >= n:
				break
			if i in used:
				continue
			p = map.plot(i % W, i // W)
			if p.getBonusType(-1) == -1 and p.canHaveBonus(b, False):
				p.setBonusType(b)
				used[i] = 1
				m += 1
		iPut += m
	_say(rec, "resources in the new columns: %d placed of %d by the old map's shares (%d types)" % (iPut, iAsked, len(res)))


def floor(f):
	i = int(f)
	if i > f:
		i -= 1
	return i
