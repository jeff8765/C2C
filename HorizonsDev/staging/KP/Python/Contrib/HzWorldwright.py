## HzWorldwright.py - Horizons pack, round 12 "Worldwright", Act I "Earthworks", batch KP: what a civilization has
## done to the map (counters and hidden marker buildings), the one-time repair after load on engine rebuilt15, the
## automation default of the new works, the paced terraforming of Mars, the Moon and Venus, and the story pacer of the
## round-12 stories (batch KE).
##
## Installed as Assets\Python\Contrib\HzWorldwright.py with its generated tables HzWorldwrightData.py (never edited by
## hand: HorizonsDev\staging\KP\_work\gen_kp.py). Callers (staging\KP\_work\INSTALL_KP.md):
##   * BUG: one line <events module="HzWorldwright"/> in Assets\Config\init.xml (the History screen's route, decision
##     4) - the class HzWorldwright below registers the game events it needs. No edit of CvEventManager.py: BUG's
##     addEventHandler also adds an event that CvEventManager's map leaves commented out (unitBuildImprovement).
##   * the DLL: PythonCanDo hzWorldwrightStoryTurn of KE's story triggers -> a wrapper in
##     EntryPoints\CvRandomEventInterface.py (fenced "# horizons-worldwright begin / end") -> storyTurn().
##
## 1. THE WORKS. rebuilt15 (rc1) posts "mapWorkCompleted" [iBuild, iPlayer, iX, iY] once per finished iRiverChannel /
## PlotTypeChange build, after the map changed and BEFORE "unitBuildImprovement" (ENGINE_BUILD_R15 4): (iX, iY) is the
## plot of the work, iPlayer its owner after the change. That is the source (DECISIONS_R12 18.7):
##   channel  the plot now has exactly one river side (E5: none before) -> edge key plot x 4 + side
##   flood / reclaim / level   the plot itself;   canal: improvementBuilt of a canal improvement (any cause)
## On an engine without that event (one never seen in the session) the work is taken from "unitBuildImprovement"
## (pUnit, iBuild, bFinished = True; CvUnit::build, c2cbuild14 CvUnit.cpp 11253): the unit's plot, and for flood /
## reclaim - the builder has been moved off the plot (E1) - the plot this build was seen in progress on within
## PENDING_RANGE, else the one plot next to the unit that shows the result and is not recorded yet ("inferred").
## Stored in ONE SdToolKit value ("Horizons", "worldwright") -> "w": {counter: [key x 1000 + builder]} (plain ints,
## pickled by BugData). Dug river edges, reservoirs, reclaimed and levelled plots cannot be told from natural ones on the
## map, so they are recorded; canal tiles are derived from the map as a check (CyPlayer.getImprovementCount against the
## record, and a chunked map audit once per session when they differ).
## Counting (a recount; pure function of the map, the record and the cities): a work belongs to the city whose work
## radius holds its plot (CyPlot.getWorkingCity - the engine's own radius, so a radius change moves it), else to the
## builder's nearest city. A work whose result is gone (an edge erased by a reservoir, a polder flooded again, a canal
## pillaged) is dropped from the record. Live wonders count as works (D.FEEDS) in their city; the empire counter of a
## player is the sum over its cities (+ the empire-only feeds). A captured city brings its works and wonders to the new
## owner. Recount: after any work, city change or feed building (at the next player's turn start), every
## RECOUNT_PERIOD game turns (radius changes, missed events), and once per session.
##
## 2. MARKERS (D.MARKERS): a city marker while the city's counter reaches its threshold, an empire marker in EVERY city
## of a player while the player's counter does; withdrawn below it; none in an NPC city. Idempotent: the recount compares
## CyCity.hasBuilding with the wanted state and changes only the difference (changeHasBuilding, the round-8 route).
##
## 3. THE REPAIR (once per game, after a load on rebuilt15): updateIrrigated on every land plot, updatePlotGroup on every
## river plot, updateFreshWaterHealth in every city (ENGINE_BUILD_R15 4, E8) - the state the river edit of
## 2026-11-18 left stale. Recorded BEFORE it runs ("rep" = the turn; a new game records -1 and never runs it), timed and
## written to PythonDbg.log. Without the rebuilt15 calls it waits (logged once) and runs on the first load with them.
##
## 4. AUTOMATION: once per human seat and build, the new works (D.WORKS flag) are switched OFF for automated workers
## (CyPlayer.setAutomatedCanBuild, EARTHAI B3). Remembered per "player:BUILD" - a later choice of the player is never
## touched again. A seat under AI autoplay (isHumanDisabled) counts as human (round-11 review LG finding 1).
##
## 5. THE SOL PROCESS: exactly the rules of staging\KS\_work\process_for_KP.tsv (r12-ks), generated into D.BODIES /
## D.SOL / D.STAGES: a stage starts when its TRIGGER row holds and never stops; per game turn, bodies Mars, Moon, Venus,
## inside a body the later stage first (3, 2, housekeeping, 1); rate (thousandths of a plot) = max(MIN_MILLI, 1000 x N
## // TARGET_TURNS) x min(CAP, 100 + accelerators) / 100 x 600 / speed percent, N counted once; integer accumulator;
## plots by (seed-city ring <= 3, city ring <= 3, the rest) then distance then plot index - no random number; a plot
## changed this turn is not touched again; at most D.SOL features / terrains changes per turn; the skip rules (city,
## feature, ice, green, bonus, improvement; DECISIONS_R12 18.4: no Rille or Mare plot ever turns Green Moon). ONE message per stage to
## every human seat (MESSAGE_TYPE_MAJOR_EVENT, no popup), with its first changed plot (never on a map without that body),
## remembered. KP's own additions, all stored so a reload is alike: the body plots are found once per game by a chunked
## scan (SOL_SCAN_CHUNK per turn); a stage without ground RESTS (reads nothing) until its predecessor changes a plot, a
## finished build or a city change on the body wakes it, or a turn divisible by SOL_DRY_RECHECK; housekeeping runs on the
## turns the body is read. Cheap when nothing runs: one flag test per turn (a dozen calls every SOL_TRIGGER_PERIOD).
##
## 6. THE STORY PACER (storyTurn, batch KE; HzGrandeur.storyTurn's contract): a story fires only on its slot, game turn
## % 48 == 8 x rank + STORY_SHIFT (3: rounds 7 / 11 / 8 own 0 / 2 / 4), at most one KE story per player per turn, and
## NOT when one of round 11's paced stories happened for the player in the last SHARE_LOOKBACK turns: round 11's slot is
## one turn before ours, so the two rounds share one story every 8 turns instead of doubling the rate. Unknown trigger
## or any error: False (never firing is the safe failure, review LG 3).
##
## 7. ROADS ON THE GROUND COVERS (Venus 2026-12-24, Mars and the Moon 2026-12-25). The game draws terrain, then roads, then
## features: the ground covers of the worlds under terraforming hid the roads below them, on Venus wholly, on Mars and the
## Moon but for the gaps. So the cover carries the road itself: besides its plain looks it has
## one variety for every shape of road (tables ROAD_* of HzWorldwrightData, 215 varieties). _coverLook says which one a
## plot needs - from the roads of the plot and of its neighbours alone, so every machine of a network game and every
## reload agree -, _coverSettle changes it. Asked when a cover is laid, when a road is built (routeBuilt) or pillaged and
## when a city comes or goes; roads lost in other ways (spies, events) report nothing: the covers that show a road are
## looked at every turn, all plots of the three bodies (255 on the Giant map) once a session and every RECOUNT_PERIOD turns.
## Without a road a stage feature (all seven, _plainLook) has one of its plain looks after LOOK_TILE, an uneven mixture
## without rows; before that it was the plot index modulo 3 (covers laid then are changed on the first pass).
##
## Defensive: every hook catches its own exceptions, logs the FIRST failure of each to PythonErr.log and does nothing.
## Python 2.4 (no conditional expressions, no "with", no any() / all()); runs unchanged under Python 3 in the offline test.

import sys
from CvPythonExtensions import *
import HzWorldwrightData as D

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
RECORD_MOD = "Horizons"
RECORD_KEY = "worldwright"
CODE_BASE = 1000			# a stored work = key x CODE_BASE + builder player (CODE_BASE - 1 = not known)
RECOUNT_PERIOD = 10			# a full recount every this many game turns (radius changes, missed events)
PENDING_RANGE = 2			# a finished flood / reclaim build is matched to its plot within this distance of the unit
PENDING_MAX = 2000			# session records of unfinished flood / reclaim steps kept at most
AUDIT_CHUNK = 6000			# plots per turn of the canal audit (once per session, only when the counts differ)
MESSAGE_TIME = 16
FEATURE_VARIETIES = 3		# DECISIONS_R12 21: plain looks of a stage feature that is not in D.PLAIN_LOOKS (the engine clamps, CvPlot.cpp 7842)
LOG_MAX = 500				# the session logs (workLog, markerLog, solLog, repairLog) keep their last this many lines
# Sol (the cap, the budgets and the accumulator limit are KS's: D.SOL)
SOL_BONUS_REFRESH = 10		# the bonus multiplier is read on game turns divisible by this (stored: same after a reload)
SOL_TRIGGER_PERIOD = 50		# start conditions are also looked at on these turns (besides the build events)
SOL_SCAN_CHUNK = 5000		# plots per turn of the one-time scan for the bodies' plots (Giant 164 x 164: 6 turns)
SOL_DRY_RECHECK = 50		# a stage that found no plot rests until its predecessor changes one, or a turn divisible by
							# this (hand builds and live terraforming can make new ground) - stored, so a reload is alike
