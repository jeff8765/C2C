## HzDeepTime.py - Horizons pack, round 13 "Deep Time", batch DT: the world's climate at run time.
##
## Installed as Assets\Python\Contrib\HzDeepTime.py with its generated tables HzDeepTimeData.py (never edited by hand:
## HorizonsDev\staging\DT\_work\gen_dt.py). The pure rules (what each plot is in a world state, the ordered change
## lists) are DM's HzDeepTimeRules.py (content\r13\INTERFACE_DT_DM.md, API version 1); without it every state still
## comes with its forecast, markers, stories and Book entry, but no plot changes (logged once).
## Callers:
##   * BUG: one line <events module="HzDeepTime"/> in Assets\Config\init.xml - the class HzDeepTime below registers the
##     game events it needs and the shortcut Alt+Ctrl+F (the forecast overlay).
##   * the DLL through fenced wrappers in EntryPoints\CvRandomEventInterface.py (staging\DT\Python\wrappers_DT.py):
##     canDoHzDeepTimeStory (PythonCanDo of every round-13 story, DECISIONS_R13 15), hzDeepTimeCanAsk /
##     hzDeepTimeAnswer / hzDeepTimeAnswerHelp (the question), hzDeepTimeWarmingCanDo (the guard on the core global
##     warming trigger, decision 11).
##   * other modules: hzDeepTimeState(), hzDeepTimeIs(id), hzDeepTimeSeen(id), hzDeepTimeDrowned(iPlayer) - cheap reads.
##   * HzHistory.py (batch JK, patched by staging\DT\Python\patch_history_DT.md): the World tab and the Book's clauses
##     through HzHistory.registerTab / registerFacts, when that patch is in.
##
## 1. THE RECORD: ONE SdToolKit value ("Horizons", "deeptime"), plain data (BugData pickles it). Keys: v, t0
## (activation turn), ice (1 = the map began in an Ice Age), hdr (DM's header string), tn / fn / bn / imn (the Type
## names of terrains, features, bonuses, improvements when ids were stored - ids are remapped if the XML changed),
## base {plot: (pt, ter, feat, variety, bonus, improvement, shelfKey)} (the BASELINE of every plot the climate changed
## or the map script stored), known {plot: (pt, ter, feat)} (the value DT last wrote or held), fp {plot: 1} (flood
## plains DT placed), fx {plot: 1} (changed by someone else: left alone for good), lead (highest tech column of a
## living major team), q [[id, scheduled, begin]] (forecast, not begun; "~id" = a winter / short epoch falling back),
## off (dials of the state current at a mid-game activation), ep / ph / win (epoch, last state or phase, running winter), epd (the epoch's dials), cur (the climate's dials incl. a
## winter), map (the dials the MAP holds), seen [ids], past [ids marked past silently], hist [[turn, id, silent]],
## pulse (the state now playing out), ans (-1 not answered, 0 Living, 1 Gentle, 2 Still), dr {player: owned shelf
## plots drowned}, cnt {kind: plots}, curve [[turn, cold, sea, green, rows, dry]]. Dials = (cold, sea, green, rows, dry).
## bl (review S2): the FROZEN baseline - plot type, river side, terrain, feature of every plot at activation, one printable
## string (_blEncode); the rules' context is always built from it with "base" on top, never from the live map, so a
## save / load, a chop, a planted forest or an Earthworks change cannot move the rules' frame. road {plot: [city plots]}
## and roadMsg {city plot: owner told, or -2 - owner while owed (patch 13.1)} (decision 30). The running pulse stores its walk: walk / cut = the change items with the
## value DT expected of each plot when the state began, wet = the plots whose plot type it changed (review S1).
##
## 2. ACTIVATION. At GameStart, at MapRegen (a map regenerated at turn 0: the old record is dropped, review M1) and at
## the first turn of a game without a record: plot 0's script data "HzDT1H:" =
## an Ice Age map (C2C_Sol v4): the header and every plot's "HzDT1:" baseline move into the record and the plot strings
## are cleared; state T0 holds. Otherwise the map as it is is the baseline: the rules measure it once and DT keeps
## their header (so a later session rebuilds the same frame); every state whose key column is not above the leading
## team's highest column is marked past, silently, and the latest of them is the running epoch (no map change); its
## dials count as zero (rec "off", decision 20): every later state is taken minus them, dry never below zero.
##
## 3. THE SCHEDULE (decisions 9, 10). techAcquired of a living major team raises "lead"; every state whose column is
## reached is queued in calendar order, forecast to every human seat (with the count of the seat's improvements and
## routes on plots that will drown), and begins FORECAST turns later (scaled by game speed). A begun state plays out
## by COST (decision 23): each turn at most TURN_BUDGET cost units (hundredths: terrain change with redraw
## COST_TERRAIN, plot-type change COST_DROWN, feature-only change or a skipped plot COST_FEATURE) walk DM's ordered
## diff list (terrain / feature first, then lakes, then drownings outside-in, then coast waters); a credit of
## ceil(cost / SPAN) a turn, capped at TURN_BUDGET, makes a small state last at least SPAN turns (scaled). Drownings
## that would rebuild the map's areas (a strait, a land bridge) are held to the pulse's last turn and done together
## with ONE CyMap.recalculateAreas (not in the budget). A state still playing when the next one begins is overtaken:
## the new pulse goes from the same start dials to the new target, the plots already changed count as they are
## now. A winter is cold +1 for WINTER turns, then the epoch's dials come back; a "short" epoch (L3) falls back to
## SHORT_REST after SHORT turns.
##
## 4. THE PLOT RULES. City plots never change. A city holds its doorstep (decision 21): none of the eight plots around
## ANY city (any owner) ever turns to water - tested when the plot's turn comes. In Acts II / III a plot with an
## improvement holds (decision 8). A held plot (city, doorstep, worked: rec "hold") rejoins at the next pulse: if it no
## longer matches that pulse's target it is played on the pulse's last turn, where the hold is tested again (a razed
## city releases its doorstep). When T5 completes, a dry shelf plot DT drowns becomes TERRAIN_PLAINS for good (its new
## baseline; ocean / sea beside it turns coast) ONLY when it is held at that moment for a decision 21 / 30 reason (a
## city, a doorstep, a land road of a living city); every other one drowns in the kept pulse, and the count still dry
## without a reason after it is logged (rec keptLeft, must be 0; review N-B, decision 31). Safety net (decision 27): at activation and at every load a
## TERRAIN_HZ_SHELF land plot without a stored shelf baseline (put there by anything but the map script, e.g. an old
## normaliser) becomes TERRAIN_PLAINS. A stored shelf plot that something else changed (plot type or terrain - e.g. the
## start normaliser made it grassland) no longer holds DT's value: it is left alone for good ("foreign"), never drowns,
## and the forecast and the overlay do not count it.
## A plot whose plot type or terrain is no longer what DT expects (someone else changed it) is left alone for good -
## except salt water the engine re-terrained (CvPlot::setPlotType re-terrains two rings around every plot-type change
## by its own distance rule): that is played to its target, and every pulse end puts the salt water two rings around
## its plot-type changes to the rules' terrain (review S1). A feature is DT's to remove or replace only when it is the
## one DT expects (review S3). One failing item is skipped and logged once; the walk goes on (review S4).
## A city keeps its land road (decision 30): during Act I of an Ice Age game, at a city's founding and at each state's
## begin, DT reads the city's land area at the end of the thaw (the rules' final state, doorsteps counted as land); if
## it is below CITY_AREA_FLOOR, the fewest shelf plots that join it to a final land area of at least the floor are held
## like a doorstep (a razed city's road is released unless another city needs it); the owner is told once per city.
## Drowning and other plot-type changes go through CyPlot.reshape (r15 E1: local areas, caches), the held plots through
## setPlotType(.., False, True) - on BOTH paths DT first moves the units by Python (decision 34 a: the engine's jump
## would put a player's unit beside its own city, far away and untold) (NPC animals are killed; every other
## unit goes to the nearest plot of the whole map CvUnit::canEnterPlot lets it enter with no enemy on it, else to its
## owner's nearest city; an NPC unit with neither is removed; a unit never holds a plot - decision 31). A plot coming
## back to its baseline gets its stored bonus, feature and improvement back; a drowned shelf plot without a stored
## bonus gets a fishing bonus by plot hash (FISH_PERMILLE). A plot that dries beside a river gets flood plains where
## valid. Fresh-water shelf improvements are lost with their plot (decision 17); the forecast counts them.
##
## 5. THE QUESTION (decision 8): Living / Gentle / Still, asked once to a human seat (round 11's Surveyors form); no
## human seat = Living. Living: all; Gentle: forecasts, stories, markers, but no map change after the thaw; Still:
## nothing after the thaw (Act II never scheduled), and the core global warming event is the core's again.
##
## 6. MARKERS (decision 11): BUILDING_HZ_MARK_ICE_AGE in every city of an Ice Age game; EPOCH_<id> while the epoch /
## winter lasts; SEEN_<id> once it began (or was marked past); DROWNED_LAND in every city of a player who lost at
## least DROWNED_LAND_MIN owned shelf plots. Only markers the XML has are granted. Granted / withdrawn idempotently on
## state changes, at city founding / acquisition and once per session.
##
## 7. STORIES (decision 15): canDoHzDeepTimeStory - the trigger's (state, phase, rank) from D.STORIES; "during" = the
## state is the running epoch / phase / winter, "after" = it has begun; DT's pacer lane game turn % 8 == 5 (CENSUS E2),
## from 8 x rank turns after the state's begin on (a winter's "during" stories: any turn of the winter from rank turns
## after its begin on); one DT story per player per turn.
##
## Defensive: every hook catches its own exceptions, logs the FIRST failure of each to PythonErr.log and does nothing.
## Python 2.4 (no conditional expressions, no "with", no any() / all()); runs unchanged under Python 3 in the test.

import sys
from CvPythonExtensions import *
import HzDeepTimeData as D

GC = CyGlobalContext()

LIVING = 0
GENTLE = 1
STILL = 2
WATER = 3					# PlotTypes.PLOT_OCEAN
OVERLAY_ALPHA = 0.35		# the overlay: PlotStyles.PLOT_STYLE_BOX_FILL on PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_NUMPAD_HELP
							# (the strategy overlay's layer too); boost enums, never plain ints


def _plotType(pt):
	return {0: PlotTypes.PLOT_PEAK, 1: PlotTypes.PLOT_HILLS, 2: PlotTypes.PLOT_LAND, 3: PlotTypes.PLOT_OCEAN}[pt]

# ---------------------------------------------------------------------------------------------------------- state
_errors = []
_types = {}					# kind -> {Type: index}
_geo = None
_speed = None
_cols = None				# tech index -> column
_R = None					# the rules module (or False when missing)
_ctx = None					# DM's prepared context (session)
_states = {}				# dials -> state dict of the rules (session)
_diffs = {}					# (dialsA, dialsB) -> (main list, cut list) (session)
_view = None				# cached reads for the API and the stories
_first = False
_newGame = False
_overlayOn = False
_storyMemo = {}				# player -> (turn, the trigger whose turn it is on DT's lane)
_bl = None					# the frozen baseline decoded (session)
_salt = None				# {terrain id: 1} of the salt-water families COAST / SEA / OCEAN (session)
roadVisits = [0]			# decision 30: plots the land-road searches looked at (tests: no whole-map walk on quiet turns)
pulseLog = []				# (turn, state id, walked, applied, skipped, held done, cost spent, last, credit a turn) - tests / bench
msgLog = []					# (turn, player, text)
beginLog = []				# (turn, state id or "~id", the climate's dials then, plot changes) - tests / bench
markerLog = []				# (turn, owner, city id, marker index, granted 1 / withdrawn 0)
skipLog = {}				# reason -> count (session)


def resetCaches():
	global _types, _geo, _speed, _cols, _ctx, _states, _diffs, _view, _first, _newGame, _storyMemo, _bl, _salt
	global _storyTable, _reqTable, _storyTurn, _doomSrc, _doomSets
	_doomSrc = None
	_doomSets = None
	_storyTurn = None
	_storyTable = None
	_reqTable = None
	_bl = None
	_salt = None
	_types = {}
	_geo = None
	_speed = None
	_cols = None
	_ctx = None
	_states = {}
	_diffs = {}
	_view = None
	_first = False
	_newGame = False
	_storyMemo = {}
	_gridMemo[0] = None


def _note(what):
	if what in _errors:
		return
	_errors.append(what)
	try:
		sys.stderr.write("HzDeepTime: %s - not logged again\n" % what)
	except:
		pass


def _log(where):
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzDeepTime: %s failed (%s: %s) - nothing done; further failures of it are not logged\n"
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
		sys.stdout.write("HzDeepTime: %s\n" % line)
	except:
		pass


def _logAdd(lst, item):
	lst.append(item)
	if len(lst) > D.LOG_MAX:
		del lst[:len(lst) - D.LOG_MAX]


def _skip(reason):
	skipLog[reason] = skipLog.get(reason, 0) + 1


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
	"terrain": ("getNumTerrainInfos", "getTerrainInfo"),
	"feature": ("getNumFeatureInfos", "getFeatureInfo"),
	"bonus": ("getNumBonusInfos", "getBonusInfo"),
	"improvement": ("getNumImprovementInfos", "getImprovementInfo"),
	"trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
	"tech": ("getNumTechInfos", "getTechInfo"),
	"event": ("getNumEventInfos", "getEventInfo"),
}


def _index(kind):
	"""{Type: index} from the infos (never getInfoTypeForString: an unknown name is written to Xml_MissingTypes.log)."""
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


def _names(kind):
	table = _index(kind)
	out = [""] * len(table)
	for k, i in table.items():
		if 0 <= i < len(out):
			out[i] = k
	return out


def _records():
	try:
		import SdToolKit
		rec = SdToolKit.sdGetGlobal(D.RECORD_MOD, D.RECORD_KEY)
		if rec is None:
			rec = {}
		if rec and _gridWait():
			return None
		if rec.get("hdr"):
			hw, nw = _hdrWidths(rec)
			if hw > 0 and hw != _geometry()[0]:
				# patch 16.1: a map that grew east before HzGrowRemap converted this record - wait, write nothing
				_note("the record is %d plots wide, the map %d: waiting for the Sun room conversion" % (hw,
					_geometry()[0]))
				return None
		return rec
	except:
		_log("records")
		return None


_gridMemo = [None]		# review 16.1: False once this session's map is known to need no wait (_gridWait)


