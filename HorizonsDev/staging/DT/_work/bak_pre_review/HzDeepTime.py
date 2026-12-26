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
##
## 2. ACTIVATION. At GameStart (and at the first turn of a game without a record): plot 0's script data "HzDT1H:" =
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
## city releases its doorstep). When T5 completes, every Shelf Plain still dry becomes TERRAIN_PLAINS and that is its
## new baseline (ocean / sea beside it turns coast). Safety net (decision 27): at activation and at every load a
## TERRAIN_HZ_SHELF land plot without a stored shelf baseline (put there by anything but the map script, e.g. an old
## normaliser) becomes TERRAIN_PLAINS. A stored shelf plot that something else changed (plot type or terrain - e.g. the
## start normaliser made it grassland) no longer holds DT's value: it is left alone for good ("foreign"), never drowns,
## and the forecast and the overlay do not count it.
## A plot whose plot type or terrain is no longer what DT expects (someone else changed it) is left alone for good.
## Drowning and other plot-type changes go through CyPlot.reshape (r15 E1: units moved, local areas, caches); the held
## plots through setPlotType(.., False, True) after moving the units by Python (NPC animals are killed). A plot coming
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
_storyMemo = {}
pulseLog = []				# (turn, state id, walked, applied, skipped, held done, cost spent, last, credit a turn) - tests / bench
msgLog = []					# (turn, player, text)
beginLog = []				# (turn, state id or "~id", the climate's dials then, plot changes) - tests / bench
markerLog = []				# (turn, owner, city id, marker index, granted 1 / withdrawn 0)
skipLog = {}				# reason -> count (session)