SOL_RING = 3				# KS RING_ORDER: "rings round the seed cities / every city" = plots within this distance
STAGE3_RATE_PERCENT = 100	# DECISIONS_R12 11.3: THE knob of the stage-3 rate (percent of KS's rate for M3 / L3 / V3)
# stories
STORY_PERIOD = 48
STORY_SPACING = 8
STORY_SHIFT = 3				# rounds 7 / 11 / 8 own the residues 0 / 2 / 4 modulo 8; 3 = one turn after round 11
SHARE_LOOKBACK = 2			# a round-11 story of the player in the last this many turns makes a KE story wait

# ---------------------------------------------------------------------------------------------------------- state
_errors = []				# notes / failures logged once
_types = {}					# kind -> {Type: index}
_cfg = None					# resolved tables (XML only)
_sol = None					# resolved stages (XML only)
_geo = None					# (width, height, wrap x, wrap y)
_first = False				# the session's first look (repair, automation, recount) done
_newGame = False			# GameStart seen in this session
_dirty = False				# a recount is due
_pending = {}				# plot index -> (build, turn): unfinished flood / reclaim steps seen this session (fallback)
_mapWorkEvent = False		# has the engine posted mapWorkCompleted in this session?
_lastMapWork = None			# (build, player) of the mapWorkCompleted just handled (its unitBuildImprovement follows)
_canalTodo = []				# plots whose canal looks must be settled at the next safe point
_swapping = False			# a canal look is being swapped: its own improvement events are ignored
_newCanal = -1				# the plot that became a NEW canal tile in the build now finishing (improvementBuilt comes
							# right before unitBuildImprovement inside CvUnit::build); -1 = none
_solOn = None				# None = not read this session; else is the Sol process on
_solCheck = True			# look at the start conditions at the next turn
_bodySets = {}				# body -> set of plot indices (from the record)
_speed = None				# the game speed percent (session)
_audit = None				# canal audit: next plot index, or None
_auditDone = False
_storyTable = None
_shareTable = None
_storyMemo = {}				# player -> game turn a KE story was allowed
_shareMemo = {}				# (player, turn) -> True when a round-11 story was recent
_plainLooks = None			# resolved D.PLAIN_LOOKS: {feature index: its six plain looks}
_roads = None				# resolved ROAD_* tables: ({cover: another cover of its body}, {route index: kind})
_roadCovers = {}			# plots whose cover shows a road (session)
_coversRead = False			# all covers were looked at in this session
_coverSet = None			# all plots of the bodies in D.ROAD_COVERS (from the record), None = not read yet
_gridMemo = [None]			# patch 16.1 (W1): False once this session's map is known to need no wait (_gridWait)
lastCounts = None			# the last recount: {"city": {(owner, id): {counter: n}}, "empire": {owner: {counter: n}}}
workLog = []				# (turn, builder, counter, key, build Type, how) - tests / bench
markerLog = []				# (turn, owner, city id, marker code, granted 1 / withdrawn 0)
solLog = []					# (turn, stage id, plot index)
repairLog = []				# (turn, plots, river plots, cities, seconds)
canalLog = []				# (turn, plot, old Type index, new Type index, turns of upgrade progress kept)


def resetCaches():
	"""Forget the session (a new game or a load). The record in the save is untouched."""
	global _cfg, _sol, _geo, _first, _newGame, _dirty, _pending, _solOn, _solCheck, _bodySets, _audit, _auditDone
	global _lastMapWork, _canalTodo, _swapping, _newCanal
	global _storyTable, _shareTable, _storyMemo, _shareMemo, lastCounts, _types, _speed, _roads, _roadCovers, _coversRead
	global _plainLooks, _coverSet
	_types = {}
	_plainLooks = None
	_roads = None
	_roadCovers = {}
	_coversRead = False
	_coverSet = None
	_speed = None
	_cfg = None
	_sol = None
	_geo = None
	_first = False
	_newGame = False
	_dirty = False
	_pending = {}
	_lastMapWork = None
	_canalTodo = []
	_swapping = False
	_newCanal = -1
	_solOn = None
	_solCheck = True
	_bodySets = {}
	_audit = None
	_auditDone = False
	_storyTable = None
	_shareTable = None
	_storyMemo = {}
	_shareMemo = {}
	lastCounts = None
	_gridMemo[0] = None


def _note(what):
	if what in _errors:
		return
	_errors.append(what)
	try:
		sys.stderr.write("HzWorldwright: %s - not logged again\n" % what)
	except:
		pass


def _log(where):
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzWorldwright: %s failed (%s: %s) - nothing done; further failures of it are not logged\n"
			% (where, getattr(t, "__name__", t), v))
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


def _say(line):
	try:
		sys.stdout.write("HzWorldwright: %s\n" % line)
	except:
		pass


def _logAdd(lst, item):
	"""Append to a session log, keeping its last LOG_MAX lines."""
	lst.append(item)
	if len(lst) > LOG_MAX:
		del lst[:len(lst) - LOG_MAX]


def _clock():
	try:
		import time
		f = getattr(time, "perf_counter", None)
		if f is None:
			f = time.clock
		return f()
	except:
		return 0.0


_KINDS = {
	"building": ("getNumBuildingInfos", "getBuildingInfo"),
	"build": ("getNumBuildInfos", "getBuildInfo"),
	"improvement": ("getNumImprovementInfos", "getImprovementInfo"),
	"terrain": ("getNumTerrainInfos", "getTerrainInfo"),
	"feature": ("getNumFeatureInfos", "getFeatureInfo"),
	"project": ("getNumProjectInfos", "getProjectInfo"),
	"tech": ("getNumTechInfos", "getTechInfo"),
	"trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
	"event": ("getNumEventInfos", "getEventInfo"),
	"route": ("getNumRouteInfos", "getRouteInfo"),
}


def _index(kind):
	"""{Type: index} from the infos (never getInfoTypeForString: an unknown name would be written to
	Xml_MissingTypes.log, and a Type of a batch left out of an install must simply be skipped)."""
	table = _types.get(kind)
	if table is None:
		sNum, sGet = _KINDS[kind]
		get = getattr(GC, sGet)
		table = {}
		for i in range(getattr(GC, sNum)()):
			info = get(i)
			if info is not None:
				table[info.getType()] = i
		_types[kind] = table
	return table


def _records():
	"""The stored record (a dict), or None if SdToolKit cannot be used (logged once)."""
	try:
		import SdToolKit
		rec = SdToolKit.sdGetGlobal(RECORD_MOD, RECORD_KEY)
		if rec is None:
			rec = {}
		if _gridWait():
			return None				# patch 16.1 (W1): every caller treats None as "no record": nothing is written
		return rec
	except:
		_log("records")
		return None


def _gridWait():
	"""Patch 16.1 (grow\REVIEW_161.md W1, decision 33.1): True while this is a C2C_Sol map the engine grew east
	(188 x 164, rebuilt19) whose Earthworks record HzGrowRemap has not converted yet: its plot keys ("w", "sol") are
	still those of the 164-wide map, and _solConvert / _housekeep would write terrain on other plots. Then the module
	reads and writes no record at all - an empty one included, which would otherwise take 188-wide keys that a later
	remap would read as 164-wide ones. Not waiting: any other grid (the script is not even asked), any other script,
	the "worldwright" remap flag set, or the Sun room laid out by the map script (HzGrow state "new"). Only the final
	answer False is kept for the session; a wait is asked again at every call."""
	if _gridMemo[0] is not None:
		return _gridMemo[0]
	w, h, bx, by = _geometry()
	if (w, h) != (188, 164):
		_gridMemo[0] = False
		return False
	try:
		s = str(GC.getMap().getMapScriptName())
	except:
		s = ""
	s = s.replace("\\", "/").split("/")[-1].lower()
	if s.find(".") >= 0:
		s = s[:s.find(".")]
	if s != "c2c_sol":
		_gridMemo[0] = False
		return False
	import SdToolKit
	gr = SdToolKit.sdGetGlobal("Horizons", "growremap")
	if isinstance(gr, dict) and isinstance(gr.get("done"), dict) and "worldwright" in gr["done"]:
		_gridMemo[0] = False
		return False
	sr = SdToolKit.sdGetGlobal("Horizons", "sunroom")
	if isinstance(sr, dict) and sr.get("st") == "new":
		_gridMemo[0] = False
		return False
	if not _startQuiet(sr):
		_note("the map grew east and the Earthworks record is not converted yet (HzGrow / HzGrowRemap): waiting")
	return True


def _startQuiet(sr):
	"""Decision 36.5 (grow\BENCH_161.md P1, run b6): True while a grid wait is the start-order transient of a NEW game -
	a module asked before HzGrow wrote its "new" state - so the wait says nothing (it still waits, and is asked again at
	the next call, when HzGrow's "new" ends it). Both must hold: HzGrow's record ("Horizons", "sunroom") has no state
	at all, and no game turn has elapsed. The real case cannot hide behind it: an old save that grew at its load has
	played turns (elapsed > 0), and HzGrow, whose OnLoad / turn handlers run before every other Horizons module, leaves
	a state at its first pass ("stopped", "refused", "pend", "painting", "done"). A failure to ask the game counts as
	not quiet."""
	if isinstance(sr, dict) and sr.get("st"):
		return False
	try:
		return GC.getGame().getElapsedGameTurns() == 0
	except:
		return False


def _store(rec):
	import SdToolKit
	SdToolKit.sdSetGlobal(RECORD_MOD, RECORD_KEY, rec)


def _isHumanSeat(pPlayer):
	try:
		if pPlayer.isHuman():
			return True
		if hasattr(pPlayer, "isHumanDisabled") and pPlayer.isHumanDisabled():
			return True
	except:
		pass
	return False


def _cities(pPlayer):
	try:
		return list(pPlayer.cities())
	except:
		return []

# ---------------------------------------------------------------------------------------------------------- geometry


def _geometry():
	global _geo
	if _geo is None:
		M = GC.getMap()
		bx = False
		by = False
		try:
			bx = M.isWrapX()
			by = M.isWrapY()
		except:
			pass
		_geo = (M.getGridWidth(), M.getGridHeight(), bx, by)
	return _geo