def _gridWait():
	"""Review 16.1 (grow\REVIEW_161.md, R3): True while this is a C2C_Sol map the engine grew east (188 x 164) whose
	Deep Time record HzGrowRemap has not converted yet - also a record without the rules' header (not active yet: the
	map script's stored strings are plot-indexed as well). Not waiting: any other grid or script, the "deeptime" remap
	flag set, or the Sun room laid out by the map script (HzGrow state "new"). Only the final answer False is kept."""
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
	if isinstance(gr, dict) and isinstance(gr.get("done"), dict) and "deeptime" in gr["done"]:
		_gridMemo[0] = False
		return False
	sr = SdToolKit.sdGetGlobal("Horizons", "sunroom")
	if isinstance(sr, dict) and sr.get("st") == "new":
		_gridMemo[0] = False
		return False
	if not _startQuiet(sr):
		_note("the map grew east and the Deep Time record is not converted yet (HzGrow / HzGrowRemap): waiting")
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
	global _view
	import SdToolKit
	SdToolKit.sdSetGlobal(D.RECORD_MOD, D.RECORD_KEY, rec)
	_view = None


def _isHumanSeat(pPlayer):
	try:
		if pPlayer.isHuman():
			return True
		if hasattr(pPlayer, "isHumanDisabled") and pPlayer.isHumanDisabled():
			return True
	except:
		pass
	return False


def _humans():
	out = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p is not None and p.isAlive() and _isHumanSeat(p):
			out.append(i)
	return out


def _cities(pPlayer):
	try:
		return list(pPlayer.cities())
	except:
		return []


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


def _xy(i):
	w = _geometry()[0]
	return (i % w, i // w)


def _neighbours(i):
	w, h, bx, by = _geometry()
	x, y = i % w, i // w
	out = []
	for dx, dy in ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)):
		nx = x + dx
		ny = y + dy
		if bx:
			nx = nx % w
		if by:
			ny = ny % h
		if 0 <= nx < w and 0 <= ny < h:
			out.append(ny * w + nx)
	return out


def _hash(i):
	return ((i + 1) * 2654435761) % 4294967296


_nwMemo = [None, 0, 0]			# patch 16.1: (header string, its width, its noise width)


def _hdrWidths(rec):
	"""patch 16.1: (W, nw) of the record's header (0, 0 without one); nw = W unless the map grew east."""
	s = rec.get("hdr") or ""
	if _nwMemo[0] is not s:
		w = 0
		nw = 0
		for part in s[7:].split(";"):
			if part[:2] == "W=":
				w = int(part[2:])
			elif part[:3] == "nw=":
				nw = int(part[3:])
		if nw <= 0:
			nw = w
		_nwMemo[0] = s
		_nwMemo[1] = w
		_nwMemo[2] = nw
	return _nwMemo[1], _nwMemo[2]