def resetCaches():
	global _types, _geo, _speed, _cols, _ctx, _states, _diffs, _view, _first, _newGame, _storyMemo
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
		return rec
	except:
		_log("records")
		return None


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
		CyInterface().addMessage(iPlayer, False, D.MESSAGE_TIME, text, None,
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
		slot = {"terrain": 1, "feature": 2, "bonus": 4, "improvement": 5}[kind]
		for d in (rec.get("base", {}), rec.get("known", {})):
			for k in list(d.keys()):
				v = list(d[k])
				if slot < len(v) and v[slot] >= 0:
					v[slot] = m.get(v[slot], -1)
				d[k] = tuple(v)
		_note("%s ids remapped (the XML changed since they were stored)" % kind)


def _grid(rec):
	"""The baseline grid: the live map with every stored baseline put back."""
	M = GC.getMap()
	w, h, bx, by = _geometry()
	n = w * h
	pt = [0] * n
	ter = [0] * n
	feat = [0] * n
	river = [0] * n
	bonus = [0] * n
	for i in range(n):
		p = M.plotByIndex(i)
		pt[i] = int(p.getPlotType())
		ter[i] = p.getTerrainType()
		feat[i] = p.getFeatureType()
		if p.isRiverSide():
			river[i] = 1
		bonus[i] = p.getBonusType(-1)
	base = rec.get("base", {})
	for i, v in base.items():
		if 0 <= i < n:
			pt[i] = v[0]
			ter[i] = v[1]
			feat[i] = v[2]
			if len(v) > 4:
				bonus[i] = v[4]
	return {"W": w, "H": h, "wrapX": int(bx), "wrapY": int(by), "pt": pt, "ter": ter, "feat": feat, "river": river,
		"bonus": bonus}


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
		n += 1
	if n:
		_say("%d Shelf Plain plots without a stored baseline became Plains (decision 27)" % n)
	return n


def _willChange(rec, it, SA):
	"""What the forecast and the overlay show: the change will really be played (not a city, not a plot someone else
	changed, not the doorstep of a city)."""
	i = it[2]
	if i in rec["fx"]:
		return False
	p = GC.getMap().plotByIndex(i)
	if p.isCity():
		return False
	e = _expect(rec, i, SA)
	if int(p.getPlotType()) != e[0] or p.getTerrainType() != e[1]:
		return False
	if it[3] == WATER and int(p.getPlotType()) != WATER and _besideCity(i):
		return False
	return True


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


def _activate(rec, bNew):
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
		_activate(rec, _newGame)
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
				lambda a: "Forecast: %s will begin in %s. The sea will take %s within reach of your cities, with %s and %s of yours. The shore next to a city is kept: the eight plots around every city never drown."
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
			main, cut = _diff(rec, tuple(p["A"]), tuple(p["B"]))
			if main:
				x, y = _xy(main[0][2])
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
	extra = _rejoin(rec, main + cut, B, touched)
	if not main and not cut and not extra:
		rec["map"] = B
		_maybeKeepShelf(rec)
		return 0
	span = _scaled(D.SPAN, D.SPAN_MAX)
	if _state(sId.lstrip("~"))["kind"] == "winter":
		span = max(1, _scaled(D.WINTER, D.WINTER_MAX) // 2)		# a winter comes and goes inside its WINTER turns
	SA = _world(rec, A)
	total = 0
	for it in main + extra:
		total += _costOf(_expect(rec, it[2], SA), it)
	credit = (total + span - 1) // span
	if credit > D.TURN_BUDGET:
		credit = D.TURN_BUDGET
	if credit < 1:
		credit = 1
	rec["pulse"] = {"id": sId, "act": act, "A": A, "B": B, "t0": GC.getGame().getGameTurn(), "span": span,
		"credit": credit, "bank": 0, "cost": total, "pos": 0, "n": len(main), "defer": [], "lost": lost,
		"extra": extra, "touched": []}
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
	for k in range(P["pos"]):
		touched.append(walk[k][2])
	seen = {}
	keep = []
	for i in touched:
		if i in seen:
			continue
		seen[i] = 1
		keep.append(i)
		if i not in rec["fx"]:
			p = M.plotByIndex(i)
			rec["known"][i] = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
	hold = rec.setdefault("hold", {})
	n = len(walk)
	for k in range(max(P["pos"], P["n"]), n):
		hold[walk[k][2]] = 1
	P["touched"] = keep
	rec["pulse"] = None
	_logAdd(beginLog, (GC.getGame().getGameTurn(), "^" + P["id"], tuple(P["B"]), P["pos"]))
	_say("state %s overtaken after %d of %d items" % (P["id"], P["pos"], n))


def _walkList(rec, P):
	main, cut = _diff(rec, tuple(P["A"]), tuple(P["B"]))
	out = list(main)
	for it in P.get("extra", []):
		out.append(tuple(it))
	return out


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
	main, cut = _diff(rec, A, B)
	SA = _world(rec, A)
	SB = _world(rec, B)
	if SA is None or SB is None:
		rec["pulse"] = None
		return
	walk = _walkList(rec, P)
	pos = P["pos"]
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
		if spent + c > bank:
			break
		r = _apply(rec, P, it, SA, False)
		if r == 1:
			applied += 1
			spent += c
		elif r == 2:
			P["defer"].append(it)
			spent += D.COST_FEATURE
		else:
			skipped += 1
			spent += D.COST_FEATURE
		k += 1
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
		_finishPulse(rec, P)
	_logAdd(pulseLog, (iTurn, P["id"], k - pos, applied, skipped, nCut, spent, last, P["credit"]))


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
	e = _expect(rec, i, SA)
	if int(p.getPlotType()) != e[0] or p.getTerrainType() != e[1]:
		rec["fx"][i] = 1
		return "foreign"
	if it[3] == WATER and int(p.getPlotType()) != WATER and _besideCity(i):
		return "doorstep"
	if P["act"] >= 2 and p.getImprovementType() >= 0:
		return "worked"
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
	if feat >= 0 and p.getFeatureType() != feat and p.canHaveFeature(feat):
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
		if why in ("city", "worked", "doorstep"):
			_hold(rec, p, i)
			rec.setdefault("hold", {})[i] = 1
		return r
	fromV = _expect(rec, i, SA)
	livePt = int(p.getPlotType())
	if pt != livePt and not bHeld:
		if p.wouldRecalculateAreas(pt):
			return 2
	_snapshot(rec, p, i)
	if pt != livePt:
		_reshapePlot(rec, P, p, i, pt, ter, feat, kind, bHeld)
	else:
		changesFeat = feat != fromV[2] or (i in rec["fp"] and p.getFeatureType() >= 0)
		cur = p.getFeatureType()
		if changesFeat and cur >= 0 and cur != feat:
			p.setFeatureType(-1, 0)
			if i in rec["fp"]:
				del rec["fp"][i]
		if feat >= 0 and _impassable(feat):
			_evacuate(rec, p, i, True)
		if p.getTerrainType() != ter:
			p.setTerrainType(ter, True, True)
			_keepValidFeature(p)
		if changesFeat:
			_setFeature(rec, p, i, feat)
		if kind == "dry":
			_floodPlains(rec, p, i, feat)
		_dropInvalidImprovement(p)
	_done(rec, p, i, kind)
	return 1


def _done(rec, p, i, kind):
	now = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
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
		_evacuate(rec, p, i, pt == WATER)
		p.setPlotType(_plotType(pt), False, True)
		if pt == WATER:
			_clearRiverEdges(p, i)
		p.setTerrainType(ter, False, True)
	else:
		if not p.reshape(pt, ter):
			_skip("reshape refused")
			return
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
		if _hash(i) % 1000 < D.FISH_PERMILLE:
			fish = []
			idx = _index("bonus")
			for sType in D.FISH_BONUSES:
				if sType in idx:
					fish.append(idx[sType])
			if fish:
				bf = fish[(_hash(i) // 1000) % len(fish)]
				if p.canHaveBonus(bf, True):
					p.setBonusType(bf)
	if wasShelf and owner >= 0:
		dr = rec["dr"]
		dr[owner] = dr.get(owner, 0) + 1
		P["lost"][owner] = P["lost"].get(owner, 0) + 1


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
		if y + 1 < h:
			q = M.plotByIndex((y + 1) * w + x)		# the plot north of it: its south edge (isNOfRiver)
			if q.isNOfRiver():
				q.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
		if x - 1 >= 0:
			q = M.plotByIndex(y * w + x - 1)		# the plot west of it: its east edge (isWOfRiver)
			if q.isWOfRiver():
				q.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	except:
		_log("river edges beside a drowned plot")


def _evacuate(rec, p, i, toWater):
	"""Move every unit off a plot that changes domain (or gets impassable sea ice). NPC animals are killed. A unit is
	moved to the nearest plot of its own domain within 6 rings (deterministic order) that is no city of another owner."""
	units = []
	for k in range(p.getNumUnits()):
		units.append(p.getUnit(k))
	if not units:
		return
	M = GC.getMap()
	w, h, bx, by = _geometry()
	x0, y0 = i % w, i // w
	dests = {}
	for u in units:
		try:
			if u.isCargo():
				continue							# moves with its transport (bench A2 Q3)
			if u.isAnimal():						# decision 10: NPC animals may die
				u.kill(False, -1)
				continue
			bSea = u.getDomainType() == 0		# DomainTypes.DOMAIN_SEA
			key = (u.getGroupID(), bSea, u.getOwner())
			if key in dests:
				# bench A2 Q3: setXY(bGroup True) moves only that unit - every member of a stack is moved itself,
				# to the same plot, and stays in its group
				u.setXY(dests[key][0], dests[key][1], True, True, False)
				continue
			dest = None
			for r in range(1, 7):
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
						q = M.plotByIndex(ny * w + nx)
						if q.isWater() != bSea:
							continue
						if q.isCity() and q.getOwner() != u.getOwner():
							continue
						if q.isImpassable():
							continue
						dest = (nx, ny)
						break
					if dest is not None:
						break
				if dest is not None:
					break
			if dest is None:
				_skip("unit without a place")
				continue
			dests[key] = dest
			u.setXY(dest[0], dest[1], True, True, False)
		except:
			_log("move a unit off a changing plot")


def _applyHeld(rec, P, held, SA, SB):
	"""The held plot-type changes: all at once, ONE area rebuild, then the water terrain around them and a refresh."""
	if not held:
		return 0
	held.sort()
	done = []
	for it in held:
		r = _apply(rec, P, it, SA, True)
		if r == 1:
			done.append(it[2])
	if not done:
		return 0
	t0 = _clock()
	M = GC.getMap()
	M.recalculateAreas()
	R = _rules()
	seen = {}
	for i in done:
		for j in [i] + _neighbours(i):
			if j in seen:
				continue
			seen[j] = 1
			q = M.plotByIndex(j)
			if not q.isWater() or q.isCity() or j in rec["fx"]:
				continue
			t = R.target(_ctx, SB, j)
			if t[0] == WATER and q.getTerrainType() != t[1]:
				q.setTerrainType(t[1], True, True)
	for i in done:
		try:
			M.plotByIndex(i).reshape(-1, -1)		# the r15 refresh of the plot's caches (paper H; probe Q2)
		except:
			_log("refresh after the area rebuild")
	_say("pulse %s: %d held plots, areas rebuilt in %.2f s" % (P["id"], len(done), _clock() - t0))
	return len(done)


def _finishPulse(rec, P):
	rec["map"] = tuple(P["B"])
	rec["pulse"] = None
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


def _keepShelf(rec):
	"""decision 21: when Act I ends, every Shelf Plain still dry gets TERRAIN_PLAINS as its new baseline, and ocean /
	sea beside it the coast of the same family. Only the baseline changes here: the plots go to the hold set with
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
	kept = []
	for i in range(w * h):
		p = M.plotByIndex(i)
		if p.getTerrainType() == iS and not p.isWater():
			kept.append(i)
	base = rec["base"]
	hold = rec.setdefault("hold", {})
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
	_ctx = None
	_states = {}
	_diffs = {}
	_context(rec)
	_store(rec)
	_say("end of Act I: %d dry Shelf Plains get a Plains baseline, %d sea plots beside them a coast baseline" % (len(kept), shore))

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
	"""The changes of the running pulse (what is left) or else of the next queued state that changes the map."""
	P = rec.get("pulse")
	if P is not None:
		walk = _walkList(rec, P)
		main, cut = _diff(rec, tuple(P["A"]), tuple(P["B"]))
		return _shown(rec, walk[P["pos"]:] + cut, tuple(P["A"]))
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
	return []


def _shown(rec, items, A):
	SA = _world(rec, A)
	if SA is None:
		return items
	out = []
	for it in items:
		if _willChange(rec, it, SA):
			out.append(it)
	return out


def overlay(bOn):
	"""Show / hide the forecast on the map (decision 9)."""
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
		items = _overlayItems(rec)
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
		if rec is None or a < 0 or rec.get("ans", -1) >= 0:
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


def storyCanDo(argsList):
	"""PythonCanDo canDoHzDeepTimeStory of every round-13 story, argsList = (EventTriggeredData,)."""
	try:
		data = argsList[0]
		iTrigger = int(data.eTrigger)
		v = _stories().get(iTrigger)
		if v is None:
			_note("trigger %d calls canDoHzDeepTimeStory but is not in HzDeepTimeData.STORIES (run gen_dt.py)" % iTrigger)
			return False
		sId, phase, rank = v[0], v[1], v[2]
		view = _viewOf()
		if not view["on"]:
			return False
		s = _state(sId)
		if s is None:
			return False
		if s["act"] == 1 and not view["ice"]:
			return False
		if s["act"] >= 2 and view["ans"] == STILL:
			return False
		iTurn = GC.getGame().getGameTurn()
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
		iPlayer = int(data.ePlayer)
		if _storyMemo.get(iPlayer) == iTurn:
			return False
		_storyMemo[iPlayer] = iTurn
		return True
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


def _worldPage(scr):
	screen = scr.getScreen()
	f = scr.fonts
	eWid = WidgetTypes.WIDGET_GENERAL
	W = D.WORLD
	rec = _ensure()
	X = scr.xRes
	Y = scr.yRes
	lines = []
	if rec is None:
		lines.append(W["next_none"])
	else:
		if rec.get("ice"):
			lines.append(W["ice"])
		cur = rec.get("win") or rec.get("ph") or rec.get("ep")
		if cur:
			t = 0
			for h in rec.get("hist", []):
				if h[1] == cur:
					t = h[0]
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
		for h in rec.get("hist", []):
			s = W["past"] % {"year": _yearStr(h[0]), "name": D.NAME.get(h[1], h[1])}
			if h[2]:
				s += " " + W["silent"]
			lines.append(s)
	y = 60
	k = 0
	for s in lines:
		if s:
			screen.setLabel(scr.add("HzDTWorldL%d" % k), "", f[4] + s, 1 << 0, 24, y, 0, FontTypes.GAME_FONT, eWid, 0, 0)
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
			_pulseStep(rec)
			_store(rec)
	except:
		_log("climate turn")


def onBeginActivePlayerTurn(argsList):
	try:
		_firstLook()
		if _overlayOn:
			overlay(True)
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


def onLoad(argsList):
	resetCaches()


def onGameStart(argsList):
	global _newGame
	resetCaches()
	_newGame = True
	try:
		rec = _records()
		if rec is not None and not rec.get("v"):
			_activate(rec, True)
	except:
		_log("GameStart")


class HzDeepTime:
	"""BUG <events module="HzDeepTime"/>: created once with the event manager."""

	def __init__(self, eventManager):
		for ev, fn in (("BeginGameTurn", onBeginGameTurn), ("BeginActivePlayerTurn", onBeginActivePlayerTurn),
				("techAcquired", onTechAcquired), ("cityBuilt", onCityChanged), ("cityAcquired", onCityChanged),
				("OnLoad", onLoad), ("GameStart", onGameStart)):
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