def _pidx(x, y):
	return y * _geometry()[0] + x


def _xy(i):
	w = _geometry()[0]
	return (i % w, i // w)


def _dist(x1, y1, x2, y2):
	w, h, bx, by = _geometry()
	dx = abs(x1 - x2)
	dy = abs(y1 - y2)
	if bx and dx > w - dx:
		dx = w - dx
	if by and dy > h - dy:
		dy = h - dy
	if dx > dy:
		return dx
	return dy


def _plotAt(x, y):
	w, h, bx, by = _geometry()
	if bx:
		x = x % w
	if by:
		y = y % h
	if x < 0 or y < 0 or x >= w or y >= h:
		return None
	return GC.getMap().plot(x, y)

# ---------------------------------------------------------------------------------------------------------- tables


def _config():
	global _cfg
	if _cfg is None:
		builds = _index("build")
		imps = _index("improvement")
		terrains = _index("terrain")
		buildings = _index("building")
		cfg = {"builds": {}, "canals": {}, "autoOff": [], "markers": [], "feeds": {}, "markerSet": {}, "family": {}}
		for sType, sKind, sMethod, sTerrain, sImp, iOff in D.WORKS:
			i = builds.get(sType, -1)
			if i < 0:
				continue
			cfg["builds"][i] = (sType, sKind, sMethod, terrains.get(sTerrain, -1))
			if iOff:
				cfg["autoOff"].append((i, sType))
			if sImp:
				j = imps.get(sImp, -1)
				if j >= 0:
					cfg["canals"][j] = sImp
		for sBase, sNS, sEW in getattr(D, "CANALS", ()):
			b = imps.get(sBase, -1)
			ns = imps.get(sNS, -1)
			ew = imps.get(sEW, -1)
			if b < 0:
				continue
			if ns < 0 or ew < 0:
				_note("canal looks: %s or %s is not in this game - the cross only" % (sNS, sEW))
				continue
			fam = (b, ns, ew)
			for j in fam:
				cfg["family"][j] = fam
				cfg["canals"][j] = sBase			# a variant is a canal tile of its base (counters, audit)
		for sCode, sType, sScope, sKind, iThreshold in D.MARKERS:
			i = buildings.get(sType, -1)
			if i >= 0:
				cfg["markers"].append((i, sScope, sKind, iThreshold, sCode))
				cfg["markerSet"][i] = 1
		for sType, sKind, iCount, sScope in D.FEEDS:
			i = buildings.get(sType, -1)
			if i >= 0:
				cfg["feeds"].setdefault(i, []).append((sKind, iCount, sScope))
		_cfg = cfg
	return _cfg

# ------------------------------------------------------------------------------------------------ 1. works: record


def _addWork(sKind, iKey, iBuilder, sBuild, sHow):
	"""Record a finished work once (by its key). True if it is new."""
	global _dirty
	rec = _records()
	if rec is None:
		_note("works: SdToolKit unusable - a work is not recorded")
		return False
	w = rec.get("w")
	if w is None:
		w = {}
		rec["w"] = w
	lst = w.get(sKind)
	if lst is None:
		lst = []
		w[sKind] = lst
	if iBuilder < 0 or iBuilder >= CODE_BASE - 1:
		iBuilder = CODE_BASE - 1
	for j in range(len(lst)):
		if lst[j] // CODE_BASE == iKey:
			if lst[j] % CODE_BASE == CODE_BASE - 1 and iBuilder != CODE_BASE - 1:
				lst[j] = iKey * CODE_BASE + iBuilder		# the builder learnt later (a canal seen first by its event)
				_store(rec)
			return False
	lst.append(iKey * CODE_BASE + iBuilder)
	_store(rec)
	_logAdd(workLog, (GC.getGame().getGameTurn(), iBuilder, sKind, iKey, sBuild, sHow))
	_dirty = True
	return True


def _recorded(sKind, iKey):
	rec = _records()
	if rec is None:
		return False
	for code in rec.get("w", {}).get(sKind, []):
		if code // CODE_BASE == iKey:
			return True
	return False


def _edgeIsRiver(x, y, iSide):
	"""Does side iSide (0 N, 1 E, 2 S, 3 W; CardinalDirectionTypes) of plot (x, y) carry a river? The flag of the north
	side is the north neighbour's isNOfRiver, east = own isWOfRiver, south = own isNOfRiver, west = the west
	neighbour's isWOfRiver (CvPlot::hzDigRiverChannel, apply_patches15earth.py E5)."""
	if iSide == 0:
		p = _plotAt(x, y + 1)
		return p is not None and p.isNOfRiver()
	if iSide == 1:
		p = _plotAt(x, y)
		return p is not None and p.isWOfRiver()
	if iSide == 2:
		p = _plotAt(x, y)
		return p is not None and p.isNOfRiver()
	p = _plotAt(x - 1, y)
	return p is not None and p.isWOfRiver()


def _channelSide(x, y):
	"""The side a channel finished on (x, y) dug: the plot had no river side before (E5), so normally exactly one; with
	several, the first one not recorded yet."""
	sides = []
	for s in (0, 1, 2, 3):
		if _edgeIsRiver(x, y, s):
			sides.append(s)
	if not sides:
		return -1
	i = _pidx(x, y)
	for s in sides:
		if not _recorded("CH", i * 4 + s):
			return s
	return sides[0]


def _shows(iPlot, bWater, iTerrain):
	p = GC.getMap().plotByIndex(iPlot)
	if p.isWater() != bWater:
		return False
	return iTerrain < 0 or p.getTerrainType() == iTerrain


def _findReshaped(iBuild, ux, uy, bWater, iTerrain, sKind):
	"""The plot a finished flood / reclaim build changed; the unit (ux, uy) was moved off it. None if not found."""
	best = None
	for i, entry in list(_pending.items()):
		if entry[0] != iBuild:
			continue
		px, py = _xy(i)
		d = _dist(px, py, ux, uy)
		if d > PENDING_RANGE or not _shows(i, bWater, iTerrain):
			continue
		if best is None or (d, i) < best:
			best = (d, i)
	if best is not None:
		del _pending[best[1]]
		return (best[1], "seen")
	cands = []
	for dy in (-1, 0, 1):
		for dx in (-1, 0, 1):
			p = _plotAt(ux + dx, uy + dy)
			if p is None:
				continue
			i = _pidx(p.getX(), p.getY())
			if _shows(i, bWater, iTerrain) and not _recorded(sKind, i):
				cands.append((_dist(ux, uy, p.getX(), p.getY()), i))
	if not cands:
		return None
	cands.sort()
	if len(cands) > 1:
		_note("works: a finished %s matched several plots next to its unit - the nearest, lowest index taken (an engine "
			"without mapWorkCompleted and no record of its progress)" % GC.getBuildInfo(iBuild).getType())
	return (cands[0][1], "inferred")


def _history(iPlayer, sBuild, x, y):
	"""Act III: the History screen's record of a work of the land (HzHistory.note filters human seats itself)."""
	try:
		import HzHistory
	except:
		return
	try:
		HzHistory.note(iPlayer, sBuild, x, y)
	except:
		_log("HzHistory.note")


def _finished(iOwner, iBuild, info, pPlot, bExact=False):
	"""A finished work. bExact: pPlot is the work's own plot (mapWorkCompleted), else the unit's plot."""
	global _newCanal
	sType, sKind, sMethod, iTerrain = info
	x = pPlot.getX()
	y = pPlot.getY()
	i = _pidx(x, y)
	hx = x
	hy = y
	if sMethod == "channel":
		s = _channelSide(x, y)
		if s < 0:
			_note("works: a finished %s left its plot without a river side - not counted" % sType)
		elif sKind:
			_addWork(sKind, i * 4 + s, iOwner, sType, "edge")
	elif (sMethod == "flood" or sMethod == "reclaim") and bExact:
		if sKind:
			_addWork(sKind, i, iOwner, sType, "event")
		_canalQueue(x, y)				# its water changed: a canal beside it may change its look
		if i in _pending:
			del _pending[i]
	elif sMethod == "flood" or sMethod == "reclaim":
		found = _findReshaped(iBuild, x, y, sMethod == "flood", iTerrain, sKind)
		if found is None:
			_note("works: a finished %s - no changed plot found next to its unit - not counted" % sType)
		else:
			if sKind:
				_addWork(sKind, found[0], iOwner, sType, found[1])
			hx, hy = _xy(found[0])
	elif sMethod == "level":
		if sKind and not pPlot.isHills():
			_addWork(sKind, i, iOwner, sType, "plot")
	elif sMethod == "canal":
		# one canal tile per PLOT whatever its look (r12-ka second pass): the engine's improvementBuilt has normally
		# recorded it a moment ago; a Barge / Ship Canal cut again on a tile showing a variant is no new tile and
		# writes no History entry (the look rule swaps it back at the next safe point)
		bNew = _newCanal == i
		_newCanal = -1
		if sKind and pPlot.getImprovementType() in _config()["canals"]:
			if _addWork(sKind, i, iOwner, sType, "plot"):
				bNew = True
		if not bNew:
			return
	if sMethod == "sol":
		if _solOn:
			_solTouched(pPlot)
	else:
		_history(iOwner, sType, hx, hy)


def _pendingAdd(i, iBuild):
	if len(_pending) >= PENDING_MAX and i not in _pending:
		oldest = None
		for k, v in list(_pending.items()):
			if oldest is None or (v[1], k) < oldest:
				oldest = (v[1], k)
		del _pending[oldest[1]]
	_pending[i] = (iBuild, GC.getGame().getGameTurn())


def onUnitBuildImprovement(argsList):
	"""BUG event unitBuildImprovement (pUnit, iBuild, bFinished): after every build step of every unit."""
	try:
		if _canalTodo:
			_canalFlush()				# the end of CvUnit::build: a safe point for the canal looks
		iBuild = int(argsList[1])
		info = _config()["builds"].get(iBuild)
		if info is None:
			if argsList[2] and _solOn:
				_solTouched(argsList[0].plot())		# a live terraform on a body: read it next turn (Sol)
			return					# the usual case: one dictionary lookup
		pUnit = argsList[0]
		if not argsList[2]:
			if (info[2] == "flood" or info[2] == "reclaim") and not _mapWorkEvent:
				p = pUnit.plot()
				_pendingAdd(_pidx(p.getX(), p.getY()), iBuild)
			return
		_unitFinished(pUnit, iBuild, info)
	except:
		_log("unitBuildImprovement")


def _unitFinished(pUnit, iBuild, info):
	global _lastMapWork
	if info[2] in ("channel", "flood", "reclaim", "level"):
		lm = _lastMapWork
		_lastMapWork = None
		if lm is not None and lm[0] == iBuild:
			return					# counted from its mapWorkCompleted a moment ago
		if _mapWorkEvent:
			return					# an engine with the event posted none: the map did not change
	_finished(pUnit.getOwner(), iBuild, info, pUnit.plot())


def onMapWork(argsList):
	"""BUG event mapWorkCompleted (rebuilt15 rc1): ONE argument, the list [iBuild, iPlayer, iX, iY] - the work's plot
	after the map changed; its unitBuildImprovement (bFinished) follows at once (ENGINE_BUILD_R15 4)."""
	global _mapWorkEvent, _lastMapWork
	try:
		args = argsList
		if len(args) == 1:
			args = args[0]
		iBuild = int(args[0])
		_mapWorkEvent = True
		_lastMapWork = (iBuild, int(args[1]))
		info = _config()["builds"].get(iBuild)
		if info is None:
			return
		p = _plotAt(int(args[2]), int(args[3]))
		if p is None:
			return
		_finished(int(args[1]), iBuild, info, p, True)
	except:
		_log("mapWorkCompleted")


def onImprovementBuilt(argsList):
	"""BUG event improvementBuilt (iImprovement, iX, iY): a canal tile, however it came (build, upgrade, WorldBuilder)."""
	global _newCanal
	try:
		if _swapping:
			return						# KP's own look swap (DECISIONS_R12 21)
		cfg = _config()
		iImp = int(argsList[0])
		x = int(argsList[1])
		y = int(argsList[2])
		if iImp not in cfg["canals"]:
			if cfg["family"] and _recorded("CN", _pidx(x, y)):
				_canalQueue(x, y)		# another improvement replaced a canal tile
			return
		p = _plotAt(x, y)
		iOwner = -1
		if p is not None:
			iOwner = p.getOwner()
		_newCanal = -1
		if _addWork("CN", _pidx(x, y), iOwner, cfg["canals"][iImp], "improvement"):
			_newCanal = _pidx(x, y)		# a NEW tile: its build event (if a unit built it) writes the History
		_canalQueue(x, y)
	except:
		_log("improvementBuilt")

# ------------------------------------------------------------------------------------------------ 1b. canal looks
# DECISIONS_R12 21: a canal tile shows a straight piece north-south (<base>_NS) when its north AND south neighbours are
# canal or water and neither east nor west is, the mirror east-west (<base>_EW), else the base cross (bends, junctions,
# ends, single tiles). A Barge tile swaps only among the Barge Types, a Ship tile among the Ship Types. Triggered by
# improvementBuilt / improvementDestroyed of a canal (built, upgraded, removed, pillaged, replaced) and by a finished
# flood / reclaim beside one (its water changed); the plot and its four neighbours are queued and settled at the next
# safe point (the end of the build that caused it - unitBuildImprovement - or the next player's / game turn's start):
# the engine fires those events from inside CvPlot::changeImprovementInLayer, and a swap is itself such a change.
# A swap changes ONLY the primary layer (CyPlot.changeImprovementInLayer(0, e), rebuilt8 round 10: no complementary
# removal - a watchtower stays; CyPlot.setImprovementType would apply rule G1) and keeps the upgrade progress to the
# turn (the change restarts the timer, CvPlot::startLayerUpgradeTimer: KP reads CyPlot.getUpgradeTimeLeft first and
# gives it back with changeImprovementUpgradeProgress). Its own events are ignored (_swapping): no new work, no marker
# change, no History entry, no loop. Nothing per turn: an empty queue is one test.


def _canalOrWater(x, y):
	p = _plotAt(x, y)
	if p is None:
		return False
	return p.isWater() or p.getImprovementType() in _config()["canals"]


def _canalQueue(x, y):
	if _config()["family"]:
		_canalTodo.append((x, y))


def _canalFlush():
	"""Settle the queued plots and their four neighbours (deterministic order: as queued, then N, S, E, W)."""
	global _canalTodo
	if not _canalTodo:
		return
	todo = _canalTodo
	_canalTodo = []
	seen = {}
	fam = _config()["family"]
	for x, y in todo:
		for dx, dy in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
			p = _plotAt(x + dx, y + dy)
			if p is None:
				continue
			px = p.getX()
			py = p.getY()
			i = _pidx(px, py)
			if i in seen:
				continue
			seen[i] = 1
			iImp = p.getImprovementType()
			f = fam.get(iImp)
			if f is None:
				continue
			n = _canalOrWater(px, py + 1)
			so = _canalOrWater(px, py - 1)
			e = _canalOrWater(px + 1, py)
			w = _canalOrWater(px - 1, py)
			want = f[0]
			if n and so and not e and not w:
				want = f[1]
			elif e and w and not n and not so:
				want = f[2]
			if want != iImp:
				_canalSwap(p, i, iImp, want)


def _canalSwap(p, i, iOld, iNew):
	global _swapping
	GAME = GC.getGame()
	iDone = 0
	iTime = GAME.getImprovementUpgradeTime(iOld)
	if iTime > 0:
		iDone = iTime - p.getUpgradeTimeLeft(iOld, -1)		# turns of progress at rate 100 (CvPlot.cpp 6696-6717)
		if iDone < 0:
			iDone = 0
	_swapping = True
	try:
		if hasattr(p, "changeImprovementInLayer"):
			p.changeImprovementInLayer(0, iNew)
		else:
			p.setImprovementType(iNew)
		if iDone > 0 and GAME.getImprovementUpgradeTime(iNew) > 0:
			p.changeImprovementUpgradeProgress(iDone)
	finally:
		_swapping = False
	_logAdd(canalLog, (GAME.getGameTurn(), i, iOld, iNew, iDone))


def onImprovementDestroyed(argsList):
	"""BUG event improvementDestroyed (iImprovement, iOwner, iX, iY): a canal removed or pillaged to nothing."""
	try:
		if _swapping:
			return
		if int(argsList[0]) in _config()["canals"]:
			_canalQueue(int(argsList[2]), int(argsList[3]))
	except:
		_log("improvementDestroyed")


# ------------------------------------------------------------------------------------------------ 1-2. recount, markers


def _workStands(sKind, iKey, M, canals):
	"""(still there?, plot index used for the city)"""
	if sKind == "CH":
		i = iKey // 4
		x, y = _xy(i)
		return (_edgeIsRiver(x, y, iKey % 4), i)
	p = M.plotByIndex(iKey)
	if sKind == "RS":
		return (p.isWater(), iKey)
	if sKind == "RC":
		return (not p.isWater(), iKey)
	if sKind == "LV":
		return (not p.isHills(), iKey)
	if sKind == "CN":
		return (p.getImprovementType() in canals, iKey)
	return (True, iKey)


def _nearest(cityList, x, y):
	best = None
	for cx, cy, iID in cityList:
		k = (_dist(x, y, cx, cy), cy * 100000 + cx)
		if best is None or k < best[0]:
			best = (k, iID)
	if best is None:
		return None
	return best[1]


def recount():
	"""Count every work and feed, then grant / withdraw the markers. Returns lastCounts (None on failure)."""
	global _dirty, lastCounts, _audit
	_dirty = False
	cfg = _config()
	rec = _records()
	if rec is None:
		return None
	GAME = GC.getGame()
	M = GC.getMap()
	# the cities of every living player
	cityObj = {}				# (owner, id) -> CyCity
	byPlayer = {}				# owner -> [(x, y, id)]
	for iPlayer in range(GC.getMAX_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive() or pPlayer.getNumCities() <= 0:
			continue
		lst = []
		for c in _cities(pPlayer):
			iID = c.getID()
			cityObj[(iPlayer, iID)] = c
			lst.append((c.getX(), c.getY(), iID))
		byPlayer[iPlayer] = lst
	cityCount = {}
	empExtra = {}
	# recorded works (dropped when their result is gone)
	w = rec.get("w", {})
	bChanged = False
	nCanalOwned = 0
	for sKind in list(w.keys()):
		keep = []
		for code in w[sKind]:
			iKey = code // CODE_BASE
			iBuilder = code % CODE_BASE
			bStands, iPlot = _workStands(sKind, iKey, M, cfg["canals"])
			if not bStands:
				bChanged = True
				_logAdd(workLog, (GAME.getGameTurn(), iBuilder, sKind, iKey, "", "gone"))
				continue
			keep.append(code)
			p = M.plotByIndex(iPlot)
			if sKind == "CN" and p.getOwner() >= 0:
				nCanalOwned += 1
			ck = None
			wc = p.getWorkingCity()
			if wc is not None:
				ck = (wc.getOwner(), wc.getID())
			else:
				x, y = _xy(iPlot)
				for iWho in (iBuilder, p.getOwner()):
					if iWho in byPlayer:
						iID = _nearest(byPlayer[iWho], x, y)
						if iID is not None:
							ck = (iWho, iID)
							break
			if ck is not None and ck in cityObj:
				d = cityCount.setdefault(ck, {})
				d[sKind] = d.get(sKind, 0) + 1
		w[sKind] = keep
	if bChanged:
		_store(rec)
	# the live wonders that count as works
	for iBuilding, lines in list(cfg["feeds"].items()):
		if GAME.getBuildingCreatedCount(iBuilding) <= 0:
			continue
		for iPlayer in list(byPlayer.keys()):
			n = GC.getPlayer(iPlayer).getBuildingCount(iBuilding)
			if n <= 0:
				continue
			found = 0
			for cx, cy, iID in byPlayer[iPlayer]:
				if cityObj[(iPlayer, iID)].hasBuilding(iBuilding):
					for sKind, iCount, sScope in lines:
						if sScope == "e":
							e = empExtra.setdefault(iPlayer, {})
							e[sKind] = e.get(sKind, 0) + iCount
						else:
							d = cityCount.setdefault((iPlayer, iID), {})
							d[sKind] = d.get(sKind, 0) + iCount
					found += 1
					if found >= n:
						break
	empire = {}
	for iPlayer in list(byPlayer.keys()):
		e = {}
		for k, v in list(empExtra.get(iPlayer, {}).items()):
			e[k] = v
		for cx, cy, iID in byPlayer[iPlayer]:
			for k, v in list(cityCount.get((iPlayer, iID), {}).items()):
				e[k] = e.get(k, 0) + v
		empire[iPlayer] = e
	# the markers
	iTurn = GAME.getGameTurn()
	for iPlayer in list(byPlayer.keys()):
		bNPC = GC.getPlayer(iPlayer).isNPC()
		e = empire[iPlayer]
		for cx, cy, iID in byPlayer[iPlayer]:
			c = cityObj[(iPlayer, iID)]
			d = cityCount.get((iPlayer, iID), {})
			for iMarker, sScope, sKind, iThreshold, sCode in cfg["markers"]:
				bWant = False
				if not bNPC:
					if sScope == "city":
						bWant = d.get(sKind, 0) >= iThreshold
					else:
						bWant = e.get(sKind, 0) >= iThreshold
				if c.hasBuilding(iMarker) != bWant:
					c.changeHasBuilding(iMarker, bWant)
					_logAdd(markerLog, (iTurn, iPlayer, iID, sCode, int(bWant)))
	# canal tiles from the map: the engine's per-player count against the record (a mismatch starts the audit)
	if cfg["canals"] and not _auditDone and _audit is None:
		nMap = 0
		for iPlayer in list(byPlayer.keys()):
			pPlayer = GC.getPlayer(iPlayer)
			for iImp in list(cfg["canals"].keys()):
				nMap += pPlayer.getImprovementCount(iImp)
		if nMap != nCanalOwned:
			_audit = 0
			_say("canal tiles: the map holds %d owned, the record %d - auditing the map" % (nMap, nCanalOwned))
	lastCounts = {"city": cityCount, "empire": empire}
	return lastCounts


def _auditStep():
	"""One chunk of the canal audit: canal tiles on the map that the record lacks are added."""
	global _audit, _auditDone
	if _audit is None:
		return
	cfg = _config()
	M = GC.getMap()
	n = M.numPlots()
	end = _audit + AUDIT_CHUNK
	if end > n:
		end = n
	for i in range(_audit, end):
		p = M.plotByIndex(i)
		iImp = p.getImprovementType()
		if iImp >= 0 and iImp in cfg["canals"]:
			_addWork("CN", i, p.getOwner(), cfg["canals"][iImp], "audit")
			_canalQueue(i % _geometry()[0], i // _geometry()[0])
	if end >= n:
		_audit = None
		_auditDone = True
	else:
		_audit = end


def counts(iPlayer):
	"""For the bench and the History Ledger: {"empire": {counter: n}, "cities": {city id: {counter: n}}} of the last
	recount ({} before the first)."""
	out = {"empire": {}, "cities": {}}
	try:
		if lastCounts is None:
			return out
		out["empire"] = dict(lastCounts["empire"].get(iPlayer, {}))
		for (iOwner, iID), d in list(lastCounts["city"].items()):
			if iOwner == iPlayer:
				out["cities"][iID] = dict(d)
	except:
		_log("counts")
	return out

# ------------------------------------------------------------------------------------------------ 3. the repair


def _repairOnce():
	rec = _records()
	if rec is None or "rep" in rec:
		return
	GAME = GC.getGame()
	if _newGame:
		rec["rep"] = -1				# a new game has nothing stale
		_store(rec)
		return
	M = GC.getMap()
	if M.numPlots() <= 0:
		return
	p0 = M.plotByIndex(0)
	if not (hasattr(p0, "updateIrrigated") and hasattr(p0, "updatePlotGroup")):
		_note("repair: the engine has no CyPlot.updateIrrigated / updatePlotGroup (rebuilt15) - it waits for a load "
			"on rebuilt15")
		return
	iTurn = GAME.getGameTurn()
	rec["rep"] = iTurn				# recorded first: never twice, even after a failure in the middle
	_store(rec)
	t0 = _clock()
	nLand = 0
	nRiver = 0
	for i in range(M.numPlots()):
		p = M.plotByIndex(i)
		if p.isWater():
			continue
		nLand += 1
		p.updateIrrigated()
		if p.isRiver():
			p.updatePlotGroup()		# every river plot: a team with river trade uses rivers in unowned land too
								# (CvPlot::isRiverNetwork, c2cbuild14 CvPlot.cpp 5560-5578)
			nRiver += 1
	nCities = 0
	for iPlayer in range(GC.getMAX_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive():
			continue
		for c in _cities(pPlayer):
			if hasattr(c, "updateFreshWaterHealth"):
				c.updateFreshWaterHealth()
				nCities += 1
	dt = _clock() - t0
	_logAdd(repairLog, (iTurn, nLand, nRiver, nCities, dt))
	_say("repair after load (once per game): irrigation of %d land plots, trade groups of %d river plots, fresh "
		"water of %d cities in %.2f s (turn %d)" % (nLand, nRiver, nCities, dt, iTurn))

# ------------------------------------------------------------------------------------------------ 4. automation


def _automationDefault():
	cfg = _config()
	if not cfg["autoOff"]:
		return
	rec = _records()
	if rec is None:
		return
	done = rec.get("aut")
	if done is None:
		done = []
		rec["aut"] = done
	bChanged = False
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive() or not _isHumanSeat(pPlayer):
			continue
		for iBuild, sType in cfg["autoOff"]:
			sKey = "%d:%s" % (iPlayer, sType)
			if sKey in done:
				continue
			done.append(sKey)		# recorded first
			bChanged = True
			pPlayer.setAutomatedCanBuild(iBuild, False)
	if bChanged:
		_store(rec)

# ------------------------------------------------------------------------------------------------ 5. Sol
# The rules of staging/KS/_work/process_for_KP.tsv (r12-ks), carried by D.BODIES / D.SOL / D.STAGES. The record part
# "sol": {"on": 1, "cur": scan cursor (-1 = done), "b": {body: [plot indices]}, "st": {stage id: [start turn, acc
# (thousandths of a plot), bonus multiplier percent, plots changed, dry mark, N]}, "ann": [stage ids announced],
# "wake": [bodies to read next turn]}. dry mark: -1 = not dry, -2 = a first stage without ground (rests until a recheck
# turn), n >= 0 = the predecessor's count of changed plots when the stage ran out of ground (rests until it changes).


def _solConfig():
	"""Resolved bodies and stages (XML only). A stage whose Types are not in this game is left out (logged once)."""
	global _sol
	if _sol is None:
		terr = _index("terrain")
		feat = _index("feature")
		bld = _index("building")
		proj = _index("project")
		bodies = {}
		order = []
		for sBody, lStage1, lAll, sGreen, sName in D.BODIES:
			allT = {}
			for t in lAll:
				if t in terr:
					allT[terr[t]] = 1
			bodies[sBody] = {"all": allT, "green": terr.get(sGreen, -1), "name": sName, "feats": {}}
			order.append(sBody)
		stages = {}
		atomB = {}
		atomP = {}
		for s in D.STAGES:
			if s["body"] not in bodies:
				continue
			if s["kind"] == "terrain":
				iTo = terr.get(s["to"], -1)
			else:
				iTo = feat.get(s["to"], -1)
			iFrom = -1
			if s["from_feature"]:
				iFrom = feat.get(s["from_feature"], -1)
			if iTo < 0 or (s["from_feature"] and iFrom < 0):
				_note("Sol: stage %s left out - %s / %s not in this game" % (s["id"], s["to"], s["from_feature"]))
				continue
			fromT = {}
			for t in s["from_terrains"]:
				if t in terr:
					fromT[terr[t]] = 1
			seeds = []
			for t in s["seeds"]:
				if t in bld:
					seeds.append(bld[t])
			keep = []
			if "rillemare" in s["flags"]:
				for t in ("TERRAIN_LUNAR_RILLE", "TERRAIN_LUNAR_MARE"):
					if t in terr:
						keep.append(terr[t])
			b = bodies[s["body"]]
			if s["kind"] == "feature":
				b["feats"][iTo] = 1
			if iFrom >= 0:
				b["feats"][iFrom] = 1
			for n in s["needs"]:
				alts = [n]
				if isinstance(n, list):
					alts = n
				for a in alts:
					if a[0] in ("ww", "building") and a[1] in bld:
						atomB[bld[a[1]]] = 1
					elif a[0] == "project" and a[1] in proj:
						atomP[proj[a[1]]] = 1
			stages[s["id"]] = {"id": s["id"], "body": s["body"], "kind": s["kind"], "to": iTo, "from": iFrom,
				"fromT": fromT, "needs": s["needs"], "bonus": s["bonus"], "seeds": seeds, "keep": keep,
				"flags": s["flags"], "target": s["target_turns"], "min": s["min_milli"], "base": s["base_milli"],
				"key": s["key"], "text": s["text"], "n": int(s["id"][1:])}
		# the order of work: bodies in table order; inside a body the LATER stage first (3, 2, 1)
		work = []
		for sBody in order:
			lst = [x for x in stages.values() if x["body"] == sBody]
			lst.sort(key=lambda x: -x["n"])
			pred = {}
			for x in lst:
				for y in lst:
					if y["n"] == x["n"] - 1:
						pred[x["id"]] = y["id"]
			work.append((sBody, lst, pred))
		_sol = {"bodies": bodies, "stages": stages, "work": work, "atomB": atomB, "atomP": atomP}
	return _sol


_condMemo = {}				# atom -> value, for one Sol turn (the counts it reads do not change inside the turn)


def _cond(a, st):
	k, t = a
	if k == "stage":
		return t in st
	v = _condMemo.get(a)
	if v is None:
		v = _condLive(k, t)
		_condMemo[a] = v
	return v


def _condLive(k, t):
	if k == "project":
		i = _index("project").get(t, -1)
		return i >= 0 and GC.getGame().getProjectCreatedCount(i) > 0
	if k == "ww":
		i = _index("building").get(t, -1)
		return i >= 0 and GC.getGame().getBuildingCreatedCount(i) > 0
	if k == "building" or k == "tech":
		if k == "building":
			i = _index("building").get(t, -1)
		else:
			i = _index("tech").get(t, -1)
		if i < 0:
			return False
		for iTeam in range(GC.getMAX_TEAMS()):
			pTeam = GC.getTeam(iTeam)
			if pTeam is None or not pTeam.isAlive():
				continue
			if k == "building":
				if pTeam.getBuildingCount(i) > 0:
					return True
			elif pTeam.isHasTech(i):
				return True
		return False
	return False


def _needsMet(s, st):
	for n in s["needs"]:
		if isinstance(n, list):
			ok = False
			for a in n:
				if _cond(a, st):
					ok = True
					break
			if not ok:
				return False
		elif not _cond(n, st):
			return False
	return True


def _mult(s, st):
	m = 100
	for iPct, alts in s["bonus"]:
		for a in alts:
			if _cond(a, st):
				m += iPct
				break
	if m > D.SOL["cap"]:
		m = D.SOL["cap"]
	return m


def _speedPercent():
	global _speed
	if _speed is None:
		_speed = 600
		try:
			GAME = GC.getGame()
			v = GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()
			if v > 0:
				_speed = v
		except:
			_log("game speed")
	return _speed


def _announce(s):
	"""The one message of a stage, with its first changed plot: to every human seat, no popup."""
	text = s["text"]
	try:
		t = CyTranslator().getText(s["key"], ())
		if t and t != s["key"]:
			text = t
	except:
		pass
	iColor = -1
	try:
		iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	except:
		pass
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive() or not _isHumanSeat(pPlayer):
			continue
		CyInterface().addMessage(iPlayer, False, MESSAGE_TIME, text, None,
			InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT, None, iColor, -1, -1, False, False)
	_say("Sol: %s (%s, turn %d)" % (text, s["id"], GC.getGame().getGameTurn()))


def _solRecord(rec):
	sol = rec.get("sol")
	if sol is None:
		sol = {"on": 0, "cur": 0, "b": {}, "st": {}, "ann": [], "wake": []}
		rec["sol"] = sol
	return sol


def _solTriggers(rec, iTurn):
	"""Start every stage whose trigger holds (KS ACTIVE_STAGE: once started, never stops)."""
	global _solOn
	S = _solConfig()
	sol = rec.get("sol")
	st = {}
	if sol is not None:
		st = sol["st"]
	started = []
	bMore = True
	while bMore:					# a stage can start right after the one its trigger names
		bMore = False
		for sBody, lst, pred in S["work"]:
			for s in lst:
				if s["id"] in st or not _needsMet(s, st):
					continue
				sol = _solRecord(rec)
				st = sol["st"]
				st[s["id"]] = [iTurn, 0, _mult(s, st), 0, -1, -1]
				sol["on"] = 1
				started.append(s["id"])
				bMore = True
	if started:
		_solOn = True
		_store(rec)
		_say("Sol: stage(s) %s start (turn %d)" % (", ".join(started), iTurn))


def _solScan(rec, sol):
	"""One chunk of the one-time scan for the bodies' plots (KS BODY_PLOTS: terrain in the body's ALL_TERRAINS).
	True when the scan is complete."""
	if sol["cur"] < 0:
		return True
	S = _solConfig()
	M = GC.getMap()
	n = M.numPlots()
	bodyOf = {}
	for sBody, b in list(S["bodies"].items()):
		for t in list(b["all"].keys()):
			bodyOf[t] = sBody
	i0 = sol["cur"]
	end = i0 + SOL_SCAN_CHUNK
	if end > n:
		end = n
	for i in range(i0, end):
		sBody = bodyOf.get(M.plotByIndex(i).getTerrainType())
		if sBody is not None:
			sol["b"].setdefault(sBody, []).append(i)
	if end >= n:
		sol["cur"] = -1
		sizes = []
		for sBody in sorted(sol["b"].keys()):
			sizes.append("%s %d" % (sBody, len(sol["b"][sBody])))
		_say("Sol: body plots %s (scan of %d plots done)" % (", ".join(sizes) or "none", n))
	else:
		sol["cur"] = end
	_store(rec)
	return sol["cur"] < 0


def _readBody(sol, sBody):
	"""[[plot index, x, y, terrain, feature, is a city plot]] of a body, read live (ascending plot index)."""
	M = GC.getMap()
	out = []
	for i in sol["b"].get(sBody, []):
		p = M.plotByIndex(i)
		x, y = _xy(i)
		out.append([i, x, y, p.getTerrainType(), p.getFeatureType(), p.isCity()])
	return out


def _allCities():
	out = []
	for iPlayer in range(GC.getMAX_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive() or pPlayer.getNumCities() <= 0:
			continue
		for c in _cities(pPlayer):
			out.append((c.getX(), c.getY(), c))
	return out


def _impValidOn(p, iTerrain):
	"""KS SKIP_IMPROVEMENT: every improvement of the plot (primary and complementary layers) stays valid on the terrain
	(TerrainMakesValid, or hills with HillsMakesValid). Fresh-water / river-side validity has no Python getter: such a
	plot keeps its terrain (the safe side)."""
	imps = []
	if hasattr(p, "getImprovementInLayer"):
		for iLayer in range(3):				# NUM_IMPROVEMENT_LAYERS (round 10, apply_patches8core1.py)
			imps.append(p.getImprovementInLayer(iLayer))
	else:
		imps.append(p.getImprovementType())
	for iImp in imps:
		if iImp < 0:
			continue
		info = GC.getImprovementInfo(iImp)
		if info.getTerrainMakesValid(iTerrain):
			continue
		if p.isHills() and info.isHillsMakesValid():
			continue
		return False
	return True


def _solPick(s, plots, onBody, n, changed):
	"""The n plots the stage takes this turn (KS CANDIDATE_BASE, RING_ORDER, SKIP_*)."""
	seeds = []
	if s["seeds"]:
		for cx, cy, c in onBody:
			for iB in s["seeds"]:
				if c.hasBuilding(iB):
					seeds.append((cx, cy))
					break
	cand = []
	for row in plots:
		i, x, y, iT, iF, bCity = row
		if bCity or iT not in s["fromT"] or iF != s["from"] or i in changed or iT in s["keep"]:
			continue				# keep: DECISIONS_R12 18.4 - L3 never switches a Rille or Mare plot, anywhere
		dSeed = 9999
		for cx, cy in seeds:
			d = _dist(x, y, cx, cy)
			if d < dSeed:
				dSeed = d
		dCity = 9999
		for cx, cy, c in onBody:
			d = _dist(x, y, cx, cy)
			if d < dCity:
				dCity = d
		if dSeed <= SOL_RING:
			k = (0, dSeed, i)
		elif dCity <= SOL_RING:
			k = (1, dCity, i)
		else:
			k = (2, 0, i)
		cand.append((k, row))
	cand.sort()
	M = GC.getMap()
	iGreen = -1
	if s["kind"] == "terrain":
		iGreen = s["to"]
	out = []
	for k, row in cand:
		if len(out) >= n:
			break
		i, x, y, iT, iF, bCity = row
		if iGreen >= 0:
			p = M.plotByIndex(i)
			if "bonus" in s["flags"]:
				iBonus = p.getBonusType(-1)
				if iBonus >= 0 and not GC.getBonusInfo(iBonus).isTerrain(iGreen):
					continue
			if "improvement" in s["flags"] and not _impValidOn(p, iGreen):
				continue
		out.append(row)
	return out


def _solConvert(s, row, iTurn):
	p = GC.getMap().plotByIndex(row[0])
	if s["kind"] == "terrain":
		p.setFeatureType(-1, 0)						# KS SWITCH: the feature first
		p.setTerrainType(s["to"], True, True)
		row[3] = s["to"]
		row[4] = -1
	else:
		p.setFeatureType(s["to"], _coverNote(row[0], _coverLook(row[0], s["to"], p.getRouteType(), {})))		# KS PLACE
		row[4] = s["to"]
	_logAdd(solLog, (iTurn, s["id"], row[0]))


def _housekeep(body, plots, changed, budget, iTurn):
	"""KS HOUSEKEEP: a green plot that still carries one of the body's stage features (a hand Terraform build) loses
	it; counts against the feature budget. Done on the turns the body is read (see the module header)."""
	if body["green"] < 0:
		return
	M = GC.getMap()
	for row in plots:
		if budget["feature"] <= 0:
			return
		if row[3] == body["green"] and row[4] in body["feats"] and row[0] not in changed:
			M.plotByIndex(row[0]).setFeatureType(-1, 0)
			row[4] = -1
			changed[row[0]] = 1
			budget["feature"] = budget["feature"] - 1
			_logAdd(solLog, (iTurn, "HK", row[0]))


def _solTurn(iTurn):
	global _solOn, _solCheck
	if _solOn is None:
		rec = _records()
		_solOn = False
		if rec is not None and rec.get("sol") is not None and rec["sol"].get("on"):
			_solOn = True
	if not _solOn and not _solCheck and iTurn % SOL_TRIGGER_PERIOD != 0:
		return						# THE one test of a game in which nothing runs
	rec = _records()
	if rec is None:
		return
	if _solCheck or iTurn % SOL_TRIGGER_PERIOD == 0:
		_solCheck = False
		_condMemo.clear()
		_solTriggers(rec, iTurn)
	if not _solOn:
		return
	sol = rec["sol"]
	if not _solScan(rec, sol):
		return
	S = _solConfig()
	_condMemo.clear()
	for sBody in list(sol["b"].keys()):
		if sBody not in _bodySets:
			_bodySets[sBody] = set(sol["b"][sBody])
	speed = _speedPercent()
	budget = {"feature": D.SOL["features"], "terrain": D.SOL["terrains"]}
	changed = {}
	cities = None
	st = sol["st"]
	wake = sol.get("wake", [])
	bRecheck = iTurn % SOL_DRY_RECHECK == 0
	for sBody, lst, pred in S["work"]:
		plots = None
		onBody = None
		bWake = sBody in wake
		bodySet = _bodySets.get(sBody, {})
		bHoused = False
		for s in lst:
			row = st.get(s["id"])
			if s["n"] == 1 and not bHoused:
				bHoused = True
				if plots is not None or bWake or bRecheck:
					if plots is None:
						plots = _readBody(sol, sBody)
					_housekeep(S["bodies"][sBody], plots, changed, budget, iTurn)
			if row is None:
				continue
			while len(row) < 6:
				row.append(-1)
			iPred = -1
			if s["id"] in pred and pred[s["id"]] in st:
				iPred = st[pred[s["id"]]][3]
			bRest = row[4] != -1 and not bWake and not bRecheck and (row[4] == -2 or row[4] == iPred)
			if iTurn % SOL_BONUS_REFRESH == 0 and not bRest:
				row[2] = _mult(s, st)		# a resting stage keeps its multiplier until it acts again (no reads)
			if row[5] < 0:
				# KS N_COUNT: counted once, the first turn the stage acts (after the body scan); then fixed
				if plots is None:
					plots = _readBody(sol, sBody)
				nReach = 0
				feats = S["bodies"][sBody]["feats"]
				for r in plots:
					if not r[5] and r[3] in s["fromT"] and (r[4] == -1 or r[4] in feats):
						nReach += 1
				row[5] = nReach
			if s["target"] > 0:
				base = 1000 * row[5] // s["target"]
				if base < s["min"]:
					base = s["min"]
			else:
				base = s["base"]
			if s["n"] == 3:
				base = base * STAGE3_RATE_PERCENT // 100
			rate = base * row[2] * 6 // speed
			acc = row[1] + rate
			if acc >= 1000 and not bRest and budget[s["kind"]] > 0:
				n = acc // 1000
				if n > budget[s["kind"]]:
					n = budget[s["kind"]]
				if plots is None:
					plots = _readBody(sol, sBody)
				if onBody is None:
					if cities is None:
						cities = _allCities()
					onBody = []
					for cx, cy, c in cities:
						if _pidx(cx, cy) in bodySet:
							onBody.append((cx, cy, c))
				picks = []
				if plots:
					picks = _solPick(s, plots, onBody, n, changed)
				for r in picks:
					_solConvert(s, r, iTurn)
					changed[r[0]] = 1
				budget[s["kind"]] = budget[s["kind"]] - len(picks)
				acc = acc - 1000 * len(picks)
				row[3] = row[3] + len(picks)
				if picks and s["id"] not in sol["ann"]:
					sol["ann"].append(s["id"])		# remembered before it is said
					try:
						_announce(s)
					except:
						_log("Sol announce")
				if len(picks) < n:
					if acc > 1000:
						acc = 1000					# KS ACC_LIMIT: no candidate left
					row[4] = iPred
					if iPred < 0:
						row[4] = -2
				else:
					row[4] = -1
			elif bRest and acc > 1000:
				acc = 1000							# resting = no candidate: KS ACC_LIMIT
			lim = D.SOL["keep"] + 2 * rate
			if acc > lim:
				acc = lim
			row[1] = acc
		if bWake:
			wake.remove(sBody)
	_store(rec)


def _solTouched(pPlot):
	"""A finished build (a hand build, a live terraform) on a body plot: the body is read next turn (KS HOUSEKEEP, and
	a resting stage may have new ground). Stored, so a reload is alike."""
	if not _solOn or not _bodySets:
		return
	i = _pidx(pPlot.getX(), pPlot.getY())
	for sBody, bodySet in list(_bodySets.items()):
		if i in bodySet:
			_solWake([sBody])
			return


def _solWake(bodies):
	rec = _records()
	if rec is None or rec.get("sol") is None:
		return
	wake = rec["sol"].setdefault("wake", [])
	bChanged = False
	for b in bodies:
		if b not in wake:
			wake.append(b)
			bChanged = True
	if bChanged:
		_store(rec)


def solReport():
	"""For the bench / the Ledger: ({stage id: (start turn, acc, multiplier, plots changed, dry, N)}, {body: plots})."""
	try:
		rec = _records()
		if rec is None or rec.get("sol") is None:
			return ({}, {})
		sol = rec["sol"]
		sizes = {}
		for k, v in list(sol["b"].items()):
			sizes[k] = len(v)
		out = {}
		for k, v in list(sol["st"].items()):
			out[k] = tuple(v)
		return (out, sizes)
	except:
		_log("solReport")
		return ({}, {})

# ------------------------------------------------------------------------------------------------ 7. roads on the ground covers

_AROUND = ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1))		# bit 0 = north, then clockwise


def _roadTables():
	"""({cover that has road varieties: another cover of its body}, {route index: "path" / "maglev"})"""
	global _roads
	if _roads is None:
		features = _index("feature")
		routes = _index("route")
		covers = {}
		for sBody, types in D.ROAD_COVERS:
			row = [features.get(sType, -1) for sType in types]
			row = [i for i in row if i >= 0]
			for k in range(len(row)):
				# an art define without the road varieties (an older install): the three plain looks only
				if len(row) > 1 and GC.getFeatureInfo(row[k]).getNumVarieties() >= D.ROAD_COVER_VARIETIES:
					covers[row[k]] = row[k - 1]
		kinds = {}
		for sType, sKind in D.ROAD_KINDS:
			i = routes.get(sType, -1)
			if i >= 0:
				kinds[i] = sKind
		_roads = (covers, kinds)
	return _roads


def _routeAt(x, y, seen):
	"""The route type of a plot, -1 = none; seen = the plots read so far in this look round."""
	k = (x, y)
	r = seen.get(k)
	if r is None:
		r = -1
		p = _plotAt(x, y)
		if p is not None:
			r = p.getRouteType()
		seen[k] = r
	return r


def _armsAt(x, y, seen):
	"""The arms of the piece of road that the game draws on a plot (bit i = i x 45 degrees clockwise from north)."""
	m = 0
	for i in range(8):
		if _routeAt(x + _AROUND[i][0], y + _AROUND[i][1], seen) >= 0:
			m = m | (1 << i)
	return D.ROAD_ARMS[m]


def _plainLook(iPlot, iFeature):
	"""One of the plain looks of a stage feature (DECISIONS_R12 21): the digit of the plot in D.LOOK_TILE."""
	global _plainLooks
	if _plainLooks is None:
		_plainLooks = {}
		features = _index("feature")
		for sType, looks in D.PLAIN_LOOKS.items():
			i = features.get(sType, -1)
			# an art define without them (an older install): the looks 0, 1, 2
			if i >= 0 and GC.getFeatureInfo(i).getNumVarieties() > max(looks):
				_plainLooks[i] = looks
	x, y = _xy(iPlot)
	k = int(D.LOOK_TILE[(y % 12) * 12 + x % 12])
	if iFeature in _plainLooks:
		return _plainLooks[iFeature][k]
	return k % FEATURE_VARIETIES


def _coverLook(iPlot, iFeature, iRoute, seen):
	"""The variety a stage feature needs on a plot: a plain look, on a plot with a road the one that shows this road."""
	iPlain = _plainLook(iPlot, iFeature)
	covers, kinds = _roadTables()
	if iRoute < 0 or iFeature not in covers:
		return iPlain
	sKind = kinds.get(iRoute)
	if sKind is None:
		return iPlain
	x, y = _xy(iPlot)
	arms = _armsAt(x, y, seen)
	if sKind == "maglev":
		# its arms reach to the middle of the next plot: where a neighbour draws one towards this plot that its own piece
		# lacks, the cover would hide that half
		for i in range(8):
			if not arms & (1 << i):
				a = x + _AROUND[i][0]
				b = y + _AROUND[i][1]
				if kinds.get(_routeAt(a, b, seen)) == "maglev" and _armsAt(a, b, seen) & (1 << ((i + 4) % 8)):
					arms = arms | (1 << i)
	row = D.ROAD_LOOKS[sKind].get(arms)
	if row is None:
		return iPlain
	k = x + 2 * y
	if arms == 34:					# north-east to south-west: x + 2y is the same modulo 3 all along such a line
		k = x + y
	return row[0] + k % row[1]


def _coverNote(iPlot, iLook):
	"""Remember which covers show a road."""
	if FEATURE_VARIETIES <= iLook < D.ROAD_COVER_VARIETIES:
		_roadCovers[iPlot] = 1
	elif iPlot in _roadCovers:
		del _roadCovers[iPlot]
	return iLook


def _coverSettle(iPlot, seen):
	"""Give the cover of a plot the look that its road needs. 1 if it changed."""
	covers = _roadTables()[0]
	p = GC.getMap().plotByIndex(iPlot)
	iFeature = p.getFeatureType()
	if iFeature not in covers:
		_coverNote(iPlot, 0)
		return 0
	iLook = _coverNote(iPlot, _coverLook(iPlot, iFeature, p.getRouteType(), seen))
	if p.getFeatureVariety() == iLook:
		return 0
	# The engine makes a new picture only for a new feature TYPE (CvPlot::updateFeatureSymbol): over another cover of the
	# same body and back. Never over "no feature": that would take improvements away.
	p.setFeatureType(covers[iFeature], 0)
	p.setFeatureType(iFeature, iLook)
	return 1


def _coverPlots():
	"""The plots of Mars, the Moon and Venus (a set); empty as long as the Sol process has not read the map: then no cover
	lies there."""
	global _coverSet
	if _coverSet is None:
		rec = _records()
		if rec is None or not rec.get("sol") or rec["sol"].get("cur", 0) >= 0:
			return ()
		_coverSet = set()
		for sBody, types in D.ROAD_COVERS:
			_coverSet.update(rec["sol"]["b"].get(sBody, []))
	return _coverSet


def _coverAround(x, y):
	"""A road came or went on plot x, y: the covers whose picture it changes (a maglev looks two plots far)."""
	plots = _coverPlots()
	if not plots:
		return 0
	w, h, bx, by = _geometry()
	seen = {}
	n = 0
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			a = x + dx
			b = y + dy
			if bx:
				a = a % w
			if by:
				b = b % h
			if a >= 0 and b >= 0 and a < w and b < h and b * w + a in plots:
				n = n + _coverSettle(b * w + a, seen)
	return n


def coversSettle(bAll=True):
	"""The covers of the three bodies: all, or only those that show a road. The number of plots that changed."""
	global _coversRead
	plots = _coverPlots()
	if not plots or not _roadTables()[0]:
		return 0
	if bAll or not _coversRead:
		_coversRead = True
	else:
		plots = list(_roadCovers.keys())
	seen = {}
	n = 0
	for i in plots:
		n = n + _coverSettle(i, seen)
	return n


def onRouteBuilt(argsList):
	"""routeBuilt: (route type, x, y); also the road that a new city brings along: that city is still being made then,
	its neighbours are settled by cityBuilt."""
	try:
		x = int(argsList[1])
		y = int(argsList[2])
		if _coverPlots():
			p = _plotAt(x, y)
			if p is not None and not p.isCity():
				_coverAround(x, y)
	except:
		_log("routeBuilt")


def onUnitPillage(argsList):
	"""unitPillage: (unit, improvement, route, player)"""
	try:
		if int(argsList[2]) >= 0 and _coverPlots():
			p = argsList[0].plot()
			_coverAround(p.getX(), p.getY())
	except:
		_log("unitPillage")

# ------------------------------------------------------------------------------------------------ 6. the story pacer


def _stories():
	global _storyTable
	if _storyTable is None:
		triggers = _index("trigger")
		table = {}
		for sType, v in list(D.STORIES.items()):
			i = triggers.get(sType, -1)
			if i >= 0:
				table[i] = (STORY_SPACING * v[1] + STORY_SHIFT) % STORY_PERIOD
		_storyTable = table
	return _storyTable


def _shareEvents():
	global _shareTable
	if _shareTable is None:
		events = _index("event")
		out = []
		for sType in D.SHARE_EVENTS:
			i = events.get(sType, -1)
			if i >= 0:
				out.append(i)
		_shareTable = out
	return _shareTable


def _roundElevenRecent(iPlayer, iTurn):
	"""Did one of round 11's paced stories happen for the player in the last SHARE_LOOKBACK turns? (rebuilt15's
	getEventOccuredTurn includes expired entries; the live getEventOccured keeps a story event 2 turns - enough for the
	lookback of 2, CvPlayer::checkExpireEvent, c2cbuild14 CvPlayer.cpp 22875-22893)"""
	k = (iPlayer, iTurn)
	if k in _shareMemo:
		return _shareMemo[k]
	pPlayer = GC.getPlayer(iPlayer)
	bTurnCall = hasattr(pPlayer, "getEventOccuredTurn")
	bRecent = False
	for e in _shareEvents():
		t = -1
		if bTurnCall:
			t = pPlayer.getEventOccuredTurn(e)
		else:
			d = pPlayer.getEventOccured(e)
			if d is not None:
				t = d.iTurn
		if t >= 0 and t < iTurn and iTurn - t <= SHARE_LOOKBACK:
			bRecent = True
			break
	if len(_shareMemo) > 200:
		_shareMemo.clear()
	_shareMemo[k] = bRecent
	return bRecent


def storyTurn(argsList):
	"""Trigger PythonCanDo of the round-12 stories (hzWorldwrightStoryTurn), argsList = (EventTriggeredData,)."""
	try:
		data = argsList[0]
		iTrigger = int(data.eTrigger)
		iSlot = _stories().get(iTrigger)
		if iSlot is None:
			sType = "trigger %d" % iTrigger
			try:
				sType = GC.getEventTriggerInfo(iTrigger).getType()
			except:
				pass
			_note("storyTurn: %s calls hzWorldwrightStoryTurn but is not in HzWorldwrightData.STORIES - it never fires "
				"(run gen_kp.py)" % sType)
			return False
		iTurn = GC.getGame().getGameTurn()
		if iTurn % STORY_PERIOD != iSlot:
			return False
		iPlayer = int(data.ePlayer)
		if _storyMemo.get(iPlayer) == iTurn:
			return False				# one KE story per player per turn
		if _roundElevenRecent(iPlayer, iTurn):
			return False				# round 11 used this slot pair: wait for the next one
		_storyMemo[iPlayer] = iTurn
		return True
	except:
		_log("storyTurn")
		return False

# ------------------------------------------------------------------------------------------------ hooks


def _firstLook():
	global _first, _dirty, _solCheck
	if _first:
		return
	_first = True
	for fn, sName in ((_repairOnce, "repair"), (_automationDefault, "automation default")):
		try:
			fn()
		except:
			_log(sName)
	_dirty = True
	_solCheck = True
	try:
		rec = _records()
		if rec is not None and _config()["family"]:
			for code in rec.get("w", {}).get("CN", []):
				i = code // CODE_BASE
				_canalQueue(i % _geometry()[0], i // _geometry()[0])
	except:
		_log("canal looks at load")


def onBeginGameTurn(argsList):
	try:
		iTurn = int(argsList[0])
		_firstLook()
	except:
		_log("BeginGameTurn")
		return
	try:
		if _dirty or iTurn % RECOUNT_PERIOD == 0:
			recount()
	except:
		_log("recount")
	try:
		_auditStep()
		if _canalTodo:
			_canalFlush()
	except:
		_log("canal audit / looks")
	try:
		_solTurn(iTurn)
	except:
		_log("Sol process")
	try:
		if _solOn:
			coversSettle(iTurn % RECOUNT_PERIOD == 0)
	except:
		_log("ground covers")


def onBeginPlayerTurn(argsList):
	"""A human seat sees the markers of its works at its own turn start; works of the AIs are counted at the next game
	turn's start (at most two recounts per game turn, however many AIs dig - review KP note 5)."""
	try:
		_firstLook()
		if _canalTodo:
			_canalFlush()
		if _dirty and _isHumanSeat(GC.getPlayer(int(argsList[1]))):
			recount()
	except:
		_log("BeginPlayerTurn")


def onBeginActivePlayerTurn(argsList):
	try:
		_firstLook()
	except:
		_log("BeginActivePlayerTurn")


def onCityChanged(argsList):
	"""cityBuilt / cityAcquired / cityRazed / cityLost: a recount at the next player's turn start; while the Sol process
	runs every body is read next turn (a city plot freed or taken)."""
	global _dirty
	_dirty = True
	try:
		if _solOn:
			_solWake(list(_bodySets.keys()))
			coversSettle()
	except:
		_log("city change (Sol)")


def onBuildingBuilt(argsList):
	global _dirty, _solCheck
	try:
		iBuilding = int(argsList[1])
		if iBuilding in _config()["feeds"]:
			_dirty = True
		if iBuilding in _solConfig()["atomB"]:
			_solCheck = True
	except:
		_log("buildingBuilt")


def onProjectBuilt(argsList):
	global _solCheck
	try:
		if int(argsList[1]) in _solConfig()["atomP"]:
			_solCheck = True
	except:
		_log("projectBuilt")


def onLoad(argsList):
	resetCaches()


def onGameStart(argsList):
	global _newGame
	resetCaches()
	_newGame = True


class HzWorldwright:
	"""BUG <events module="HzWorldwright"/>: created once with the event manager."""

	def __init__(self, eventManager):
		for ev, fn in (("unitBuildImprovement", onUnitBuildImprovement), ("mapWorkCompleted", onMapWork),
				("improvementBuilt", onImprovementBuilt), ("improvementDestroyed", onImprovementDestroyed),
				("BeginGameTurn", onBeginGameTurn), ("BeginPlayerTurn", onBeginPlayerTurn),
				("BeginActivePlayerTurn", onBeginActivePlayerTurn), ("cityBuilt", onCityChanged),
				("cityAcquired", onCityChanged), ("cityRazed", onCityChanged), ("cityLost", onCityChanged),
				("routeBuilt", onRouteBuilt), ("unitPillage", onUnitPillage),
				("buildingBuilt", onBuildingBuilt), ("projectBuilt", onProjectBuilt), ("OnLoad", onLoad),
				("GameStart", onGameStart)):
			try:
				eventManager.addEventHandler(ev, fn)
			except:
				_log("register %s" % ev)