def _noise(rec, i):
	"""patch 16.1: the plot's index on the grid the game began with (HzDeepTimeRules.nz)."""
	w = _geometry()[0]
	hw, nw = _hdrWidths(rec)
	if nw <= 0:
		return i
	return (i // w) * nw + i % w


def _speedPercent():
	global _speed
	if _speed is None:
		_speed = 100
		try:
			v = GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent()
			if v > 0:
				_speed = v
		except:
			_log("game speed")
	return _speed


def _scaled(n, cap):
	v = (n * _speedPercent() + 50) // 100
	if v > cap:
		v = cap
	if v < 1:
		v = 1
	return v


def _tx(key, args, fallback):
	"""The game text of key; else the fallback (a format string, or a function of args)."""
	try:
		t = CyTranslator().getText(key, args)
		if t and t != key:
			return t
	except:
		pass
	try:
		if callable(fallback):
			return fallback(args)
		return fallback % args
	except:
		return str(fallback)


def _n(n, one, many):
	"""n with its noun, singular for 1."""
	if n == 1:
		return "1 " + one
	return "%d %s" % (n, many)


def _message(iPlayer, text, x=-1, y=-1):
	iColor = -1
	try:
		iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	except:
		pass
	bArrow = x >= 0
	try:
		CyInterface().addMessage(iPlayer, True, D.MESSAGE_TIME, text, None,
			InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT, None, iColor, x, y, bArrow, bArrow)
	except:
		_log("message")
	_logAdd(msgLog, (GC.getGame().getGameTurn(), iPlayer, text))

# ---------------------------------------------------------------------------------------------------------- tables
_stateTable = None


def _state(sId):
	"""{id, act, kind, col, dials, epoch} of a calendar entry (from D.STATES)."""
	global _stateTable
	if _stateTable is None:
		t = {}
		order = []
		for row in D.STATES:
			sid, act, kind, col, cold, sea, green, rows, dry, epoch = row
			t[sid] = {"id": sid, "act": act, "kind": kind, "col": col, "dials": (cold, sea, green, rows, dry),
				"epoch": epoch, "n": len(order)}
			order.append(sid)
		t["_order"] = order
		_stateTable = t
	return _stateTable.get(sId)


def _order():
	_state("T0")
	return _stateTable["_order"]


def _dialsOf(rec, sId):
	"""A state's dials in THIS game (decision 20): the table's absolute dials minus the dials of the state that was
	current when DT was activated mid-game (rec["off"]; zero in an Ice Age game), dry never below zero."""
	s = _state(sId)
	cold, sea, green, rows, dry = s["dials"]
	off = rec.get("off") or (0, 0, 0, 0, 0)
	rows = max(-D.ROWS_MAX, min(D.ROWS_MAX, rows - off[3]))
	dry = max(0, min(D.DRY_MAX, dry - off[4]))
	return (max(0, cold - off[0]), max(0, sea - off[1]), max(0, green - off[2]), rows, dry)


def _winterOf(d):
	"""A volcanic winter: one cold row more than the dials d, capped at ROWS_MAX (decision 20)."""
	return (d[0], d[1], d[2], min(D.ROWS_MAX, d[3] + 1), d[4])


def _techColumns():
	global _cols
	if _cols is None:
		out = []
		for i in range(GC.getNumTechInfos()):
			c = -1
			try:
				c = GC.getTechInfo(i).getGridX()
			except:
				pass
			out.append(c)
		_cols = out
	return _cols


def _majorTeam(iTeam):
	try:
		if iTeam < 0 or iTeam >= GC.getMAX_PC_TEAMS():
			return False
		t = GC.getTeam(iTeam)
		if not t.isAlive():
			return False
		if hasattr(t, "isNPC") and t.isNPC():
			return False
		return True
	except:
		return False


def _leadColumn():
	cols = _techColumns()
	best = 0
	for iTeam in range(GC.getMAX_PC_TEAMS()):
		if not _majorTeam(iTeam):
			continue
		t = GC.getTeam(iTeam)
		for i in range(len(cols)):
			if cols[i] > best and t.isHasTech(i):
				best = cols[i]
	return best

# ---------------------------------------------------------------------------------------------------------- the rules


def _rules():
	global _R
	if _R is None:
		try:
			import HzDeepTimeRules
			_R = HzDeepTimeRules
		except:
			_R = False
			_note("HzDeepTimeRules.py is not installed or failed to import - the climate changes no plot")
	return _R


def _remap(rec):
	"""Stored ids were taken with the Type lists in the record: map them to the live lists when those differ."""
	for kind, key in (("terrain", "tn"), ("feature", "fn"), ("bonus", "bn"), ("improvement", "imn")):
		live = _names(kind)
		old = rec.get(key)
		if old is None:
			rec[key] = live
			continue
		if old == live:
			continue
		idx = _index(kind)
		m = {}
		for i in range(len(old)):
			m[i] = idx.get(old[i], -1)
		rec[key] = live
		if kind in ("terrain", "feature") and rec.get("bl"):
			_blRemap(rec, kind, m)
		slot = {"terrain": 1, "feature": 2, "bonus": 4, "improvement": 5}[kind]
		for d in (rec.get("base", {}), rec.get("known", {})):
			for k in list(d.keys()):
				v = list(d[k])
				if slot < len(v) and v[slot] >= 0:
					v[slot] = m.get(v[slot], -1)
				d[k] = tuple(v)
		_note("%s ids remapped (the XML changed since they were stored)" % kind)


_A64 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"


def _blEncode(pt, river, ter, feat):
	"""review S2: the frozen baseline as one printable string (BugData pickles it with protocol 0): per plot five
	characters (plot type x 2 + river, terrain + 1, feature + 1 in base 64), a run of equal plots as "tok*n."."""
	A = _A64
	out = []
	prev = None
	run = 0
	for i in range(len(pt)):
		t = ter[i] + 1
		f = feat[i] + 1
		tok = A[pt[i] * 2 + river[i]] + A[t // 64] + A[t % 64] + A[f // 64] + A[f % 64]
		if tok == prev:
			run += 1
			continue
		if prev is not None:
			out.append(_blRun(prev, run))
		prev = tok
		run = 1
	if prev is not None:
		out.append(_blRun(prev, run))
	return "".join(out)


def _blRun(tok, run):
	if run == 1:
		return tok
	return "%s*%d." % (tok, run)


def _blDecode(s, n):
	"""(pt, river, ter, feat) lists of n plots, or None when the string does not fit the map."""
	V = {}
	for k in range(64):
		V[_A64[k]] = k
	pt = [0] * n
	river = [0] * n
	ter = [0] * n
	feat = [0] * n
	i = 0
	k = 0
	L = len(s)
	try:
		while k < L and i < n:
			tok = s[k:k + 5]
			k += 5
			run = 1
			if k < L and s[k] == "*":
				e = s.find(".", k)
				run = int(s[k + 1:e])
				k = e + 1
			a = V[tok[0]]
			t = V[tok[1]] * 64 + V[tok[2]] - 1
			f = V[tok[3]] * 64 + V[tok[4]] - 1
			for j in range(i, min(n, i + run)):
				pt[j] = a // 2
				river[j] = a % 2
				ter[j] = t
				feat[j] = f
			i += run
	except:
		return None
	if i != n or k != L:
		return None
	return (pt, river, ter, feat)


def _freeze(rec):
	"""review S2: the baseline of every plot the map script did not store, frozen when DT activates (the live map then):
	plot type, river side, terrain, feature. Every later session builds the rules' context from this, never from the
	live map - a worker's chop, a planted forest, an Earthworks greening or a river edge DT cleared cannot shift the
	rules' frame, the walk of a running state or the next state's targets."""
	global _bl
	M = GC.getMap()
	w, h, bx, by = _geometry()
	n = w * h
	pt = [0] * n
	ter = [0] * n
	feat = [0] * n
	river = [0] * n
	for i in range(n):
		p = M.plotByIndex(i)
		pt[i] = int(p.getPlotType())
		ter[i] = p.getTerrainType()
		feat[i] = p.getFeatureType()
		if p.isRiverSide():
			river[i] = 1
	rec["bl"] = _blEncode(pt, river, ter, feat)
	_bl = (pt, river, ter, feat)
	return _bl


def _frozen(rec):
	global _bl
	if _bl is None:
		w, h, bx, by = _geometry()
		if rec.get("bl"):
			_bl = _blDecode(rec["bl"], w * h)
			if _bl is None:
				_note("the frozen baseline does not fit this map - frozen again from the live map")
		if _bl is None:
			_freeze(rec)		# a record from before the review fixes: frozen now, once
			if rec.get("v"):
				_store(rec)
	return _bl


def _blRemap(rec, kind, m):
	global _bl
	w, h, bx, by = _geometry()
	v = _blDecode(rec["bl"], w * h)
	if v is None:
		return
	pt, river, ter, feat = v
	lst = ter
	if kind == "feature":
		lst = feat
	for i in range(len(lst)):
		if lst[i] >= 0:
			lst[i] = m.get(lst[i], -1)
	rec["bl"] = _blEncode(pt, river, ter, feat)
	_bl = None


def _grid(rec):
	"""The baseline grid: the frozen baseline (review S2) with every stored baseline put back."""
	w, h, bx, by = _geometry()
	n = w * h
	fpt, friver, fter, ffeat = _frozen(rec)
	pt = list(fpt)
	ter = list(fter)
	feat = list(ffeat)
	river = list(friver)
	base = rec.get("base", {})
	for i, v in base.items():
		if 0 <= i < n:
			pt[i] = v[0]
			ter[i] = v[1]
			feat[i] = v[2]
	return {"W": w, "H": h, "wrapX": int(bx), "wrapY": int(by), "pt": pt, "ter": ter, "feat": feat, "river": river}


def _featOk():
	out = {}
	nT = GC.getNumTerrainInfos()
	for f in range(GC.getNumFeatureInfos()):
		info = GC.getFeatureInfo(f)
		d = {}
		for t in range(nT):
			try:
				if info.isTerrain(t):
					d[t] = 1
			except:
				pass
		out[f] = d
	return out


def _oceanMin():
	try:
		return GC.getWorldInfo(GC.getMap().getWorldSize()).getOceanMinAreaSize()
	except:
		return 26


def _context(rec):
	"""DM's prepared context of this game's baseline (session cache); None without the rules."""
	global _ctx
	if _ctx is not None:
		return _ctx
	R = _rules()
	if not R:
		return None
	t0 = _clock()
	grid = _grid(rec)
	tn = _names("terrain")
	fn = _names("feature")
	grid["zone"] = R.earthZone(grid, tn)
	hdr = None
	if rec.get("hdr"):
		hdr = R.unpackHeader(rec["hdr"])
		if hdr is None:
			_note("rules header version differs - re-measured (the rules module changed since this game began)")
	stored = None
	if rec.get("ice"):
		stored = rec.get("base", {})		# the map script's strings (shelf key > 0); DT's own snapshots carry key -1
	_ctx = R.prepare(grid, tn, fn, _featOk(), None, _oceanMin(), hdr, stored, None)
	if not rec.get("hdr"):
		try:
			rec["hdr"] = R.packHeader(_ctx)
			_store(rec)
		except:
			_log("store the rules' header")
	_say("rules prepared in %.2f s" % (_clock() - t0))
	return _ctx


def _world(rec, dials):
	S = _states.get(dials)
	if S is None:
		R = _rules()
		ctx = _context(rec)
		if not R or ctx is None:
			return None
		cold, sea, green, rows, dry = dials
		S = R.world(ctx, cold, sea, green, rows, dry)
		_states[dials] = S
	return S


def _diff(rec, A, B):
	"""(main, cut): DM's ordered change list from dials A to dials B; phase-4 keys >= 1000 (a drowning that cuts a
	bridge or opens a strait) go to `cut`, played on the pulse's last turn."""
	k = (A, B)
	v = _diffs.get(k)
	if v is None:
		R = _rules()
		SA = _world(rec, A)
		SB = _world(rec, B)
		if not R or SA is None or SB is None:
			return ([], [])
		main = []
		cut = []
		for it in R.diff(_ctx, SA, SB):
			if it[0] == 4 and it[1] >= 1000:
				cut.append(it)
			else:
				main.append(it)
		v = (main, cut)
		_diffs[k] = v
	return v

# ---------------------------------------------------------------------------------------------------------- the view


def _viewOf(rec=None):
	global _view
	if _view is None:
		if rec is None:
			rec = _records()
		if rec is None or not rec.get("v"):
			_view = {"on": 0, "ep": "", "ph": "", "win": "", "seen": {}, "ice": 0, "ans": -1, "begin": {}}
		else:
			seen = {}
			for s in rec.get("seen", []):
				seen[s] = 1
			begin = {}
			for h in rec.get("hist", []):
				begin[h[1]] = h[0]
			_view = {"on": 1, "ep": rec.get("ep", ""), "ph": rec.get("ph", ""), "win": rec.get("win", ""), "seen": seen,
				"ice": rec.get("ice", 0), "ans": rec.get("ans", -1), "begin": begin}
	return _view


def hzDeepTimeState():
	"""The running state id ("" before activation): a winter while it lasts, else the last state / phase."""
	try:
		v = _viewOf()
		return v["win"] or v["ph"] or v["ep"]
	except:
		_log("hzDeepTimeState")
		return ""


def hzDeepTimeIs(sId):
	try:
		v = _viewOf()
		return sId in (v["ep"], v["ph"], v["win"]) and sId != ""
	except:
		_log("hzDeepTimeIs")
		return False


def hzDeepTimeSeen(sId):
	try:
		return sId in _viewOf()["seen"]
	except:
		_log("hzDeepTimeSeen")
		return False


def hzDeepTimeDrowned(iPlayer):
	try:
		rec = _records()
		if rec is None:
			return 0
		return rec.get("dr", {}).get(iPlayer, 0)
	except:
		_log("hzDeepTimeDrowned")
		return 0


def _answer(rec):
	a = rec.get("ans", -1)
	if a < 0:
		return LIVING
	return a

# ---------------------------------------------------------------------------------------------------------- activation


def _netShelf(rec):
	"""decision 27: a Shelf Plain without a stored shelf baseline becomes TERRAIN_PLAINS (one pass over the map)."""
	idx = _index("terrain")
	iS = idx.get(D.SHELF_TERRAIN, -1)
	iP = idx.get("TERRAIN_PLAINS", -1)
	if iS < 0 or iP < 0:
		return 0
	M = GC.getMap()
	w, h, bx, by = _geometry()
	base = rec.get("base", {})
	n = 0
	conv = []
	for i in range(w * h):
		p = M.plotByIndex(i)
		if p.getTerrainType() != iS or p.isWater():
			continue
		b = base.get(i)
		if b is not None and len(b) > 6 and b[6] > 0:
			continue							# the map script's own shelf
		k = rec.get("known", {}).get(i)
		if k is not None and k[1] == iS:
			continue							# DT's own: the end of Act I is still playing it to Plains
		p.setTerrainType(iP, True, True)
		_keepValidFeature(p)
		_dropInvalidImprovement(p)
		for d in (rec.get("known", {}), rec.get("fx", {}), rec.get("hold", {})):
			if i in d:
				del d[i]
		if b is not None:
			del base[i]
		conv.append(i)
		n += 1
	if n:
		if rec.get("bl"):
			_blSet(rec, conv)		# Plains is their baseline from now on, as for those found at activation
		_say("%d Shelf Plain plots without a stored baseline became Plains (decision 27)" % n)
	return n


def _blSet(rec, plots):
	"""the frozen baseline of these plots becomes their live value (decision 27's safety net after activation)"""
	global _bl, _ctx, _states, _diffs
	w, h, bx, by = _geometry()
	v = _blDecode(rec["bl"], w * h)
	if v is None:
		return
	pt, river, ter, feat = v
	M = GC.getMap()
	for i in plots:
		p = M.plotByIndex(i)
		pt[i] = int(p.getPlotType())
		ter[i] = p.getTerrainType()
		feat[i] = p.getFeatureType()
	rec["bl"] = _blEncode(pt, river, ter, feat)
	_bl = None
	_ctx = None
	_states = {}
	_diffs = {}


def _willChange(rec, it, SA):
	"""What the forecast and the overlay show: the change will really be played (not a city, not a plot someone else
	changed, not the doorstep or the land road of a city)."""
	return not _why(rec, it, SA)


def _why(rec, it, SA):
	"""0 when the change will be played, else why not (as _check, without side effects)."""
	i = it[2]
	if i in rec["fx"]:
		return "foreign"
	p = GC.getMap().plotByIndex(i)
	if p.isCity():
		return "city"
	if not _sameAs(p, _fromOf(rec, it, SA)):
		return "foreign"
	return _heldDry(rec, it, p)


def _heldDry(rec, it, p):
	"""decision 21 / 30: a drowning that does not happen - the doorstep of a city, a plot of a city's land road."""
	if it[3] == WATER and int(p.getPlotType()) != WATER:
		if _besideCity(it[2]):
			return "doorstep"
		if it[2] in rec.get("road", {}):
			return "road"
	return 0


def _saltSet():
	global _salt
	if _salt is None:
		d = {}
		tn = _names("terrain")
		for t in range(len(tn)):
			for fam in ("TERRAIN_COAST", "TERRAIN_SEA", "TERRAIN_OCEAN"):
				if tn[t] == fam or tn[t].startswith(fam + "_"):
					d[t] = 1
		_salt = d
	return _salt


def _sameAs(p, e):
	"""review S1: the live plot still holds what DT expects. Water whose live terrain is salt (coast / sea / ocean) and
	which DT expects as any water counts as the same: the engine re-terrains the water two rings around every plot-type
	change by its own distance rule (CvPlot::setPlotType -> correctWaterTerrains); DT plays it to its target."""
	lp = int(p.getPlotType())
	lt = p.getTerrainType()
	if lp == e[0] and lt == e[1]:
		return True
	if lp == WATER and e[0] == WATER and lt in _saltSet():
		return True
	return False


def _fromOf(rec, it, SA):
	"""What DT expects of the item's plot: its own last value, else the value stored with the walk when the state
	began (review S2), else the rules' value in state A."""
	k = rec["known"].get(it[2])
	if k is not None:
		return k
	if len(it) >= 10:
		return (it[7], it[8], it[9])
	return _rules().target(_ctx, SA, it[2])


def _readMapScript(rec):
	"""An Ice Age map (C2C_Sol v4): header on plot 0, baselines on the changed plots -> the record; strings cleared."""
	M = GC.getMap()
	p0 = M.plotByIndex(0)
	s = ""
	try:
		s = p0.getScriptData()
	except:
		pass
	if not s or not s.startswith("HzDT1H:"):
		return False
	R = _rules()
	rec["ice"] = 1
	rec["hdr"] = s
	p0.setScriptData("")
	n = 0
	base = rec.setdefault("base", {})
	w, h, bx, by = _geometry()
	for i in range(w * h):
		p = M.plotByIndex(i)
		t = p.getScriptData()
		if t and t.startswith("HzDT1:"):
			v = None
			if R:
				v = R.unpackPlot(t)
			if v is not None:
				base[i] = tuple(v)
				n += 1
			p.setScriptData("")
	_say("Ice Age map: %d stored plots" % n)
	return True


def _activate(rec):
	iTurn = GC.getGame().getGameTurn()
	rec["v"] = 1
	rec["t0"] = iTurn
	rec.setdefault("base", {})
	rec["known"] = {}
	rec["fp"] = {}
	rec["fx"] = {}
	rec["hold"] = {}
	rec["q"] = []
	rec["seen"] = []
	rec["past"] = []
	rec["hist"] = []
	rec["pulse"] = None
	rec["dr"] = {}
	rec["cnt"] = {}
	rec["curve"] = []
	rec["ice"] = 0
	rec["off"] = (0, 0, 0, 0, 0)
	rec["ans"] = -1
	if not _humans():
		rec["ans"] = LIVING			# no human seat: Living without a question
	for kind, key in (("terrain", "tn"), ("feature", "fn"), ("bonus", "bn"), ("improvement", "imn")):
		rec[key] = _names(kind)
	ice = _readMapScript(rec)
	_netShelf(rec)
	_freeze(rec)					# review S2: the rules' frame never moves after this
	rec["road"] = {}
	rec["roadMsg"] = {}
	rec["lead"] = _leadColumn()
	zero = (0, 0, 0, 0, 0)
	if ice:
		d0 = _dialsOf(rec, "T0")
		rec["ep"] = "T0"
		rec["ph"] = "T0"
		rec["win"] = ""
		rec["epd"] = d0
		rec["cur"] = d0
		rec["map"] = d0
		rec["seen"] = ["T0"]
		rec["hist"] = [[iTurn, "T0", 0]]
		rec["curve"] = [[iTurn] + list(d0)]
		_schedule(rec, iTurn)		# a late start era: the states already reached are queued and play out
	else:
		rec["ep"] = ""
		rec["ph"] = ""
		rec["win"] = ""
		rec["epd"] = zero
		rec["cur"] = zero
		rec["map"] = zero
		for sId in _order():
			s = _state(sId)
			if s["act"] != 2 or s["col"] > rec["lead"]:
				continue
			rec["past"].append(sId)
			rec["seen"].append(sId)
			rec["hist"].append([iTurn, sId, 1])
			if s["kind"] in ("state", "short"):
				rec["ep"] = s["epoch"]
				rec["ph"] = sId
			elif s["kind"] == "phase":
				rec["ph"] = sId
		if rec["ph"]:
			rec["off"] = _state(rec["ph"])["dials"]	# decision 20: the state current at activation counts as zero
		rec["curve"] = [[iTurn] + list(zero)]
		try:
			_context(rec)			# measure the baseline frame now and keep the rules' header (section 2)
		except:
			_log("activation: measure the baseline")
	_store(rec)
	_say("activated at turn %d: ice %d, lead column %d, epoch %s, past %s" % (iTurn, rec["ice"], rec["lead"],
		rec["ep"] or "-", ",".join(rec["past"]) or "-"))


def _ensure():
	"""The record, activated if needed; None when SdToolKit cannot be used."""
	rec = _records()
	if rec is None:
		return None
	if not rec.get("v"):
		_activate(rec)
	return rec

# ---------------------------------------------------------------------------------------------------------- schedule


def _queued(rec, sId):
	for e in rec.get("q", []):
		if e[0] == sId:
			return True
	return False


def _schedule(rec, iTurn):
	"""Queue every state whose column is reached (calendar order), with its forecast."""
	added = []
	for sId in _order():
		s = _state(sId)
		if s["col"] > rec.get("lead", 0):
			break
		if s["act"] == 1 and not rec.get("ice"):
			continue
		if sId in rec.get("seen", []) or sId in rec.get("past", []) or _queued(rec, sId):
			continue
		if s["act"] >= 2 and _answer(rec) == STILL:
			continue
		f = _scaled(D.FORECAST, D.FORECAST_MAX)
		rec["q"].append([sId, iTurn, iTurn + f])
		added.append(sId)
	if added:
		_store(rec)
		for sId in added:
			try:
				_forecast(rec, sId)
			except:
				_log("forecast")
	return added


def _mapAllowed(rec, sId):
	s = _state(sId.lstrip("~"))
	if s is None:
		return False
	if s["act"] == 1:
		return True
	if _geometry()[3]:
		return False				# review note 8: a wrap-Y map has no poles and no equator - Act II leaves it alone
	return _answer(rec) == LIVING


def _forecast(rec, sId):
	"""The forecast message to every human seat, with what would drown of the seat's own."""
	e = None
	for x in rec["q"]:
		if x[0] == sId:
			e = x
	turns = e[2] - GC.getGame().getGameTurn()
	name = _tx("TXT_KEY_HZ_DT_STATE_%s" % sId, (), D.NAME.get(sId, sId))
	risk = {}
	humans = _humans()
	wet = 0
	if _mapAllowed(rec, sId):
		A = tuple(rec["map"])
		B = _plannedDials(rec, sId)
		main, cut = _diff(rec, A, B)
		M = GC.getMap()
		reach = {}
		for iPlayer in humans:
			for c in _cities(GC.getPlayer(iPlayer)):
				for k in range(GC.getNUM_CITY_PLOTS()):
					q = c.getCityIndexPlot(k)
					if q is not None:
						reach[(iPlayer, M.plotNum(q.getX(), q.getY()))] = 1
		SA = _world(rec, A)
		for it in main + cut:
			if it[6] not in ("drown", "lakefill"):
				continue
			wet += 1
			i = it[2]
			p = M.plotByIndex(i)
			if SA is None or not _willChange(rec, it, SA):
				continue						# settled shore is kept (decision 21), changed plots left alone (27)
			o = p.getOwner()
			for iPlayer in humans:
				r = risk.setdefault(iPlayer, [0, 0, 0])
				if (iPlayer, i) in reach:
					r[0] += 1
				if o == iPlayer:
					if p.getImprovementType() >= 0:
						r[1] += 1
					if p.getRouteType() >= 0:
						r[2] += 1
	for iPlayer in humans:
		r = risk.get(iPlayer, [0, 0, 0])
		if wet:
			t = _tx("TXT_KEY_HZ_DT_MSG_FORECAST_RISK", (name, turns, r[0], r[1], r[2]),
				lambda a: "Forecast: %s will begin in %s. The sea will take %s within reach of your cities, with %s and %s of yours. The shore next to a city is kept: the eight plots around every city never drown, and no city loses its land road to the mainland."
				% (a[0], _n(a[1], "turn", "turns"), _n(a[2], "plot", "plots"), _n(a[3], "improvement", "improvements"), _n(a[4], "route", "routes")))
		else:
			t = _tx("TXT_KEY_HZ_DT_MSG_FORECAST", (name, turns), lambda a: "Forecast: %s will begin in %s." % (a[0], _n(a[1], "turn", "turns")))
		_message(iPlayer, t)
	_say("forecast %s: begins at turn %d" % (sId, e[2]))


def _plannedDials(rec, sId):
	"""The climate dials a queued state will bring (the queue before it taken into account for winters)."""
	s = _state(sId)
	if s["kind"] == "winter":
		epd = tuple(rec["epd"])
		return _winterOf(epd)
	return _dialsOf(rec, sId)

# ---------------------------------------------------------------------------------------------------------- begin


def _begin(rec, entry):
	sId = entry[0]
	iTurn = GC.getGame().getGameTurn()
	rec["q"].remove(entry)
	quiet = False
	if sId.startswith("~"):
		base = sId[1:]
		s = _state(base)
		if s["kind"] == "winter":
			if rec.get("win") != base:
				_store(rec)
				return						# the winter was already ended by a new epoch
			rec["win"] = ""
			rec["cur"] = tuple(rec["epd"])
			for iPlayer in _humans():
				_message(iPlayer, _tx("TXT_KEY_HZ_DT_MSG_WINTER_END", (), "The volcanic winter has passed."))
		else:
			if rec.get("ep") != s["epoch"]:
				_store(rec)
				return						# a later epoch began meanwhile
			back = D.SHORT_REST.get(base, "L8")
			rest = _dialsOf(rec, back)		# back to the epoch before the short one: its dials, its name
			rec["epd"] = tuple(rest)
			rec["ep"] = back
			rec["ph"] = back
			if rec.get("win"):
				rec["cur"] = _winterOf(rest)
			else:
				rec["cur"] = tuple(rest)
		quiet = True
		act = s["act"]
	else:
		s = _state(sId)
		act = s["act"]
		kind = s["kind"]
		dials = _dialsOf(rec, sId)
		if kind == "winter":
			epd = tuple(rec["epd"])
			rec["win"] = sId
			rec["cur"] = _winterOf(epd)
			rec["q"].append(["~" + sId, iTurn, iTurn + _scaled(D.WINTER, D.WINTER_MAX)])
		else:
			if kind in ("state", "short"):
				rec["ep"] = s["epoch"]
				rec["win"] = ""
			rec["ph"] = sId
			rec["epd"] = dials
			rec["cur"] = dials
			if kind == "short":
				rec["q"].append(["~" + sId, iTurn, iTurn + _scaled(D.SHORT, D.SHORT_MAX)])
		if sId not in rec["seen"]:
			rec["seen"].append(sId)
		rec["hist"].append([iTurn, sId, 0])
	rec["curve"].append([iTurn] + list(rec["cur"]))
	try:
		_roadsAll(rec)					# decision 30: every city's land road, again at each state's begin (Act I)
	except:
		_log("land roads at a state's begin")
	n = 0
	old = rec.get("pulse")
	if old is not None and _mapAllowed(rec, sId):
		_overtake(rec, old)
	if _mapAllowed(rec, sId) and rec.get("pulse") is None and (old is not None or tuple(rec["map"]) != tuple(rec["cur"])):
		n = _startPulse(rec, sId, act, old)
	_store(rec)
	try:
		_markersAll(rec)
	except:
		_log("markers at a state change")
	if not quiet:
		name = _tx("TXT_KEY_HZ_DT_STATE_%s" % sId, (), D.NAME.get(sId, sId))
		x = -1
		y = -1
		p = rec.get("pulse")
		if p is not None and n > 0:
			w = _walkList(rec, p)
			if w:
				x, y = _xy(w[0][2])
		for iPlayer in _humans():
			if n > 0:
				t = _tx("TXT_KEY_HZ_DT_MSG_BEGIN", (name,), "%s has begun: the land will change in the turns ahead.")
			else:
				t = _tx("TXT_KEY_HZ_DT_MSG_BEGIN_QUIET", (name,), "%s has begun.")
			_message(iPlayer, t, x, y)
	_logAdd(beginLog, (iTurn, sId, tuple(rec["cur"]), n))
	_say("state %s begins at turn %d (dials %s, %d plot changes)" % (sId, iTurn, rec["cur"], n))


def _startPulse(rec, sId, act, old=None):
	A = tuple(rec["map"])
	B = tuple(rec["cur"])
	main, cut = _diff(rec, A, B)
	touched = []
	lost = {}
	if old is not None:
		touched = old.get("touched", [])
		lost = old.get("lost", {})
	if _rules() is False:
		rec["map"] = B
		return 0
	wet = []
	if old is not None:
		wet = list(old.get("wet", []))
	extra = _rejoin(rec, main + cut, B, touched)
	if not main and not cut and not extra:
		rec["map"] = B
		if wet:
			try:
				_fixWaters(rec, {"wet": wet}, _world(rec, B))
			except:
				_log("water terrain after an overtaken state")
		_maybeKeepShelf(rec)
		return 0
	span = _scaled(D.SPAN, D.SPAN_MAX)
	if _state(sId.lstrip("~"))["kind"] == "winter":
		span = max(1, _scaled(D.WINTER, D.WINTER_MAX) // 2)		# a winter comes and goes inside its WINTER turns
	SA = _world(rec, A)
	total = 0
	walk = []
	for it in main + extra:
		f = _expect(rec, it[2], SA)
		total += _costOf(f, it)
		walk.append(tuple(it[:7]) + (f[0], f[1], f[2]))
	cutW = []
	for it in cut:
		f = _expect(rec, it[2], SA)
		cutW.append(tuple(it[:7]) + (f[0], f[1], f[2]))
	credit = (total + span - 1) // span
	if credit > D.TURN_BUDGET:
		credit = D.TURN_BUDGET
	if credit < 1:
		credit = 1
	rec["pulse"] = {"id": sId, "act": act, "A": A, "B": B, "t0": GC.getGame().getGameTurn(), "span": span,
		"credit": credit, "bank": 0, "cost": total, "pos": 0, "n": len(main), "defer": [], "lost": lost,
		"walk": walk, "cut": cutW, "wet": wet, "touched": []}
	return len(main) + len(cut) + len(extra)


def _costOf(fromV, it):
	"""decision 23: the redraw cost of one change in hundredths of a unit (a plot already at its target costs the
	check only)."""
	if fromV[0] != it[3]:
		return D.COST_DROWN
	if fromV[1] != it[4]:
		return D.COST_TERRAIN
	return D.COST_FEATURE


def _overtake(rec, P):
	"""decision 23: a state still playing out when the next one begins. The plots the old pulse already walked keep
	their live value as what DT expects of them; its rejoining plots not yet walked go back to the hold set; the
	new pulse starts from the same map dials (rec map) and carries the walked plots and the lost counts."""
	M = GC.getMap()
	walk = _walkList(rec, P)
	touched = list(P.get("touched", []))
	featOf = {}
	for k in range(P["pos"]):
		touched.append(walk[k][2])
		featOf[walk[k][2]] = walk[k][5]
	seen = {}
	keep = []
	for i in touched:
		if i in seen:
			continue
		seen[i] = 1
		keep.append(i)
		if i not in rec["fx"]:
			p = M.plotByIndex(i)
			f = p.getFeatureType()
			k = rec["known"].get(i)
			if k is not None:
				f = k[2]				# review S3: a feature someone else placed stays theirs across the overtake
			elif i in featOf:
				f = featOf[i]
			rec["known"][i] = (int(p.getPlotType()), p.getTerrainType(), f)
	hold = rec.setdefault("hold", {})
	n = len(walk)
	for k in range(max(P["pos"], P["n"]), n):
		hold[walk[k][2]] = 1
	P["touched"] = keep
	rec["pulse"] = None
	_logAdd(beginLog, (GC.getGame().getGameTurn(), "^" + P["id"], tuple(P["B"]), P["pos"]))
	_say("state %s overtaken after %d of %d items" % (P["id"], P["pos"], n))


def _walkList(rec, P):
	"""The pulse's walk as stored when it began (review S2: the same list in every session); a pulse from an older
	record is rebuilt from the diff."""
	if "walk" in P:
		return P["walk"]
	main, cut = _diff(rec, tuple(P["A"]), tuple(P["B"]))
	out = list(main)
	for it in P.get("extra", []):
		out.append(tuple(it))
	return out


def _cutList(rec, P):
	if "cut" in P:
		return P["cut"]
	return _diff(rec, tuple(P["A"]), tuple(P["B"]))[1]


def _kindOf(livePt, liveTer, t):
	if livePt != WATER and t[0] == WATER:
		if _names("terrain")[t[1]] in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE"):
			return (3, "lakefill")
		return (4, "drown")
	if livePt == WATER and t[0] != WATER:
		return (2, "emerge")
	if livePt == WATER:
		return (5, "coast")
	return (1, "veg")


def _rejoin(rec, items, B, touched=()):
	"""The held plots (city, doorstep, worked) that this pulse looks at again: those not in its own list whose live
	value is not the target of B. Played on the pulse's last turn; a plot that matches B or is in the list leaves the
	hold set (the list's own item holds it again if it must)."""
	hold = rec.setdefault("hold", {})
	for i in touched:
		hold[i] = 1
	if not hold:
		return []
	SB = _world(rec, B)
	if SB is None:
		return []
	inList = {}
	for it in items:
		inList[it[2]] = 1
	M = GC.getMap()
	out = []
	keys = list(hold.keys())
	keys.sort()
	for i in keys:
		del hold[i]
		if i in inList:
			continue
		p = M.plotByIndex(i)
		t = _rules().target(_ctx, SB, i)
		lp = int(p.getPlotType())
		if (lp, p.getTerrainType()) == (t[0], t[1]):
			continue
		ph, kind = _kindOf(lp, p.getTerrainType(), t)
		out.append((ph, 0, i, t[0], t[1], t[2], kind))
	return out

# ---------------------------------------------------------------------------------------------------------- pulse


def _pulseStep(rec):
	"""One turn of the running pulse: `budget` items of the main list; the held items on the last turn."""
	P = rec["pulse"]
	A = tuple(P["A"])
	B = tuple(P["B"])
	SA = _world(rec, A)
	SB = _world(rec, B)
	if SA is None or SB is None:
		rec["pulse"] = None
		return
	walk = _walkList(rec, P)
	cut = _cutList(rec, P)
	iShelf = _index("terrain").get(D.SHELF_TERRAIN, -2)
	pos = P["pos"]
	_doomFrom(walk, pos, cut, P.setdefault("defer", []))
	bank = P.get("bank", 0) + P["credit"]
	if bank > D.TURN_BUDGET:
		bank = D.TURN_BUDGET
	M = GC.getMap()
	spent = 0
	applied = 0
	skipped = 0
	k = pos
	while k < len(walk):
		it = walk[k]
		p = M.plotByIndex(it[2])
		live = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
		c = _costOf(live, it)
		if live[1] == iShelf and c < D.COST_TERRAIN:
			c = D.COST_TERRAIN				# note 10: a worked Shelf Plain may be redrawn as Plains
		if spent + c > bank:
			break
		k += 1
		P["pos"] = k						# review S4: written before the item - a failure never rewinds the walk
		try:
			r = _apply(rec, P, it, SA, False)
		except:
			_log("pulse item")				# review S4: skipped, logged once, the state goes on
			_skip("error")
			r = 0
		if r == 1:
			applied += 1
			spent += c
		elif r == 2:
			P["defer"].append(it)
			spent += D.COST_FEATURE
		else:
			skipped += 1
			spent += D.COST_FEATURE
	P["pos"] = k
	P["bank"] = bank - spent
	nCut = 0
	last = 0
	iTurn = GC.getGame().getGameTurn()
	if k >= len(walk) and iTurn - P["t0"] >= P["span"]:
		last = 1
		held = []
		for it in cut:
			held.append(it)
		for it in P["defer"]:
			held.append(tuple(it))
		nCut = _applyHeld(rec, P, held, SA, SB)
		try:
			_fixWaters(rec, P, SB)
		except:
			_log("water terrain at a pulse end")
		_finishPulse(rec, P)
	_doomFrom(None)
	_logAdd(pulseLog, (iTurn, P["id"], k - pos, applied, skipped, nCut, spent, last, P["credit"]))


_doomSrc = None				# patch 13.1 follow-up: (walk, pos, cut, defer) of the pulse turn being played
_doomSets = None			# ... and, built at the first unit move of that turn, ({plot: 1} for land, {plot: 1} for sea)


def _doomFrom(walk, pos=0, cut=(), defer=()):
	"""patch 13.1 follow-up: name the running pulse's remaining items for this turn (None: no pulse turn running)."""
	global _doomSrc, _doomSets
	_doomSets = None
	if walk is None:
		_doomSrc = None
	else:
		_doomSrc = (walk, pos, cut, defer)


def _doomSet(dom):
	"""patch 13.1 follow-up: the plots the RUNNING pulse will still change into something a unit of this domain cannot
	stand on - a land unit: plots that will become water; a ship: plots that will become land or get impassable sea
	ice. Built once per pulse turn from the stored walk (its items from the turn's start position on, the cut list,
	the deferred items), only when a unit has to move. None outside a pulse turn and for other domains."""
	global _doomSets
	if _doomSrc is None or dom not in (DOMAIN_LAND, DOMAIN_SEA):
		return None
	if _doomSets is None:
		walk, pos, cut, defer = _doomSrc
		land = {}
		sea = {}
		for seq, a in ((walk, pos), (cut, 0), (defer, 0)):
			for k in range(a, len(seq)):
				it = seq[k]
				if it[3] == WATER:
					land[it[2]] = 1
					if it[5] >= 0 and _impassable(it[5]):
						sea[it[2]] = 1
				else:
					sea[it[2]] = 1
		_doomSets = (land, sea)
	if dom == DOMAIN_LAND:
		return _doomSets[0]
	return _doomSets[1]


def _expect(rec, i, SA):
	k = rec["known"].get(i)
	if k is not None:
		return k
	return _rules().target(_ctx, SA, i)


def _snapshot(rec, p, i):
	if i in rec["base"]:
		return
	var = 0
	try:
		var = p.getFeatureVariety()
	except:
		pass
	rec["base"][i] = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType(), var, p.getBonusType(-1),
		p.getImprovementType(), -1)


def _check(rec, P, it, SA, p):
	"""0 = go on; else the skip reason."""
	i = it[2]
	if i in rec["fx"]:
		return "foreign"
	if p.isCity():
		return "city"
	if not _sameAs(p, _fromOf(rec, it, SA)):
		rec["fx"][i] = 1
		return "foreign"
	why = _heldDry(rec, it, p)
	if why:
		return why
	if P["act"] >= 2 and p.getImprovementType() >= 0 and i not in rec.get("actI", {}):
		return "worked"					# decision 8 - not for Act I's leftover shelf (review N-B: it drowns)
	return 0


def _besideCity(i):
	"""decision 21: one of the eight plots around i is a city (any owner)."""
	M = GC.getMap()
	for j in _neighbours(i):
		if M.plotByIndex(j).isCity():
			return True
	return False


def _hold(rec, p, i):
	rec["known"][i] = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())


def _variety(rec, i, feat):
	b = rec["base"].get(i)
	if b is not None and b[2] == feat and len(b) > 3:
		return b[3]
	return i % 3


def _setFeature(rec, p, i, feat):
	if feat >= 0 and p.getFeatureType() < 0 and p.canHaveFeature(feat):
		p.setFeatureType(feat, _variety(rec, i, feat))


def _keepValidFeature(p):
	f = p.getFeatureType()
	if f < 0:
		return
	v = 0
	try:
		v = p.getFeatureVariety()
	except:
		pass
	p.setFeatureType(-1, 0)
	if p.canHaveFeature(f):
		p.setFeatureType(f, v)


def _dropInvalidImprovement(p):
	imp = p.getImprovementType()
	if imp < 0:
		return
	iTeam = -1
	try:
		if p.getOwner() >= 0:
			iTeam = GC.getPlayer(p.getOwner()).getTeam()
	except:
		pass
	if not p.canHaveImprovement(imp, iTeam, True):
		p.setImprovementType(-1)


def _impassable(feat):
	try:
		return feat >= 0 and GC.getFeatureInfo(feat).isImpassable()
	except:
		return False


def _apply(rec, P, it, SA, bHeld):
	"""Play one change. 1 = applied, 2 = held for the pulse end (area rebuild), 0 = skipped."""
	phase, key, i, pt, ter, feat, kind = it[:7]
	M = GC.getMap()
	p = M.plotByIndex(i)
	why = _check(rec, P, it, SA, p)
	if why:
		_skip(why)
		r = 0
		iShelf = _index("terrain").get(D.SHELF_TERRAIN, -2)
		if why == "worked" and rec.get("kept") is not None and not p.isWater() and p.getTerrainType() == iShelf:
			# decision 21 over decision 8: a worked Shelf Plain still takes its new Plains baseline, nothing more
			p.setTerrainType(_index("terrain")["TERRAIN_PLAINS"], True, True)
			_keepValidFeature(p)
			_dropInvalidImprovement(p)
			r = 1
		if why in ("city", "worked", "doorstep", "road"):
			_hold(rec, p, i)
			rec.setdefault("hold", {})[i] = 1
		return r
	fromV = _fromOf(rec, it, SA)
	livePt = int(p.getPlotType())
	if pt != livePt and not bHeld:
		if p.wouldRecalculateAreas(pt):
			return 2
	cur = p.getFeatureType()
	# review S3: the live feature is DT's to change only when it is the one DT expects (a planted forest, an
	# Earthworks feature or a chopped plot is someone else's: left as it is, kept if still valid on the new terrain)
	mine = cur == fromV[2] or (i in rec["fp"] and cur >= 0)
	changesFeat = mine and (feat != fromV[2] or (i in rec["fp"] and cur >= 0))
	evac = False
	if pt != livePt and (bHeld or p.getNumUnits() > 0):
		# held path: setPlotType(.., False, ..) erases every unit still on the plot; main path (decision 34 a): the
		# engine's reshape would jump a unit next to its owner's city (bench r13_M2d: 33 and 44 plots) and tell no one -
		# DT's own ladder moves it first, so reshape never has a unit to move (no cost on a plot without units)
		evac = True
	if pt == livePt and changesFeat and feat >= 0 and _impassable(feat) and p.getNumUnits() > 0:
		evac = True					# sea ice
	if evac and not _evacuate(rec, p, i, pt == WATER):
		_skip("error")				# only a failure (logged once) - decision 31: a unit never holds a plot
		return 0
	_snapshot(rec, p, i)
	if pt != livePt:
		if not _reshapePlot(rec, P, p, i, pt, ter, feat, kind, bHeld):
			return 0
		P.setdefault("wet", []).append(i)		# review S1: the waters around it are put right at the pulse end
	else:
		if changesFeat and cur >= 0 and cur != feat:
			p.setFeatureType(-1, 0)
			if i in rec["fp"]:
				del rec["fp"][i]
		if p.getTerrainType() != ter:
			p.setTerrainType(ter, True, True)
			_keepValidFeature(p)
		if changesFeat:
			_setFeature(rec, p, i, feat)
		if kind == "dry":
			_floodPlains(rec, p, i, feat)
		_dropInvalidImprovement(p)
	if pt == livePt and not mine:
		_done(rec, p, i, kind, feat)		# S3: the feature stays someone else's at the next state too
	else:
		_done(rec, p, i, kind)
	return 1


def _done(rec, p, i, kind, feat=None):
	now = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
	if feat is not None:
		now = (now[0], now[1], feat)
	b = rec["base"].get(i)
	if b is not None and (b[0], b[1]) == (now[0], now[1]) and i not in rec["fp"]:
		if i in rec["known"]:
			del rec["known"][i]		# back at its baseline: the rules' own value from now on
	else:
		rec["known"][i] = now
	c = rec["cnt"]
	c[kind] = c.get(kind, 0) + 1


def _floodPlains(rec, p, i, feat):
	fp = _index("feature").get(D.FEATURE_FLOOD_PLAINS, -1)
	if fp < 0 or feat >= 0 or p.getFeatureType() >= 0:
		return
	if p.isRiverSide() and p.canHaveFeature(fp):
		p.setFeatureType(fp, 0)
		rec["fp"][i] = 1


def _reshapePlot(rec, P, p, i, pt, ter, feat, kind, bHeld):
	owner = p.getOwner()
	b = rec["base"].get(i)
	wasShelf = b is not None and b[0] == WATER and kind == "drown"
	if bHeld:
		p.setPlotType(_plotType(pt), False, True)		# the units were moved by the caller (_evacuate)
		if pt == WATER:
			_clearRiverEdges(p, i)
		p.setTerrainType(ter, False, True)
	else:
		if not p.reshape(pt, ter):
			_skip("reshape refused")				# note 10: not counted as applied
			return False
	if feat >= 0:
		_setFeature(rec, p, i, feat)
	# back at the baseline: its stored bonus, feature, improvement
	if b is not None and b[0] == pt and b[1] == ter:
		if len(b) > 4 and b[4] >= 0 and p.getBonusType(-1) < 0:
			p.setBonusType(b[4])
		if b[2] >= 0 and p.getFeatureType() < 0:
			_setFeature(rec, p, i, b[2])
		if len(b) > 5 and b[5] >= 0 and p.getImprovementType() < 0:
			try:
				if p.canHaveImprovement(b[5], -1, True):
					p.setImprovementType(b[5])
			except:
				pass
	if kind == "drown" and p.getBonusType(-1) < 0 and (b is None or len(b) < 5 or b[4] < 0):
		if _hash(_noise(rec, i)) % 1000 < D.FISH_PERMILLE:
			fish = []
			idx = _index("bonus")
			for sType in D.FISH_BONUSES:
				if sType in idx:
					fish.append(idx[sType])
			if fish:
				bf = fish[(_hash(_noise(rec, i)) // 1000) % len(fish)]
				if p.canHaveBonus(bf, True):
					p.setBonusType(bf)
	if wasShelf and owner >= 0:
		dr = rec["dr"]
		dr[owner] = dr.get(owner, 0) + 1
		P["lost"][owner] = P["lost"].get(owner, 0) + 1
	return True


def _clearRiverEdges(p, i):
	"""A plot that became water keeps no river edge (setPlotType with bRecalculate False leaves them)."""
	try:
		if p.isNOfRiver():
			p.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
		if p.isWOfRiver():
			p.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	except:
		_log("river edges of a drowned plot")
	w, h, bx, by = _geometry()
	x, y = i % w, i // w
	M = GC.getMap()
	try:
		ny = y + 1
		if by:
			ny = ny % h
		if 0 <= ny < h and ny != y:
			q = M.plotByIndex(ny * w + x)		# the plot north of it: its south edge (isNOfRiver)
			if q.isNOfRiver():
				q.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
		wx = x - 1
		if bx:
			wx = wx % w						# review note 8: the X wrap, as the engine's own path
		if 0 <= wx < w and wx != x:
			q = M.plotByIndex(y * w + wx)		# the plot west of it: its east edge (isWOfRiver)
			if q.isWOfRiver():
				q.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	except:
		_log("river edges beside a drowned plot")


DOMAIN_SEA = 0
DOMAIN_AIR = 1
DOMAIN_LAND = 2


def _evacuate(rec, p, i, toWater):
	"""Move every unit off a plot that changes domain (held path and, decision 34 a, main path before reshape), or gets
	impassable sea ice (decision 31: units never hold land, only cities do). Every unit's place is found first (review M2 / S5), by this ladder:
	(1) the nearest plot over the WHOLE map, ring by ring (deterministic order), that the core's own
	CvUnit::canEnterPlot allows (domain, enemy units, borders, map category, impassable), with no unit at war with it
	on it (never a capture, never two hostile stacks on one plot) and no city of another owner - an air unit only its
	owner's city; (2) its owner's nearest city (for a ship a city beside water); (3) a unit of an NPC seat with neither
	is removed (decision 10: NPC animals are always removed). A unit of a player that has neither (no plot it may
	enter anywhere and no city) goes to the nearest plot of its domain without an enemy (an air unit: land), the
	borders not asked - never deleted, never a reason to keep the plot. A stack goes to one plot and stays one group.
	The owner (a human seat) is told when a unit went further than 6 plots. False only on a failure (logged once)."""
	units = []
	for k in range(p.getNumUnits()):
		units.append(p.getUnit(k))
	if not units:
		return True
	plan = []
	dests = {}
	for u in units:
		try:
			if u.isCargo():
				continue							# moves with its transport (bench A2 Q3)
			if u.isAnimal():						# decision 10: NPC animals may die
				plan.append((u, None))
				continue
			dom = int(u.getDomainType())
			key = (u.getGroupID(), dom, u.getOwner())
			d = dests.get(key)
			if d is None:
				d = _placeFor(u, i, dom, True, _doomSet(dom))
				if d is None:
					d = _ownCityFor(u, i, dom)
				if d is None:
					if _unitNPC(u):
						d = ()						# decision 31 (3): removed
					else:
						d = _placeFor(u, i, dom, False)
						_say("a unit of a player with no plot it may enter and no city was put on the nearest plot of its domain")
				if d is None:
					d = ()
					_note("a unit with no plot of its domain on the whole map was removed")
				dests[key] = d
			if d == ():
				plan.append((u, None))
				_skip("unit removed")
			else:
				plan.append((u, d))
		except:
			_log("find a place for a unit")
			return False
	w = _geometry()[0]
	for u, d in plan:
		try:
			if d is None:
				u.kill(False, -1)
			else:
				# review S-D34-1: the far-move message counts from where the unit stood when this turn's pulse began
				# (two moves of 4 plots = 8 plots, told once); it is sent by _tellFar after the turn's walk
				k = (u.getOwner(), u.getID())
				if k not in _movedFrom:
					_movedFrom[k] = (i % w, i // w)
				# bench A2 Q3: setXY(bGroup True) moves only that unit - every member of a stack is moved itself, to
				# the same plot, and stays in its group
				u.setXY(d[0], d[1], True, True, False)
		except:
			_log("move a unit off a changing plot")
	return True


_movedFrom = {}				# (owner, unit id) -> (x, y) where it stood before DT first moved it this turn


def _tellFar():
	"""review S-D34-1 / decision 31: after a pulse turn, every unit DT moved that now stands further than
	UNIT_TELL_DISTANCE plots from where it stood when the turn began is told once per group. The units are looked up
	by owner and id (never a kept CyUnit: it may have died)."""
	global _movedFrom
	moved = _movedFrom
	_movedFrom = {}
	if not moved:
		return 0
	w, h, bx, by = _geometry()
	told = {}
	keys = list(moved.keys())
	keys.sort()
	n = 0
	for k in keys:
		try:
			u = GC.getPlayer(k[0]).getUnit(k[1])
			if u is None:
				continue					# CyPlayer::getUnit gives None for a unit that died (CyPlayer.cpp 1493)
			x0, y0 = moved[k]
			dx = abs(u.getX() - x0)
			dy = abs(u.getY() - y0)
			if bx:
				dx = min(dx, w - dx)
			if by:
				dy = min(dy, h - dy)
			if max(dx, dy) <= D.UNIT_TELL_DISTANCE:
				continue
			g = (k[0], u.getGroupID())
			if g in told:
				continue
			told[g] = 1
			_skip("unit sent far")
			_tellMoved(u, (u.getX(), u.getY()))
			n += 1
		except:
			_log("far-move message")
	return n


def _unitNPC(u):
	try:
		return bool(u.isNPC())
	except:
		return False


def _tellMoved(u, d):
	"""decision 31: the owner is told where a unit went when it went further than 6 plots"""
	try:
		iOwner = u.getOwner()
		if not _isHumanSeat(GC.getPlayer(iOwner)):
			return
		name = u.getName()
		_message(iOwner, _tx("TXT_KEY_HZ_DT_MSG_UNIT_MOVED", (name,),
			"The land under your %s changed: it was moved to the nearest place it may go."), d[0], d[1])
	except:
		_log("unit moved message")


def _ring(i, r):
	"""the plots at ring r around plot i (deterministic order, wrap respected) as (index, x, y)"""
	w, h, bx, by = _geometry()
	x0, y0 = i % w, i // w
	out = []
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			if max(abs(dx), abs(dy)) != r:
				continue
			nx = x0 + dx
			ny = y0 + dy
			if bx:
				nx = nx % w
			if by:
				ny = ny % h
			if nx < 0 or ny < 0 or nx >= w or ny >= h:
				continue
			out.append((ny * w + nx, nx, ny))
	return out


def _placeFor(u, i, dom, bLegal, avoid=None):
	"""decision 31 (1): the nearest plot of the whole map the unit may enter (bLegal: CvUnit::canEnterPlot asked; else
	only the domain, as the last place of a player's unit) -> (x, y, ring) or None. Patch 13.1 follow-up: avoid = the
	plots the running pulse will still change under such a unit (_doomSet) - the nearest legal plot NOT in it is
	taken, searched up to EVAC_SAFE_RINGS rings beyond the first legal plot; if there is none, that first legal plot
	(the behaviour before the patch: the unit may have to move again later in the pulse)."""
	if dom not in (DOMAIN_SEA, DOMAIN_AIR, DOMAIN_LAND):
		return None							# an immobile unit has no place of its own
	M = GC.getMap()
	w, h, bx, by = _geometry()
	iOwner = u.getOwner()
	rMax = max(w, h)
	first = None
	rStop = rMax
	for r in range(1, rMax + 1):
		if r > rStop:
			break
		for j, nx, ny in _ring(i, r):
			q = M.plotByIndex(j)
			if q.isCity():
				if q.getOwner() != iOwner:
					continue
			elif dom == DOMAIN_AIR:
				if bLegal or q.isWater():
					continue				# an air unit is based in its owner's city (last place: land)
			elif q.isWater() != (dom == DOMAIN_SEA):
				continue
			if bLegal and not u.canEnterPlot(q, False, False, True):
				continue
			if not bLegal and dom != DOMAIN_AIR and q.isImpassable():
				continue
			if _hostileOn(q, u):
				continue
			if avoid and j in avoid:
				if first is None:
					first = (nx, ny, r)
					rStop = min(rMax, r + D.EVAC_SAFE_RINGS)
				continue
			return (nx, ny, r)
	if first is not None:
		_skip("refuge changes again")
	return first


def _ownCityFor(u, i, dom):
	"""decision 31 (2): the owner's nearest city (a ship: a city beside water) -> (x, y, distance) or None"""
	w, h, bx, by = _geometry()
	x0, y0 = i % w, i // w
	best = None
	try:
		pl = GC.getPlayer(u.getOwner())
		cs = _cities(pl)
	except:
		return None
	for c in cs:
		x, y = c.getX(), c.getY()
		j = y * w + x
		if dom == DOMAIN_SEA:
			M = GC.getMap()
			if not [q for q in _neighbours(j) if M.plotByIndex(q).isWater()]:
				continue
		dx = abs(x - x0)
		dy = abs(y - y0)
		if bx:
			dx = min(dx, w - dx)
		if by:
			dy = min(dy, h - dy)
		d = max(dx, dy)
		if _hostileOn(GC.getMap().plotByIndex(j), u):
			continue
		if best is None or (d, j) < (best[2], best[1] * w + best[0]):
			best = (x, y, d)
	return best


def _hostileOn(q, u):
	"""A unit on q whose team is at war with u's (visible or not: setXY would capture or stack with it)."""
	n = q.getNumUnits()
	if n == 0:
		return False
	try:
		iTeam = u.getTeam()
		T = GC.getTeam(iTeam)
		for k in range(n):
			t = q.getUnit(k).getTeam()
			if t != iTeam and T.isAtWar(t):
				return True
	except:
		_log("units at war on a plot")
		return True
	return False


def _applyHeld(rec, P, held, SA, SB):
	"""The held plot-type changes: all at once, ONE area rebuild, then a refresh (the waters around them follow in
	_fixWaters)."""
	if not held:
		return 0
	held.sort()
	done = []
	for it in held:
		try:
			r = _apply(rec, P, it, SA, True)
		except:
			_log("held pulse item")			# review S4
			_skip("error")
			r = 0
		if r == 1:
			done.append(it[2])
	if not done:
		return 0
	t0 = _clock()
	M = GC.getMap()
	M.recalculateAreas()
	for i in done:
		try:
			M.plotByIndex(i).reshape(-1, -1)		# the r15 refresh of the plot's caches (paper H; probe Q2)
		except:
			_log("refresh after the area rebuild")
	_say("pulse %s: %d held plots, areas rebuilt in %.2f s" % (P["id"], len(done), _clock() - t0))
	return len(done)


def _fixWaters(rec, P, SB):
	"""review S1: the salt water two rings around every plot-type change of the pulse gets the rules' terrain of B -
	the engine's own re-terrain (CvPlot::setPlotType -> correctWaterTerrains, two rings, its distance rule) is put
	right, and the held changes (no engine re-terrain) get their coast. Not in the budget, like the held plots."""
	wet = P.get("wet", [])
	if not wet or SB is None:
		return 0
	R = _rules()
	M = GC.getMap()
	salt = _saltSet()
	seen = {}
	n = 0
	for c in wet:
		ring = [c] + _neighbours(c)
		for j in ring[1:]:
			ring = ring + _neighbours(j)
		for j in ring:
			if j in seen:
				continue
			seen[j] = 1
			q = M.plotByIndex(j)
			if not q.isWater() or q.isCity() or j in rec["fx"]:
				continue
			lt = q.getTerrainType()
			if lt not in salt:
				continue
			t = R.target(_ctx, SB, j)
			if t[0] != WATER or t[1] == lt:
				continue
			q.setTerrainType(t[1], True, True)
			if j in rec["known"]:
				k = rec["known"][j]
				rec["known"][j] = (k[0], t[1], q.getFeatureType())
			n += 1
	if n:
		_say("pulse %s: %d water plots put back to the rules' terrain" % (P.get("id", "?"), n))
	return n


def _finishPulse(rec, P):
	global _states, _diffs
	rec["map"] = tuple(P["B"])
	rec["pulse"] = None
	try:
		_polarRows(rec, P["B"][0])
	except:
		_log("polar rows at a pulse end")
	if len(_states) > 6:
		keep = {}
		ks = [tuple(rec["map"]), tuple(rec.get("cur", ()))]
		if _roadTime(rec):
			ks.append(tuple(_dialsOf(rec, "T5")))		# review N-D: a founding turn's road search needs them
		for k in ks:
			if k in _states:
				keep[k] = _states[k]
		_states = keep				# note 10: the session caches stay small over a long Act II
		_diffs = {}
	if rec.get("keptPulse") == 1:
		rec["keptPulse"] = 2
		_keptCount(rec)
	_maybeKeepShelf(rec, P)
	for iPlayer, n in P["lost"].items():
		try:
			if _isHumanSeat(GC.getPlayer(iPlayer)):
				_message(iPlayer, _tx("TXT_KEY_HZ_DT_MSG_DROWNED", (n,), lambda a: "The sea has taken %s of your land." % _n(a[0], "plot", "plots")))
		except:
			pass
	try:
		_markersAll(rec)
	except:
		_log("markers at a pulse end")


def _polarRows(rec, cold):
	"""review note 3: the climate zone of the rows the map script made polar for the glacial sea (polarRows at cold
	1000) follows the cold dial: rows the state at this cold turns polar stay polar, the others are temperate again.
	Rows at or beyond 66.5 degrees (the Holocene polar rows of the map script) are never touched. Only the engine's
	choice of terrain for NEW water reads the zone (CvPlot.cpp:7526)."""
	if not rec.get("ice"):
		return 0
	R = _rules()
	ctx = _context(rec)
	if not R or ctx is None or not hasattr(R, "polarRows"):
		return 0
	want = {}
	for y in R.polarRows(ctx, cold):
		want[y] = 1
	M = GC.getMap()
	n = 0
	for y in R.polarRows(ctx, 1000):
		if abs(2 * y - ctx["cy2"]) * 900 >= 665 * ctx["R2"]:
			continue
		if y in want:
			M.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_POLAR)
		else:
			M.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_TEMPERATE)
		n += 1
	return n


def _maybeKeepShelf(rec, P=None):
	"""decision 21: at the end of the pulse that completes Act I (T5's own, or the one that overtook it)."""
	if rec.get("ice") and "T5" in rec.get("seen", []) and rec.get("kept") is None:
		try:
			_keepShelf(rec)
		except:
			_log("keep the dry shelf at the end of Act I")
			return
		if rec.get("pulse") is None and rec.get("hold"):
			sId = "T5"
			act = 1
			if P is not None:
				sId = P["id"]
				act = P["act"]
			_startPulse(rec, sId, act)		# the kept plots walk in the cost budget (decision 23)
		if rec.get("pulse") is not None:
			rec["keptPulse"] = 1				# its end counts the plots still dry without a reason
		else:
			rec["keptPulse"] = 2
			_keptCount(rec)


def _keepShelf(rec):
	"""decision 21 / 30 / 31: when Act I ends, a dry stored shelf plot held for a reason (a city, a doorstep, a land road
	of a living city after a last _roadsAll) and a Shelf Plain DT did not make get TERRAIN_PLAINS as their new baseline,
	and ocean / sea beside them the coast of the same family; every other dry stored shelf plot keeps its water
	baseline and is drowned by the kept pulse (review N-B). Only the baseline changes here: the plots go to the hold set with
	their live value as DT's expectation, and the next pulse (started at once by the caller) plays them to the
	rules' target under the new baseline inside the cost budget (decision 23)."""
	global _ctx, _states, _diffs
	idx = _index("terrain")
	iS = idx.get(D.SHELF_TERRAIN, -1)
	iP = idx.get("TERRAIN_PLAINS", -1)
	if iS < 0 or iP < 0:
		return
	tn = _names("terrain")
	M = GC.getMap()
	w, h, bx, by = _geometry()
	try:
		_roadsAll(rec)					# review N-B: a city razed during T5 releases its road now
	except:
		_log("land roads at the end of Act I")
	road = rec.get("road", {})
	kept = []
	drown = []
	why = {}
	base = rec["base"]
	for i in range(w * h):
		p = M.plotByIndex(i)
		if p.isWater():
			continue
		b = base.get(i)
		stored = b is not None and len(b) > 6 and b[6] > 0 and b[0] == WATER
		if not stored or i in rec["fx"]:
			if p.getTerrainType() == iS:
				kept.append(i)				# decision 27: a Shelf Plain DT did not make (someone else's) is Plains
				why["plain"] = why.get("plain", 0) + 1
			continue
		# review N-B / decision 31: a dry shelf plot DT drowns is kept ONLY when it is held now for a decision 21 / 30
		# reason - not because a unit stood on it, a fault skipped it or a city razed in T5 once held it
		r = ""
		if p.isCity():
			r = "city"
		elif _besideCity(i):
			r = "doorstep"
		elif i in road:
			r = "road"
		if r:
			kept.append(i)
			why[r] = why.get(r, 0) + 1
		else:
			drown.append(i)
	hold = rec.setdefault("hold", {})
	rec["actI"] = {}
	for i in drown:
		rec["actI"][i] = 1				# Act I's: an improvement does not hold it when the kept pulse is an Act II one
		p = M.plotByIndex(i)
		rec["known"][i] = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
		hold[i] = 1					# its baseline stays water: the kept pulse drowns it
	for i in kept:
		p = M.plotByIndex(i)
		var = 0
		try:
			var = p.getFeatureVariety()
		except:
			pass
		base[i] = (int(p.getPlotType()), iP, p.getFeatureType(), var, p.getBonusType(-1), p.getImprovementType(), -1)
		if i in rec["fx"]:
			del rec["fx"][i]
		rec["known"][i] = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
		hold[i] = 1
	shore = 0
	seen = {}
	for i in kept:
		for j in _neighbours(i):
			if j in seen:
				continue
			seen[j] = 1
			q = M.plotByIndex(j)
			if not q.isWater() or q.isLake() or q.isCity() or j in rec["fx"]:
				continue
			nm = tn[q.getTerrainType()]
			new = -1
			for fam in ("TERRAIN_OCEAN", "TERRAIN_SEA"):
				if nm == fam or nm.startswith(fam + "_"):
					new = idx.get("TERRAIN_COAST" + nm[len(fam):], -1)
			if new < 0:
				continue
			_snapshot(rec, q, j)
			b = base[j]
			base[j] = (b[0], new) + tuple(b[2:])
			rec["known"][j] = (int(q.getPlotType()), q.getTerrainType(), q.getFeatureType())
			hold[j] = 1
			shore += 1
	rec["kept"] = len(kept)
	rec["keptWhy"] = why
	rec["keptDrown"] = len(drown)
	rec["road"] = {}				# decision 30: every kept shelf plot is Plains for good now
	_ctx = None
	_states = {}
	_diffs = {}
	_context(rec)
	_store(rec)
	ws = ", ".join(["%s %d" % (k, why[k]) for k in sorted(why.keys())])
	_say("end of Act I: %d dry shelf plots get a Plains baseline (%s), %d sea plots beside them a coast baseline, %d dry "
		"shelf plots held for no reason go to the sea" % (len(kept), ws, shore, len(drown)))


def _keptCount(rec):
	"""review N-B: after the kept pulse, the shelf plots DT drowns that are still dry without a decision 21 / 30
	reason (a city, a doorstep) - it must be 0; a fault that skipped a whole class of plots shows here."""
	M = GC.getMap()
	w, h, bx, by = _geometry()
	R = _rules()
	ctx = _context(rec)
	S = _world(rec, tuple(rec["map"]))
	n = 0
	left = {}
	for i, b in rec["base"].items():
		if len(b) <= 6 or b[6] <= 0 or b[0] != WATER or i in rec["fx"] or i < 0 or i >= w * h:
			continue
		p = M.plotByIndex(i)
		if p.isWater() or p.isCity() or _besideCity(i):
			continue
		if R and ctx is not None and S is not None and R.target(ctx, S, i)[0] != WATER:
			continue					# dry in the state now on the map (an Act II state's dry dial)
		n += 1
		left[i] = 1
	rec["keptLeft"] = n
	rec["actI"] = left					# only these stay Act I's; every other plot is an Act II plot now
	if n:
		_note("end of Act I: %d shelf plots still dry without a reason (a fault skipped them; they drown at the next state)" % n)
	else:
		_say("end of Act I: 0 shelf plots kept without a reason")
	return n

# ---------------------------------------------------------------------------------------------------------- land roads


def _roadTime(rec):
	"""decision 30: land roads are worked out during Act I of an Ice Age game (until the dry shelf is kept)."""
	return rec.get("ice") and rec.get("kept") is None and _rules()


def _allCities():
	n = GC.getMAX_PC_PLAYERS()
	try:
		n = GC.getMAX_PLAYERS()			# barbarian cities too: any owner (decision 21)
	except:
		pass
	out = []
	for iPlayer in range(n):
		pl = GC.getPlayer(iPlayer)
		if pl is None or not pl.isAlive():
			continue
		out.extend(_cities(pl))
	return out


def _cityPlot(c):
	return GC.getMap().plotNum(c.getX(), c.getY())


def _finalLand(rec, SF, j, memo):
	"""decision 30: the plot is land at the end of the thaw - the rules' target in the final state of Act I is land, or
	the plot is live land DT will never drown (a city, a city's doorstep, a plot someone else changed)."""
	v = memo.get(j)
	if v is not None:
		return v
	roadVisits[0] += 1
	v = False
	if _ctx["zone"][j]:
		t = _rules().target(_ctx, SF, j)
		if t[0] != WATER:
			v = True
		else:
			p = GC.getMap().plotByIndex(j)
			if not p.isWater() and (p.isCity() or j in rec["fx"] or _besideCity(j)):
				v = True
	memo[j] = v
	return v


def _finalArea(rec, SF, start, memo, limit):
	"""the final land area of start, counted up to limit plots"""
	seen = {start: 1}
	out = [start]
	k = 0
	while k < len(out) and len(out) < limit:
		for q in _neighbours(out[k]):
			if q not in seen and _finalLand(rec, SF, q, memo):
				seen[q] = 1
				out.append(q)
		k += 1
	return out


def _roadFor(rec, ci, SF, old):
	"""decision 30: the land road of the city on plot ci - [] when its final land area reaches CITY_AREA_FLOOR or no
	road exists; else the shelf plots (live land, water at the end of the thaw) of the path with the fewest of them
	from the city's final land to the nearest final land area of at least the floor. The search grows by levels of
	shelf plots (a 0-1 search: final land costs nothing); plots of the road held before are tried first, so a road
	stays where it is while it is as short as any; it stops after ROAD_SEARCH_MAX plots."""
	M = GC.getMap()
	zone = _ctx["zone"]
	floor = D.CITY_AREA_FLOOR
	memo = {}
	if not zone[ci] or not _finalLand(rec, SF, ci, memo):
		return []
	comp = _finalArea(rec, SF, ci, memo, floor)
	if len(comp) >= floor:
		return []
	small = {}
	prev = {}
	for j in comp:
		small[j] = 1
		prev[j] = -1
	frontier = comp
	visits = 0
	while frontier and visits < D.ROAD_SEARCH_MAX:
		queue = list(frontier)
		nxt = []
		k = 0
		while k < len(queue):
			j = queue[k]
			k += 1
			visits += 1
			if j not in small and _finalLand(rec, SF, j, memo):
				other = _finalArea(rec, SF, j, memo, floor)
				if len(other) >= floor:
					path = []
					while j >= 0:
						if not memo.get(j):
							path.append(j)
						j = prev[j]
					path.reverse()
					return path
				for q in other:
					small[q] = 1
			for q in _neighbours(j):
				if q in prev:
					continue
				if _finalLand(rec, SF, q, memo):
					prev[q] = j
					queue.append(q)
					continue
				pq = M.plotByIndex(q)
				if zone[q] and not pq.isWater() and not pq.isCity():
					prev[q] = j
					nxt.append(q)
		first = []
		rest = []
		for q in nxt:
			if q in old:
				first.append(q)
			else:
				rest.append(q)
		frontier = first + rest
	if visits >= D.ROAD_SEARCH_MAX:
		_note("land road of the city on plot %d: not found within %d plots - nothing held" % (ci, D.ROAD_SEARCH_MAX))
	return []


def _roadsAll(rec):
	"""decision 30, at each state's begin in Act I: every city's land road again (a razed city's road is released
	unless another city needs it: released plots rejoin at the next pulse like a razed city's doorstep)."""
	if not _roadTime(rec):
		return 0
	SF = _world(rec, _dialsOf(rec, "T5"))
	if SF is None:
		return 0
	old = rec.get("road", {})
	new = {}
	for c in _allCities():
		ci = _cityPlot(c)
		path = _roadFor(rec, ci, SF, old)
		for j in path:
			lst = new.setdefault(j, [])
			if ci not in lst:
				lst.append(ci)
		if path:
			_roadMessage(rec, c, ci)
	released = 0
	for j in old.keys():
		if j not in new:
			released += 1
	rec["road"] = new
	if new or released:
		_say("land roads: %d plots held, %d released" % (len(new), released))
	return len(new)


def _roadCity(rec, c):
	"""decision 30, at a city's founding during Act I: its land road at once (its own search only)."""
	if not _roadTime(rec):
		return 0
	SF = _world(rec, _dialsOf(rec, "T5"))
	if SF is None:
		return 0
	road = rec.setdefault("road", {})
	ci = _cityPlot(c)
	path = _roadFor(rec, ci, SF, road)
	for j in path:
		lst = road.setdefault(j, [])
		if ci not in lst:
			lst.append(ci)
	if path:
		_roadMessage(rec, c, ci)
		_store(rec)
		_say("land road of the city on plot %d: %d shelf plots held" % (ci, len(path)))
	return len(path)


def _roadMessage(rec, c, ci):
	"""once per city and owner, to its owner if a human seat (review N-E: a captured city's new owner is told too).
	Patch 13.1 (decision 38 a): not sent at once - a founding runs this inside the engine's found (CvPlayer.cpp 6508,
	cityBuilt, before the naming popup), where the bench saw the line recorded but never on screen. roadMsg[plot] =
	-2 - owner marks it owed; _roadTell sends it at the next BeginGameTurn (the owner's next turn) and stores the owner."""
	sent = rec.setdefault("roadMsg", {})
	try:
		iOwner = c.getOwner()
		v = sent.get(ci)
		if v == iOwner or v == -2 - iOwner:
			return
		if _isHumanSeat(GC.getPlayer(iOwner)):
			sent[ci] = -2 - iOwner
		else:
			sent[ci] = iOwner
	except:
		_log("land road message")


def _roadTell(rec):
	"""Patch 13.1: the owed land-road messages (roadMsg values <= -2), each to its owner if the city on that plot is
	still theirs and a human seat; returns how many owed entries it closed (the caller stores the record)."""
	sent = rec.get("roadMsg") or {}
	owed = [i for i in sent.keys() if sent[i] <= -2]
	if not owed:
		return 0
	owed.sort()
	M = GC.getMap()
	n = 0
	for ci in owed:
		iOwner = -2 - sent[ci]
		sent[ci] = iOwner
		try:
			p = M.plotByIndex(ci)
			if not p.isCity():
				continue
			c = p.getPlotCity()
			if c is None or c.getOwner() != iOwner or not _isHumanSeat(GC.getPlayer(iOwner)):
				continue
			_message(iOwner, _tx("TXT_KEY_HZ_DT_MSG_ROAD", (c.getName(),),
				"A land road to %s is kept: the shelf plots that join it to the mainland will not drown."),
				c.getX(), c.getY())
			n += 1
		except:
			_log("land road message")
	return len(owed)

# ---------------------------------------------------------------------------------------------------------- markers


def _markerIds():
	idx = _index("building")
	out = {}
	for m in D.MARKERS:
		i = idx.get(m, -1)
		if i >= 0:
			out[m] = i
	return out


def _wanted(rec, iOwner):
	want = {}
	if rec.get("ice"):
		want["BUILDING_HZ_MARK_ICE_AGE"] = 1
	for s in (rec.get("ep"), rec.get("win")):
		if s:
			want["BUILDING_HZ_MARK_EPOCH_" + s] = 1
	for s in rec.get("seen", []):
		want["BUILDING_HZ_MARK_SEEN_" + s] = 1
	if rec.get("dr", {}).get(iOwner, 0) >= D.DROWNED_LAND_MIN:
		want["BUILDING_HZ_MARK_DROWNED_LAND"] = 1
	return want


def _markCity(rec, c, ids):
	iOwner = c.getOwner()
	want = _wanted(rec, iOwner)
	iTurn = GC.getGame().getGameTurn()
	for m, i in ids.items():
		b = m in want
		if bool(c.hasBuilding(i)) != b:
			c.changeHasBuilding(i, b)
			_logAdd(markerLog, (iTurn, iOwner, c.getID(), i, int(b)))


def _markersAll(rec):
	ids = _markerIds()
	if not ids:
		return
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iPlayer)
		if pl is None or not pl.isAlive():
			continue
		for c in _cities(pl):
			_markCity(rec, c, ids)

# ---------------------------------------------------------------------------------------------------------- overlay


def _overlayItems(rec):
	"""(changes, held): the changes of the running pulse (what is left) or else of the next queued state that changes
	the map; held = its drownings that do not happen (a city's doorstep or land road, decision 30)."""
	P = rec.get("pulse")
	if P is not None:
		walk = _walkList(rec, P)
		return _shown(rec, list(walk[P["pos"]:]) + list(_cutList(rec, P)), tuple(P["A"]))
	for e in rec.get("q", []):
		if _mapAllowed(rec, e[0]):
			sId = e[0]
			if sId.startswith("~"):
				B = tuple(rec["epd"])
			else:
				B = _plannedDials(rec, sId)
			main, cut = _diff(rec, tuple(rec["map"]), B)
			if main or cut:
				return _shown(rec, main + cut, tuple(rec["map"]))
	return ([], [])


def _shown(rec, items, A):
	SA = _world(rec, A)
	if SA is None:
		return (items, [])
	out = []
	held = []
	for it in items:
		why = _why(rec, it, SA)
		if not why:
			out.append(it)
		elif why in ("doorstep", "road"):
			held.append(it)
	return (out, held)


def overlay(bOn, bQuiet=False):
	"""Show / hide the forecast on the map (decision 9); bQuiet: the redraw at a turn's begin, no message (S6)."""
	global _overlayOn
	try:
		E = CyEngine()
		layer = PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_NUMPAD_HELP
		E.clearColoredPlots(layer)
		_overlayOn = bOn
		if not bOn:
			return 0
		rec = _ensure()
		if rec is None:
			return 0
		items, held = _overlayItems(rec)
		iActive = GC.getGame().getActivePlayer()
		iTeam = GC.getPlayer(iActive).getTeam()
		M = GC.getMap()
		n = 0
		for it in items:
			col = D.OVERLAY_COLORS.get(it[6], "")
			if not col:
				continue
			x, y = _xy(it[2])
			if not M.plotByIndex(it[2]).isRevealed(iTeam, False):
				continue
			E.addColoredPlotAlt(x, y, PlotStyles.PLOT_STYLE_BOX_FILL, layer, col, OVERLAY_ALPHA)
			n += 1
		col = D.OVERLAY_COLORS.get("held", "")
		if col:
			for it in held:
				x, y = _xy(it[2])
				if not M.plotByIndex(it[2]).isRevealed(iTeam, False):
					continue
				E.addColoredPlotAlt(x, y, PlotStyles.PLOT_STYLE_BOX_FILL, layer, col, OVERLAY_ALPHA)
				n += 1
		if bQuiet:
			return n
		if n:
			_message(iActive, _tx("TXT_KEY_HZ_DT_MSG_OVERLAY_ON", (), "Forecast overlay on."))
		else:
			_message(iActive, _tx("TXT_KEY_HZ_DT_MSG_OVERLAY_NONE", (), "No change of the land is forecast."))
		return n
	except:
		_log("overlay")
		return 0


def onOverlayKey(argsList=None):
	overlay(not _overlayOn)
	return 1

# ---------------------------------------------------------------------------------------------------------- the question


def canAsk(argsList):
	"""PythonCanDo of EVENTTRIGGER_HZ_DT_QUESTION: a human seat, outside WorldBuilder, not answered, ASK_AFTER turns
	after activation."""
	try:
		ePlayer = int(argsList[0].ePlayer)
		if not _isHumanSeat(GC.getPlayer(ePlayer)):
			return False
		if GC.getGame().GetWorldBuilderMode():
			return False
		rec = _records()
		if rec is None or not rec.get("v") or rec.get("ans", -1) >= 0:
			return False
		return GC.getGame().getGameTurn() >= rec.get("t0", 0) + D.ASK_AFTER
	except:
		_log("canAsk")
		return False


def _answerOf(eEvent):
	t = GC.getEventInfo(eEvent).getType()
	for k in range(len(D.ANSWERS)):
		if t == "EVENT_HZ_DT_" + D.ANSWERS[k].upper():
			return k
	return -1


def answer(argsList):
	"""PythonCallback of the three answers, argsList = (eEvent, EventTriggeredData)."""
	try:
		a = _answerOf(int(argsList[0]))
		rec = _ensure()
		if rec is None or a < 0:
			return
		if rec.get("ans", -1) >= 0:
			# review note 7: a second human seat answered the same question (hot seat) - the first answer stands
			iPlayer = -1
			try:
				iPlayer = int(argsList[1].ePlayer)
			except:
				pass
			if iPlayer >= 0:
				b = rec["ans"]
				_message(iPlayer, _tx("TXT_KEY_HZ_DT_ANSWERED_BEFORE", (D.ANSWERS[b],),
					"Another player has already chosen the world's climate for this game: %s. Your answer does not change it."))
			return
		rec["ans"] = a
		if a == STILL:
			keep = []
			for e in rec["q"]:
				s = _state(e[0].lstrip("~"))
				if s["act"] == 1 or e[0].startswith("~"):
					keep.append(e)
			rec["q"] = keep
		_store(rec)
		_say("the climate question was answered %s (turn %d)" % (D.ANSWERS[a], GC.getGame().getGameTurn()))
		for iPlayer in _humans():
			_message(iPlayer, _tx("TXT_KEY_HZ_DT_ANSWERED", (D.ANSWERS[a],), "The world's climate in this game: %s."))
	except:
		_log("answer")


def answerHelp(argsList):
	try:
		a = _answerOf(int(argsList[0]))
		if a < 0:
			return u""
		k = "TXT_KEY_EVENT_HZ_DT_%s_HELP" % D.ANSWERS[a].upper()
		return CyTranslator().getText(k, ())
	except:
		_log("answerHelp")
		return u""


def warmingCanDo(argsList):
	"""PythonCanDo of the core EVENTTRIGGER_GLOBALWARMING (restated by DT): only under Still (decision 11)."""
	try:
		rec = _records()
		if rec is None or not rec.get("v"):
			return True
		return rec.get("ans", -1) == STILL
	except:
		_log("warmingCanDo")
		return True

# ---------------------------------------------------------------------------------------------------------- stories
_storyTable = None


def _stories():
	global _storyTable
	if _storyTable is None:
		triggers = _index("trigger")
		t = {}
		for sType, v in D.STORIES.items():
			i = triggers.get(sType, -1)
			if i >= 0:
				t[i] = v
		_storyTable = t
	return _storyTable


_reqTable = None
_storyTurn = None


def _storyReqs():
	"""decision 34 b: trigger index -> (min population, max population, pick city, (obsolete tech indices)); the
	population bounds from the engine's own CvEventTriggerInfo, the rest from HzDeepTimeData.STORY_REQ (gen_dt.py
	reads them from the FD / YA trigger XML)."""
	global _reqTable
	if _reqTable is None:
		triggers = _index("trigger")
		techs = _index("tech")
		req = getattr(D, "STORY_REQ", {})
		t = {}
		for sType in D.STORIES.keys():
			i = triggers.get(sType, -1)
			if i < 0:
				continue
			r = req.get(sType, (0, 0, 0, ()))
			lo, hi = r[0], r[1]
			try:
				info = GC.getEventTriggerInfo(i)
				lo = info.getMinPopulation()
				hi = info.getMaxPopulation()
			except:
				_log("trigger population bounds")
			obs = []
			for n in r[3]:
				k = techs.get(n, -1)
				if k >= 0:
					obs.append(k)
			t[i] = (lo, hi, r[2], tuple(obs))
		_reqTable = t
	return _reqTable


def _storyReady(k, req, game, team, pops, total):
	"""decision 34 b: the engine would ask this story's PythonCanDo for this player now (CvPlayer::
	isEventTriggerPossible, initTriggeredData and pickTriggerCity, for the requirements FD / YA use): the game has it,
	no obsolete tech, the population bounds - for a city-picking story some city within them."""
	lo, hi, pick, obs = req
	try:
		if not game.isEventActive(k):
			return False
	except:
		pass
	for t in obs:
		if team.isHasTech(t):
			return False
	if not pick and ((lo > 0 and total < lo) or (hi > 0 and total > hi)):
		return False				# review D34-1: the engine tests the player's total only when it picks no city
	if pick and (lo > 0 or hi > 0):
		for n in pops:
			if n >= lo and (hi <= 0 or n <= hi):
				return True
		return False
	return True


def _storyOk(v, view, iTurn):
	"""The trigger's (state, phase, rank) may fire on this turn (the pacer lane, decision 15)."""
	sId, phase, rank = v[0], v[1], v[2]
	s = _state(sId)
	if s is None:
		return False
	if s["act"] == 1 and not view["ice"]:
		return False
	if s["act"] >= 2 and view["ans"] == STILL:
		return False
	if phase == "during":
		if not hzDeepTimeIs(sId):
			return False
	elif sId not in view["seen"]:
		return False
	t0 = view["begin"].get(sId, -1)
	if t0 < 0:
		return False
	if phase == "during" and s["kind"] == "winter":
		if iTurn < t0 + rank:					# a winter is short: any of its turns, by rank
			return False
	elif iTurn % D.STORY_SPACING != D.STORY_SHIFT or iTurn < t0 + D.STORY_SPACING * rank:
		return False							# DT's lane (turn % 8 == 5), rank x 8 turns after the begin
	return True


def storyCanDo(argsList):
	"""PythonCanDo canDoHzDeepTimeStory of every round-13 story, argsList = (EventTriggeredData,). One DT story per
	player and turn: the turn belongs to eligible[(turn // STORY_SPACING) % n] of the stories that may fire then and have
	not fired yet (review note 2: the engine asks every eligible trigger before it rolls, so the first one asked must
	not take every turn; review 7.2: a fired story would take its turn and fire nothing; decision 34 b: neither would
	one the engine refuses before it asks - population, obsolete techs, game activity - so those are not candidates)."""
	global _storyTurn
	try:
		data = argsList[0]
		iTrigger = int(data.eTrigger)
		iPlayer = int(data.ePlayer)
		iTurn = GC.getGame().getGameTurn()
		memo = _storyMemo.get(iPlayer)
		if memo is not None and memo[0] == iTurn:
			return iTrigger == memo[1]			# decision 34 d: every later call of the player's turn is one lookup
		table = _stories()
		if table.get(iTrigger) is None:
			_note("trigger %d calls canDoHzDeepTimeStory but is not in HzDeepTimeData.STORIES (run gen_dt.py)" % iTrigger)
			return False
		view = _viewOf()
		if not view["on"]:
			_storyMemo[iPlayer] = (iTurn, -1)
			return False
		if memo is None or memo[0] != iTurn:
			if _storyTurn is None or _storyTurn[0] != iTurn:
				# decision 34 d: the lane test (state, phase, rank, turn) is the same for every player - once a turn
				keys = list(table.keys())
				keys.sort()
				ok = []
				for k in keys:
					if _storyOk(table[k], view, iTurn):
						ok.append(k)
				_storyTurn = (iTurn, ok)
			keys = _storyTurn[1]
			elig = []
			pl = GC.getPlayer(iPlayer)
			reqs = _storyReqs()
			ready = None
			for k in keys:
				try:
					if pl.isTriggerFired(k):
						continue				# review 7.2: the engine never asks a fired (non-recurring) story again
				except:
					_log("isTriggerFired")
				if ready is None:
					# decision 34 b: once per player and turn - the city sizes, the game, the team
					game = GC.getGame()
					team = GC.getTeam(pl.getTeam())
					pops = []
					for c in _cities(pl):
						pops.append(c.getPopulation())
					total = 0
					for n in pops:
						total += n
					ready = (game, team, pops, total)
				try:
					if not _storyReady(k, reqs.get(k, (0, 0, 0, ())), ready[0], ready[1], ready[2], ready[3]):
						continue				# the engine would refuse it before asking: it never takes the turn
				except:
					_log("story requirements")
				elig.append(k)
			pick = -1
			if elig:
				pick = elig[(iTurn // D.STORY_SPACING) % len(elig)]
			memo = (iTurn, pick)
			_storyMemo[iPlayer] = memo
		return iTrigger == memo[1]
	except:
		_log("storyCanDo")
		return False


# ---------------------------------------------------------------------------------------------------------- History


def historyFacts(iPlayer):
	"""[(turn, clause)] for the Book: every state that began in this game (not those marked past at activation)."""
	out = []
	try:
		rec = _records()
		if rec is None or not rec.get("v"):
			return out
		for h in rec.get("hist", []):
			if h[2]:
				continue
			c = D.BOOK.get(h[1])
			if c:
				out.append((h[0], c))
	except:
		_log("historyFacts")
	return out


def _yearStr(iTurn):
	try:
		y = GC.getGame().getTurnYear(iTurn)
		if y < 0:
			return "%d BC" % -y
		return "AD %d" % y
	except:
		return "turn %d" % iTurn


def worldPage(scr):
	"""Draw the World tab of the History screen (scr = HzHistory's HistoryScreen: getScreen, fonts, add, xRes, yRes)."""
	try:
		_worldPage(scr)
	except:
		_log("World page")


def _worldLines(rec):
	"""The left column of the World page. Patch 13.1 (decision 38 e): a state marked past when DT came to a running
	game (hist flag 1) has no date of its own - it is listed without one, not at the activation turn; the dates that
	are shown are labelled as the game's calendar, apart from the real-history line."""
	W = D.WORLD
	lines = []
	if rec is None:
		lines.append(W["next_none"])
	else:
		if rec.get("ice"):
			lines.append(W["ice"])
		cur = rec.get("win") or rec.get("ph") or rec.get("ep")
		if cur:
			t = 0
			early = 0
			for h in rec.get("hist", []):
				if h[1] == cur:
					t = h[0]
					early = h[2]
			if early:
				lines.append(W["now_before"] % {"name": D.NAME.get(cur, cur)})
			else:
				lines.append(W["now"] % {"name": D.NAME.get(cur, cur), "year": _yearStr(t)})
			lines.append(W["model"] % {"model": D.MODEL.get(cur, "")})
		else:
			lines.append(W["now_none"])
		P = rec.get("pulse")
		if P is not None:
			lines.append(W["running"] % {"name": D.NAME.get(P["id"].lstrip("~"), P["id"]), "done": P["pos"], "total": P["n"]})
		nxt = None
		for e in rec.get("q", []):
			if not e[0].startswith("~"):
				nxt = e
				break
		if nxt is not None:
			lines.append(W["next"] % {"name": D.NAME.get(nxt[0], nxt[0]), "turns": max(0, nxt[2] - GC.getGame().getGameTurn())})
		else:
			lines.append(W["next_none"])
		a = rec.get("ans", -1)
		if a >= 0:
			lines.append(W["answer"] % {"answer": D.ANSWERS[a]})
		else:
			lines.append(W["answer_none"])
		iActive = GC.getGame().getActivePlayer()
		if rec.get("dr", {}).get(iActive, 0):
			lines.append(W["drowned_me"] % {"n": rec["dr"][iActive]})
		lines.append("")
		hist = rec.get("hist", [])
		if hist:
			lines.append(W["list_head"])
		for h in hist:
			if h[2]:
				lines.append(W["past_before"] % {"name": D.NAME.get(h[1], h[1])})
			else:
				lines.append(W["past"] % {"year": _yearStr(h[0]), "name": D.NAME.get(h[1], h[1])})
	return lines


# Text width for the World page (patch 15.1 F5): font list entry 4 (ScreenResolution.calibrate, 53-68: font 0b at
# scale 0, 1b at 1, 2b at 2, 3b at 3), measured on the game's frames (round 15 pictures, 2026-12-06): about 6.0 px per
# lower-case letter for font 0 plus 1.075 per size step, bold 10 per cent wider, 8 per cent margin; capitals, digits,
# narrow characters and spaces weighted.
_WNARROW = "ilj.,'!|:;()-tfrI1"


def _textW(s, fs):
	n = {0: 0, 1: 1, 2: 2, 3: 3}.get(fs, 1)
	unit = (6.03 + 1.075 * n) * 1.1 * 1.08
	t = 0.0
	for ch in s:
		if ch == " ":
			t += 0.9
		elif ch in _WNARROW:
			t += 0.65
		elif ch.isdigit():
			t += 1.15
		elif ch.isupper() or ch in "%mwMW@":
			t += 1.3
		else:
			t += 1.0
	return t * unit


def _wrapCol(s, w, fs):
	"""s as rows no wider than w pixels (estimated): broken at spaces; a single word too long is cut with '.'."""
	out = []
	cur = ""
	for word in s.split(" "):
		if cur:
			trial = cur + " " + word
		else:
			trial = word
		if _textW(trial, fs) <= w:
			cur = trial
			continue
		if cur:
			out.append(cur)
		cur = word
		while _textW(cur, fs) > w and len(cur) > 2:
			cur = cur[:-2] + "."
	if cur:
		out.append(cur)
	return out


def _worldPage(scr):
	screen = scr.getScreen()
	f = scr.fonts
	eWid = WidgetTypes.WIDGET_GENERAL
	W = D.WORLD
	rec = _ensure()
	X = scr.xRes
	Y = scr.yRes
	lines = _worldLines(rec)
	y = 60
	k = 0
	# patch 15.1 (decision 24 F5): a line wider than the left column wraps inside it (picture P5: "Real history: ..."
	# ran over the right column at 1024 x 768); the right column starts at X // 2 + 20
	wCol = X // 2 + 20 - 24 - 16
	fs = getattr(scr, "fontScale", 1)
	for s in lines:
		if s:
			for part in _wrapCol(s, wCol, fs):
				screen.setLabel(scr.add("HzDTWorldL%d" % k), "", f[4] + part, 1 << 0, 24, y, 0, FontTypes.GAME_FONT, eWid,
					0, 0)
				y += 22
				k += 1
		else:
			y += 22
			k += 1
	# the counts
	x2 = X // 2 + 20
	y2 = 60
	screen.setLabel(scr.add("HzDTWorldC"), "", f[3] + W["counts"], 1 << 0, x2, y2, 0, FontTypes.GAME_FONT, eWid, 0, 0)
	y2 += 26
	if rec is not None:
		cnt = rec.get("cnt", {})
		k = 0
		for kind in sorted(cnt.keys()):
			screen.setLabel(scr.add("HzDTWorldK%d" % k), "", f[4] + "%s: %d" % (D.KIND_WORDS.get(kind, kind), cnt[kind]), 1 << 0,
				x2, y2, 0, FontTypes.GAME_FONT, eWid, 0, 0)
			y2 += 22
			k += 1
	# the curve of the cold dial: rows (Act II) and the Act I cold dial in rows-equivalents (cold / 250)
	y2 += 16
	screen.setLabel(scr.add("HzDTWorldG"), "", f[4] + W["curve"], 1 << 0, x2, y2, 0, FontTypes.GAME_FONT, eWid, 0, 0)
	y2 += 24
	gw = X - x2 - 40
	gh = 160
	if rec is not None and gw > 100 and y2 + gh < Y - 80:
		canvas = scr.add("HzDTWorldCanvas")
		screen.addDrawControl(canvas, None, x2, y2, gw, gh, eWid, 1, 2)
		curve = rec.get("curve", [])
		tNow = GC.getGame().getGameTurn()
		t0 = rec.get("t0", 0)
		pts = []
		for c in curve:
			v = c[4] + (c[1] + 125) // 250			# rows + Act I cold in quarter steps
			pts.append((c[0], v))
		pts.append((tNow, pts and pts[-1][1] or 0))
		span = max(1, tNow - t0)
		col = GC.getInfoTypeForString("COLOR_WHITE")
		def gx(t):
			return int((t - t0) * (gw - 8) // span) + 4
		def gy(v):
			v = max(-3, min(5, v))
			return int(gh - 8 - (v + 3) * (gh - 16) // 8)
		k = 0
		for j in range(1, len(pts)):
			a = pts[j - 1]
			b = pts[j]
			screen.addLineGFC(canvas, "HzDTWorldLn%d" % k, gx(a[0]), gy(a[1]), gx(b[0]), gy(a[1]), col)
			k += 1
			screen.addLineGFC(canvas, "HzDTWorldLn%d" % k, gx(b[0]), gy(a[1]), gx(b[0]), gy(b[1]), col)
			k += 1
		y2 += gh + 16
	screen.setText(scr.add("HzDTWorldOverlay"), "", f[4] + "<color=255,220,120>[" + W["overlay"] + "]</color>", 1 << 0,
		x2, y2, 0, FontTypes.GAME_FONT, eWid, 0, 0)


def worldInput(scr, name):
	"""Clicks on the World page; True when handled."""
	try:
		if name == "HzDTWorldOverlay":
			overlay(not _overlayOn)
			return True
	except:
		_log("World page input")
	return False

# ---------------------------------------------------------------------------------------------------------- hooks


def _firstLook():
	global _first
	if _first:
		return
	_first = True
	rec = _ensure()
	if rec is None:
		return
	try:
		_remap(rec)
		_store(rec)
	except:
		_log("remap")
	try:
		if _netShelf(rec):
			_store(rec)
	except:
		_log("shelf safety net")
	try:
		_markersAll(rec)
	except:
		_log("markers at load")


def onBeginGameTurn(argsList):
	try:
		iTurn = int(argsList[0])
		_firstLook()
		rec = _records()
		if rec is None or not rec.get("v"):
			return
	except:
		_log("BeginGameTurn")
		return
	try:
		due = None
		for e in rec["q"]:
			if e[2] <= iTurn and (due is None or e[2] < due[2]):
				due = e
		before = rec.get("pulse")
		if due is not None:
			_begin(rec, due)					# overtakes a running pulse (decision 23)
		if rec.get("pulse") is not None and rec.get("pulse") is before:
			_movedFrom.clear()
			_pulseStep(rec)
			_store(rec)
	except:
		_log("climate turn")
	try:
		_tellFar()
	except:
		_log("far-move messages")
	try:
		if _roadTell(rec):				# patch 13.1: land-road messages owed since a founding
			_store(rec)
	except:
		_log("land-road messages")


def onBeginActivePlayerTurn(argsList):
	try:
		_firstLook()
		if _overlayOn:
			overlay(True, True)				# review S6: redrawn quietly
	except:
		_log("BeginActivePlayerTurn")


def onTechAcquired(argsList):
	try:
		iTech = int(argsList[0])
		iTeam = int(argsList[1])
		if not _majorTeam(iTeam):
			return
		rec = _records()
		if rec is None or not rec.get("v"):
			return
		cols = _techColumns()
		if iTech < 0 or iTech >= len(cols) or cols[iTech] <= rec.get("lead", 0):
			return
		rec["lead"] = cols[iTech]
		_store(rec)
		_schedule(rec, GC.getGame().getGameTurn())
	except:
		_log("techAcquired")


def onCityChanged(argsList):
	"""cityBuilt [city] / cityAcquired [owner, previous, city, ...]: the city's markers."""
	try:
		rec = _records()
		if rec is None or not rec.get("v"):
			return
		c = None
		for a in argsList:
			if hasattr(a, "changeHasBuilding"):
				c = a
				break
		if c is None:
			return
		ids = _markerIds()
		if ids:
			_markCity(rec, c, ids)
	except:
		_log("city markers")
		return
	try:
		_roadCity(rec, c)					# decision 30: a city founded during Act I gets its land road at once
	except:
		_log("land road of a new city")


def onLoad(argsList):
	resetCaches()


def onGameStart(argsList):
	global _newGame
	resetCaches()
	_newGame = True
	try:
		rec = _records()
		if rec is not None and not rec.get("v"):
			_activate(rec)
	except:
		_log("GameStart")


def onMapRegen(argsList):
	"""review M1: Esc > Regenerate Map at turn 0 makes a new map (with its own HzDT1 strings) but reports MapRegen, not
	GameStart, and BugData keeps its tables: the old map's record is dropped and DT activates on the new map."""
	global _newGame, _overlayOn
	resetCaches()
	_newGame = True
	_overlayOn = False
	try:
		import SdToolKit
		SdToolKit.sdSetGlobal(D.RECORD_MOD, D.RECORD_KEY, {})
		rec = _records()
		if rec is not None:
			_activate(rec)
			_say("map regenerated: the record of the old map was dropped, DT activated on the new one")
	except:
		_log("MapRegen")


class HzDeepTime:
	"""BUG <events module="HzDeepTime"/>: created once with the event manager."""

	def __init__(self, eventManager):
		for ev, fn in (("BeginGameTurn", onBeginGameTurn), ("BeginActivePlayerTurn", onBeginActivePlayerTurn),
				("techAcquired", onTechAcquired), ("cityBuilt", onCityChanged), ("cityAcquired", onCityChanged),
				("OnLoad", onLoad), ("GameStart", onGameStart), ("MapRegen", onMapRegen)):
			try:
				eventManager.addEventHandler(ev, fn)
			except:
				_log("register %s" % ev)
		try:
			eventManager.addShortcutHandler("Alt Ctrl F", onOverlayKey)
		except:
			_log("register the shortcut Alt+Ctrl+F")
		try:
			import HzHistory
			if hasattr(HzHistory, "registerTab"):
				HzHistory.registerTab(2, "HzHistTabWorld", D.WORLD["tab"], worldPage, worldInput)
			if hasattr(HzHistory, "registerFacts"):
				HzHistory.registerFacts(historyFacts)
		except:
			_log("register the World tab")
