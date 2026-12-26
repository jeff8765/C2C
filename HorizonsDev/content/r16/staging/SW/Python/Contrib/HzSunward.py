## HzSunward.py - Horizons pack, round 16 "Sunward", batch SW: the Dyson swarm built on the map around the Sun.
##
## Installed as Assets\Python\Contrib\HzSunward.py with its tables HzSunwardData.py. Callers:
##   hzSunwardPulse      PythonCanDo of EVENTTRIGGER_HZ_SW_PULSE (iWeight -1): pulse() - ALWAYS False
##   hzSunwardStory      PythonCanDo of the round-16 stories that need a rule (batch SF): storyCanDo()
##   hzSunwardGiveMass   PythonCallback of a story choice that gives mass for one field (batch SF): giveMassCallback()
##   (the thin wrappers sit in EntryPoints\CvRandomEventInterface.py between "# horizons-sunward begin / end")
##   <events module="HzSunward"/> in Config\init.xml: the class HzSunward below (unitBuildImprovement, unitBuilt,
##   OnLoad, GameStart, ModNetMessage, the three hooks, the Book facts and - if batch SU's HzSunwardScreen.py is
##   installed - the Swarm tab).
## Specification: HorizonsDev\content\r16\PYTHON_SPEC_R16.md; notes with the engine facts (file and line of every call):
## HorizonsDev\content\r16\staging\SW\_work\notes_SW.md.
##
## THE PULSE (the route of rounds 8, 11 and 15). The DLL tests the iWeight -1 trigger once per game turn for every
## player that is no NPC, at the start of that player's turn, after testing its two technologies (Mercury Disassembly,
## Swarm Orchestration) in C++. pulse() does the work and answers False, so the trigger never fires. The first pulse of
## a game turn also runs the WORLD STEP (finding the Sun once per game, the berths, the stage, the looks, the quarries'
## looks, the audit, the Keystone). Under GAMEOPTION_NO_EVENTS the pulse never runs and no field can be laid; only the
## Keystone rule of a map without a Sun is kept (the Coordinator carries the Keystone - buildingBuilt and OnLoad), so
## the Dyson Swarm victory stays winnable (review r16-rev-py).
##
## THE LEDGERS. One record in the save: SdToolKit.sdGetGlobal("Horizons", "sunward"). "f" = the fields (plot -> [builder,
## turn]) - the truth; the features on the map are its picture and the audit mends either from the other. "q" = the
## quarries (plot -> [owner, turn opened]) - there the feature is the truth.
##
## RULE 11 (the player's map rule). Every map write of this module goes through _setLook, which first asks _free: never
## on a city plot or on any of the eight plots around a city. There is exactly one feature write call in this file.
##
## WHAT REACHES CITIES. Only marker buildings in the capital (effects in XML), swapped when a value changes; Python never
## writes a city value, so a recalculation changes nothing.
##
## Defensive: every entry point catches its own exceptions, writes the FIRST failure of each to PythonErr.log and returns
## the safe default. A damaged record is set aside under "bad" and rebuilt from the map. A missing Type: the module is
## dormant. Rounds 8, 12, 15 or the History screen absent: that hook / tab is off, the rest works.
## Multiplayer: every change is a pure function of the game state, the XML and the record; a dial click travels as a
## mod net message in a network game.
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *
import HzSunwardData as D

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- state
# Session memory only (the record in the save is section 2 of the specification):
_errors = []			# entry points / notes logged once
_types = {}				# kind -> {Type: index}
_ids = None				# resolved ids (dict); False = a required Type is missing (dormant); None = not resolved yet
_geo = None				# (width, height, wrap x, wrap y)
_memo = {}				# player -> game turn of its last pulse
_lastTurn = None		# game turn last seen (smaller = another game was loaded)
_checked = None			# (game turn, id of the record) validated last
_cur = {}				# look queue: "pos" cursor, "chg" a change in this pass, "st" stage of the pass; "seed" cursor
_audited = [None]		# id of the record audited since the session began (the audit runs once after a load)
_ringCache = [None, None]
_hookTurn = [None]		# game turn the hooks were last asked
_wb = [None, None]		# patch 16.1: (game turn, [writes left]) - ONE budget per turn, world step and rivals
_lookDue = {}			# patch 16.1: plots of rivals' fields whose look waits for budget (done first next turn)
_rimCache = [None, None]	# patch 16.1: (key, the Sun's plots from the rim inward)
_fogCache = [None, None]	# patch 16.1: (key, the plots a field holder sees: the Sun + FOG_DEPTH around it)
_fog = {}				# patch 16.1: team -> {plot: 1} given extra sight in this session
_fogTurn = {}			# patch 16.1: team -> game turn of its sight (engine call A only: counts last one turn)
fogLog = []				# patch 16.1: (turn, team, plots given sight now, call "B" / "A") - tests / bench
_gridMemo = [None]		# review 16.1: False once this session's map is known to need no wait (_gridWait)
_waitNow = [False]		# review 16.1: the last _gridWait answered True (the record is not unusable, it waits)
GROWN_GRID = (188, 164)	# review 16.1: the grid of a C2C_Sol map the engine grew east (rebuilt19, INTERFACE_GROW 1)
_mods = {}				# module name -> module or False (other rounds' modules, looked up once per session)
_triggerTypes = None
_ORIG = [None]			# round 8's swarmEpilogue while ours is bound in HzCrescendo
HOOKS = {"sails": False, "mirrors": False, "epilogue": False, "destiny": False}
STATS = {"pulse": [0, 0.0, 0.0], "world": [0, 0.0, 0.0], "story": [0, 0.0, 0.0], "event": [0, 0.0, 0.0]}
fieldLog = []			# (turn, player, plot, "unit" / "ai" / "audit") - tests / bench
_B_FIELD = -2			# build ids of the two builds (the event handler's one integer test); -2 = none
_B_QUARRY = -2
_U_COHORT = -2
_B_COORD = -2			# the Coordinator's building id (the buildingBuilt handler's one integer test)


def resetCaches():
	"""Forget everything this module remembers in the session (load, new game, tests; harmless at any time)."""
	global _types, _ids, _geo, _memo, _lastTurn, _checked, _cur, _triggerTypes, _mods, _B_FIELD, _B_QUARRY, _U_COHORT
	global _B_COORD
	_types = {}
	_ids = None
	_geo = None
	_memo = {}
	_lastTurn = None
	_checked = None
	_cur = {}
	_triggerTypes = None
	_mods = {}
	_audited[0] = None
	_ringCache[0] = None
	_ringCache[1] = None
	_hookTurn[0] = None
	_wb[0] = None
	_wb[1] = None
	_lookDue.clear()
	_rimCache[0] = None
	_fogCache[0] = None
	_fog.clear()
	_fogTurn.clear()
	del fogLog[:]
	_gridMemo[0] = None
	_B_FIELD = -2
	_B_QUARRY = -2
	_U_COHORT = -2
	_B_COORD = -2
	del fieldLog[:]


def _note(where):
	"""Log a condition (not an exception) once per session."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzSunward: %s - not logged again\n" % where)
	except:
		pass


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzSunward: %s failed (%s: %s) - safe default used; further failures of it are not logged\n"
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
		sys.stdout.write("HzSunward: %s\n" % line)
	except:
		pass


def _clock():
	try:
		import time
		return time.clock()
	except:
		return 0.0


def _stat(name, t0):
	try:
		s = STATS[name]
		dt = _clock() - t0
		s[0] = s[0] + 1
		s[1] = s[1] + dt
		if dt > s[2]:
			s[2] = dt
	except:
		pass


def _isInt(x):
	return isinstance(x, int) or type(x).__name__ == "long"


# Every Type is looked up in a name table built from the infos (once per kind and session), never with
# getInfoTypeForString: an unknown name asked that way writes into Xml_MissingTypes.log.
_KINDS = {
	"building": ("getNumBuildingInfos", "getBuildingInfo"),
	"unit": ("getNumUnitInfos", "getUnitInfo"),
	"tech": ("getNumTechInfos", "getTechInfo"),
	"trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
	"feature": ("getNumFeatureInfos", "getFeatureInfo"),
	"terrain": ("getNumTerrainInfos", "getTerrainInfo"),
	"build": ("getNumBuildInfos", "getBuildInfo"),
	"victory": ("getNumVictoryInfos", "getVictoryInfo"),		# r20: the Coordinator stand-in
}


def _index(kind):
	table = _types.get(kind)
	if table is None:
		sNum, sGet = _KINDS[kind]
		n = getattr(GC, sNum)()
		get = getattr(GC, sGet)
		table = {}
		for i in range(n):
			info = get(i)
			if info is not None:
				table[info.getType()] = i
		_types[kind] = table
	return table


def _resolve():
	"""The ids of every Type the module uses (once per session). False if a required Type is missing: the module is
	then dormant for the session (one log line) and every handler returns at once."""
	global _ids, _B_FIELD, _B_QUARRY, _U_COHORT, _B_COORD
	if _ids is not None:
		return _ids
	missing = []
	ids = {}
	feat = _index("feature")
	F = {}
	for k, t in D.FEATURES.items():
		F[k] = feat.get(t, -1)
		if F[k] < 0:
			missing.append(t)
	ids["F"] = F
	ter = _index("terrain")
	ids["sun"] = ter.get(D.TERRAIN_SUN, -1)
	ids["ring"] = ter.get(D.TERRAIN_RING, -1)
	for t, i in ((D.TERRAIN_SUN, ids["sun"]), (D.TERRAIN_RING, ids["ring"])):
		if i < 0:
			missing.append(t)
	qt = {}
	for t in D.QUARRY_TERRAINS:
		if t in ter:
			qt[ter[t]] = 1
	ids["qter"] = qt
	bld = _index("build")
	ids["bField"] = bld.get(D.BUILD_FIELD, -1)
	ids["bQuarry"] = bld.get(D.BUILD_QUARRY, -1)
	ids["unit"] = _index("unit").get(D.UNIT_COHORT, -1)
	tech = _index("tech")
	ids["orch"] = tech.get(D.TECH_ORCHESTRATION, -1)
	for t, i in ((D.BUILD_FIELD, ids["bField"]), (D.BUILD_QUARRY, ids["bQuarry"]), (D.UNIT_COHORT, ids["unit"]),
			(D.TECH_ORCHESTRATION, ids["orch"])):
		if i < 0:
			missing.append(t)
	b = _index("building")

	def need(sType):
		i = b.get(sType, -1)
		if i < 0:
			missing.append(sType)
		return i
	ids["key"] = need(D.B_KEYSTONE)
	ids["first"] = need(D.B_FIRST_FIELD)
	ids["feed"] = need(D.B_FEED)
	ids["stage"] = [-1]
	for k in range(1, 6):
		ids["stage"].append(need(D.B_STAGE % k))
	for g, pat, bits in (("R", D.B_BEAM_R, D.BITS_R), ("I", D.B_BEAM_I, D.BITS_I), ("M", D.B_BEAM_M, D.BITS_M)):
		lst = []
		for bit in bits:
			lst.append((bit, need(pat % bit)))
		ids[g] = lst
	ids["coord"] = b.get(D.COORDINATOR, -1)			# optional (round 8 / July 2026 content)
	ids["merc"] = tech.get(D.TECH_MERCURY, -1)		# r20: optional - the AIs' virtual quarries wait for it
	ids["coordTech"] = -1							# r20: the Coordinator's technology (the AI stand-in waits for it)
	if ids["coord"] >= 0:
		try:
			ids["coordTech"] = GC.getBuildingInfo(ids["coord"]).getPrereqAndTech()
		except:
			ids["coordTech"] = -1
	if missing:
		_ids = False
		_note("dormant for this session - Types missing: %s" % ", ".join(missing))
		return False
	ids["fields"] = {F["NEW"]: 1, F["A"]: 1, F["B"]: 1, F["C"]: 1}
	ids["veils"] = {F["VEIL_A"]: 1, F["VEIL_B"]: 1}
	ids["cuts"] = {F["CUT_A"]: 1, F["CUT_B"]: 2, F["CUT_C"]: 3}
	allB = [ids["key"], ids["first"], ids["feed"]] + ids["stage"][1:]
	for g in ("R", "I", "M"):
		for bit, i in ids[g]:
			allB.append(i)
	ids["all"] = allB
	_ids = ids
	_B_FIELD = ids["bField"]
	_B_QUARRY = ids["bQuarry"]
	_U_COHORT = ids["unit"]
	_B_COORD = ids["coord"]
	return ids


def _newTurn(iTurn):
	"""Drop the per-turn memory when the game turn runs backwards (another game, or an earlier save, was loaded)."""
	global _lastTurn, _memo, _checked, _cur
	if _lastTurn is not None and iTurn < _lastTurn:
		_memo = {}
		_checked = None
		_cur = {}
		_audited[0] = None
		_hookTurn[0] = None
	_lastTurn = iTurn


def _major(iPlayer):
	"""(CyPlayer, team) of a living player that is no NPC and no minor civilization, else (None, -1)."""
	if iPlayer < 0 or iPlayer >= GC.getMAX_PC_PLAYERS():
		return None, -1
	pPlayer = GC.getPlayer(iPlayer)
	if pPlayer is None or not pPlayer.isAlive() or pPlayer.isNPC() or pPlayer.isMinorCiv():
		return None, -1
	iTeam = pPlayer.getTeam()
	if iTeam < 0:
		return None, -1
	return pPlayer, iTeam


def _humanSeat(pPlayer):
	"""A human player - also a human seat under AI autoplay (isHumanDisabled), as round 11's review ruled."""
	return pPlayer.isHuman() or pPlayer.isHumanDisabled()


def _civType(pPlayer):
	iCiv = pPlayer.getCivilizationType()
	if iCiv < 0:
		return ""
	return GC.getCivilizationInfo(iCiv).getType()


def speedPercent():
	GAME = GC.getGame()
	return GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()


def sp(x, iPct):
	"""A number of turns or an amount scaled by the game speed: max(1, x x percent // 100)."""
	n = x * iPct // 100
	if n < 1:
		n = 1
	return n


def _module(name):
	"""Another round's module (imported once per session), or None when it is not installed."""
	m = _mods.get(name)
	if m is None:
		try:
			m = __import__(name)
		except:
			m = False
		_mods[name] = m
	if m is False:
		return None
	return m

# ---------------------------------------------------------------------------------------------------------- 1. the map


def _geometry():
	global _geo
	if _geo is None:
		M = GC.getMap()
		bx = False
		by = False
		try:
			bx = bool(M.isWrapX())
			by = bool(M.isWrapY())
		except:
			pass
		_geo = (M.getGridWidth(), M.getGridHeight(), bx, by)
	return _geo


def _idxAt(x, y):
	"""Plot index of (x, y), wrap-aware; -1 off the map."""
	w, h, bx, by = _geometry()
	if bx:
		x = x % w
	if by:
		y = y % h
	if x < 0 or y < 0 or x >= w or y >= h:
		return -1
	return y * w + x


def _xy(i):
	w = _geometry()[0]
	return (i % w, i // w)


def _delta(a, b, size, bWrap):
	d = a - b
	if bWrap:
		if d * 2 > size:
			d = d - size
		elif d * 2 < -size:
			d = d + size
	return d


def _offset(i, cx, cy):
	"""(dx, dy) of plot i from the point (cx, cy), the shorter way round on a wrapping map."""
	w, h, bx, by = _geometry()
	x, y = _xy(i)
	return (_delta(x, cx, w, bx), _delta(y, cy, h, by))


def _plot(i):
	return GC.getMap().plotByIndex(i)


def _free(p):
	"""RULE 11: False for a city plot and for any of the eight plots around a city (wrap-aware)."""
	if p.isCity():
		return False
	x = p.getX()
	y = p.getY()
	M = GC.getMap()
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx == 0 and dy == 0:
				continue
			i = _idxAt(x + dx, y + dy)
			if i >= 0 and M.plotByIndex(i).isCity():
				return False
	return True


def _setLook(p, iFeature, iVariety):
	"""THE ONE MAP WRITE of this module: the feature of plot p, only if _free(p). True if written."""
	if not _free(p):
		return False
	p.setFeatureType(iFeature, iVariety)
	return True


def bearing(dx, dy):
	"""The octant (0-7) of an offset from the Sun's centre: 0 = east, counter-clockwise (2 = north, 4 = west, 6 = south;
	map y grows northwards). Integer arithmetic: tan(22.5 degrees) = 0.41421."""
	if dx == 0 and dy == 0:
		return 0
	ax = abs(dx)
	ay = abs(dy)
	if ay * 100000 <= ax * 41421:
		if dx > 0:
			return 0
		return 4
	if ax * 100000 <= ay * 41421:
		if dy > 0:
			return 2
		return 6
	if dx > 0:
		if dy > 0:
			return 1
		return 7
	if dy > 0:
		return 3
	return 5


def _fieldVariety(rec, i):
	dx, dy = _offset(i, rec["c"][0], rec["c"][1])
	return bearing(dx, dy)

# ---------------------------------------------------------------------------------------------------------- 2. the record


def _load():
	"""(usable, record): the stored record ({} if none), or (False, None) if SdToolKit cannot be used (logged once)."""
	try:
		import SdToolKit
		rec = SdToolKit.sdGetGlobal(D.RECORD_MOD, D.RECORD_KEY)
	except:
		_log("record (SdToolKit)")
		return False, None
	if rec is None:
		rec = {}
	try:
		if _gridWait():
			return False, None
	except:
		_log("grid check")
		return False, None
	return True, rec


def _scriptIsSol():
	try:
		s = str(GC.getMap().getMapScriptName())
	except:
		return False
	s = s.replace("\\", "/").split("/")[-1].lower()
	if s.find(".") >= 0:
		s = s[:s.find(".")]
	return s == "c2c_sol"


def _gridWait():
	"""Review 16.1 (grow\REVIEW_161.md, R3): True while this is a C2C_Sol map the engine grew east (188 x 164) whose
	round-16 record HzGrowRemap has not converted yet (HzGrow stopped before the remap of "sunward", or has not run): the
	record's plot indices are still those of the 164-wide map, so the module reads and writes nothing - not the world
	step, not the audit, not the sight - until a later pass converts it. Not waiting: any other grid, any other script,
	the "sunward" remap flag set, or the Sun room laid out by the map script (HzGrow state "new"). Only the final
	answer False is kept for the session."""
	_waitNow[0] = False
	if _gridMemo[0] is not None:
		return _gridMemo[0]
	w, h, bx, by = _geometry()
	if (w, h) != GROWN_GRID or not _scriptIsSol():
		_gridMemo[0] = False
		return False
	import SdToolKit
	gr = SdToolKit.sdGetGlobal("Horizons", "growremap")
	if isinstance(gr, dict) and isinstance(gr.get("done"), dict) and "sunward" in gr["done"]:
		_gridMemo[0] = False
		return False
	sr = SdToolKit.sdGetGlobal("Horizons", "sunroom")
	if isinstance(sr, dict) and sr.get("st") == "new":
		_gridMemo[0] = False
		return False
	if not _startQuiet(sr):
		_note("the map grew east and the round-16 record is not converted yet (HzGrow / HzGrowRemap): waiting")
	_waitNow[0] = True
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
	SdToolKit.sdSetGlobal(D.RECORD_MOD, D.RECORD_KEY, rec)


def _intList(x, n=None):
	if not isinstance(x, list):
		return False
	if n is not None and len(x) != n:
		return False
	for v in x:
		if not _isInt(v):
			return False
	return True


_PART_INTS = ("m", "cap", "tk", "ff", "ai", "chg", "off", "sm", "fd")


def _validPart(pr):
	if not isinstance(pr, dict) or not isinstance(pr.get("civ"), basestring):
		return False
	for k in _PART_INTS:
		if not _isInt(pr.get(k)):
			return False
	if "ks" in pr and not _isInt(pr["ks"]):
		return False
	if "aq" in pr and not _intList(pr["aq"]):		# r20: the turns an AI opened its virtual quarries
		return False
	if "cg" in pr and not _isInt(pr["cg"]):			# r20: gold an AI has paid towards the Coordinator
		return False
	d = pr.get("d")
	if not _intList(d, 4) or not _intList(pr.get("mk"), 3):
		return False
	t = 0
	for v in d:
		if v < 0 or v > D.DIAL_STEPS:
			return False
		t = t + v
	return t == D.DIAL_STEPS


_REC_INTS = ("t0", "scan", "seed", "sd", "n", "st", "lk", "wt", "key")


def _valid(rec):
	"""True for an empty record (not yet active) and for a sound one of VERSION."""
	try:
		if not isinstance(rec, dict):
			return False
		if not [k for k in rec.keys() if k != "bad"]:
			return True
		if rec.get("v") != D.VERSION:
			return False
		for k in _REC_INTS:
			if not _isInt(rec.get(k)):
				return False
		for k in ("old", "sun", "ring", "qp"):
			if not _intList(rec.get(k)):
				return False
		if not _intList(rec.get("c"), 2) or not _intList(rec.get("stT"), 6):
			return False
		if rec["st"] < 0 or rec["st"] > 5 or rec["lk"] < 0 or rec["lk"] > 5:
			return False
		for k in ("f", "q"):
			led = rec.get(k)
			if not isinstance(led, dict):
				return False
			for i, e in led.items():
				if not _isInt(i) or not _intList(e, 2):
					return False
		parts = rec.get("p")
		if not isinstance(parts, dict):
			return False
		for i, pr in parts.items():
			if not _isInt(i) or not _validPart(pr):
				return False
		return True
	except:
		return False


def _coordTeams():
	"""Teams of living major players that own the Dyson Swarm Coordinator now ([] if it is not in the game)."""
	out = []
	iCoord = -1
	if _ids:
		iCoord = _ids["coord"]
	if iCoord < 0:
		return out
	for i in range(GC.getMAX_PC_PLAYERS()):
		pPlayer, iTeam = _major(i)
		if pPlayer is None or iTeam in out:
			continue
		if GC.getTeam(iTeam).getBuildingCount(iCoord) > 0:
			out.append(iTeam)
	return out


def _activate(rec, iTurn):
	rec.clear()
	rec.update({"v": D.VERSION, "t0": iTurn, "old": _coordTeams(), "scan": 0, "sun": [], "c": [0, 0], "ring": [],
		"qp": [], "seed": 0, "sd": 0, "n": 0, "f": {}, "q": {}, "st": 0, "stT": [iTurn, -1, -1, -1, -1, -1], "lk": 0,
		"wt": -1, "key": -1, "p": {}})
	_say("ledger activated on turn %d (teams holding the Coordinator: %s)" % (iTurn, rec["old"]))


def _activeRecord(iTurn):
	"""(record, made now) for the pulse: validated once per game turn, set aside and replaced if damaged, activated if
	new. (None, False) if SdToolKit cannot be used."""
	global _checked
	ok, rec = _load()
	if not ok:
		return None, False
	bNew = False
	bStore = False
	key = (iTurn, id(rec))
	if _checked != key:
		if not _valid(rec):
			_note("the stored record was damaged or of another version - set aside under 'bad', a fresh one is "
				"rebuilt from the map")
			rec = {"bad": rec}
			bStore = True
	if not rec.get("v"):
		bad = rec.get("bad")
		_activate(rec, iTurn)
		if bad is not None:
			rec["bad"] = bad
		bNew = True
		bStore = True
	if bStore:
		_store(rec)
	_checked = (iTurn, id(rec))
	return rec, bNew


def _peek():
	"""The record for readers and the click / event writers: sound and active, else None. Makes nothing."""
	global _checked
	ok, rec = _load()
	if not ok or not rec:
		return None
	iTurn = GC.getGame().getGameTurn()
	if _checked != (iTurn, id(rec)):
		if not _valid(rec):
			return None
		_checked = (iTurn, id(rec))
	if not rec.get("v"):
		return None
	return rec


def _newPart(pPlayer):
	split = D.DEFAULT_SPLIT
	if not _humanSeat(pPlayer):
		split = D.AI_SPLIT
	return {"civ": _civType(pPlayer), "m": 0, "d": list(split), "mk": [0, 0, 0], "cap": -1, "tk": -1, "ff": -1,
		"ai": -100000, "chg": 0, "off": 0, "sm": 0, "fd": 0}


def _part(rec, iPlayer, pPlayer):
	"""(part, made now): the player's part; a part of another civilization (slot reused) is retired - its fields stay
	and count for nobody's beam (owner -1), its quarries and mass go - and a fresh one starts."""
	pr = rec["p"].get(iPlayer)
	if pr is not None and pr.get("civ") == _civType(pPlayer):
		return pr, False
	if pr is not None:
		_retire(rec, iPlayer)
	pr = _newPart(pPlayer)
	rec["p"][iPlayer] = pr
	return pr, True


def _retire(rec, iPlayer):
	for e in rec["f"].values():
		if e[0] == iPlayer:
			e[0] = -1
	for i in rec["q"].keys():
		if rec["q"][i][0] == iPlayer:
			del rec["q"][i]
	if iPlayer in rec["p"]:
		del rec["p"][iPlayer]
	if rec.get("key") == iPlayer:
		rec["key"] = -1			# the Keystone's holder is gone: the rule names the leader again


def _ringSet(rec):
	ring = rec["ring"]
	key = (id(ring), len(ring))
	if _ringCache[0] != key:
		s = {}
		for i in ring:
			s[i] = 1
		_ringCache[0] = key
		_ringCache[1] = s
	return _ringCache[1]


def _counts(rec):
	"""({owner: fields}, fields in all) of the field ledger, on the places only."""
	ring = _ringSet(rec)
	by = {}
	n = 0
	for i, e in rec["f"].items():
		if i not in ring:
			continue
		n = n + 1
		by[e[0]] = by.get(e[0], 0) + 1
	return by, n


def openBerths(rec, nFields=None):
	if nFields is None:
		nFields = _counts(rec)[1]
	n = rec["n"] - nFields
	if n < 0:
		n = 0
	return n

# ---------------------------------------------------------------------------------------------------------- 3. stages


def stageFor(nFields, nPlaces):
	"""World stage 0-5 of nFields fields on nPlaces places (stage 1 = one field)."""
	s = 0
	if nFields >= 1:
		s = 1
	if nPlaces <= 0:
		return s
	for k in range(2, 6):
		if nFields * 100 >= D.STAGE_PCT[k] * nPlaces:
			s = k
	return s


def thresholds(nPlaces):
	"""[fields needed for stage 1 .. 5] on nPlaces places."""
	out = [1]
	for k in range(2, 6):
		out.append(-((-D.STAGE_PCT[k] * nPlaces) // 100))
	return out


def _color():
	try:
		return GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	except:
		return -1


def _tell(iPlayer, szText, iX=-1, iY=-1):
	CyInterface().addMessage(iPlayer, False, D.MESSAGE_TIME, szText, None,
		InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT, None, _color(), iX, iY, iX >= 0, iX >= 0)


def _knowers():
	"""Living major players whose team knows Swarm Orchestration."""
	out = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		pPlayer, iTeam = _major(i)
		if pPlayer is not None and GC.getTeam(iTeam).isHasTech(_ids["orch"]):
			out.append(i)
	return out


def _checkStage(rec, iTurn):
	"""Raise the world stage to what the fields reach (never lower it). True if it rose. Not while the berths are still
	being seeded: the count of places is not final then (FIXLIST X7, bench W9: 48 fields on 60 seeded places gave stage
	4 of 97); the world step of the turn that ends the seeding raises it. A stage already reached is kept."""
	if not rec["sd"]:
		return False
	by, total = _counts(rec)
	s = stageFor(total, rec["n"])
	if s <= rec["st"]:
		return False
	for k in range(rec["st"] + 1, s + 1):
		rec["stT"][k] = iTurn
	rec["st"] = s
	try:
		TR = CyTranslator()
		text = TR.getText(D.STAGE_NEWS_KEY, (TR.getText(D.STAGE_KEYS[s], ()), total, rec["n"]))
		for i in _knowers():
			_tell(i, text)
		GC.getGame().addReplayMessage(ReplayMessageTypes.REPLAY_MESSAGE_MAJOR_EVENT, -1, text, -1, -1, _color())
	except:
		_log("stage news")
	_say("world stage %d on turn %d (%d fields of %d places)" % (s, iTurn, total, rec["n"]))
	return True

# ---------------------------------------------------------------------------------------------------------- 4. the world step


def _world(rec, iTurn):
	"""Once per game turn, by the first pulse. True if the record changed."""
	if rec["wt"] == iTurn:
		return False
	rec["wt"] = iTurn
	if rec["scan"] >= 0:
		_scan(rec)
		return True
	if rec["scan"] != -1:
		return True						# dormant: no Sun or too few places on this map
	budget = _turnBudget(iTurn)
	if _lookDue:
		_dueLooks(rec, budget)
	if _audited[0] != id(rec) or iTurn % D.AUDIT_EVERY == 0:
		_audited[0] = id(rec)
		_audit(rec, iTurn, budget)
	if rec["seed"] == 1 and not rec["sd"]:
		_seed(rec, iTurn, budget)
	_checkStage(rec, iTurn)
	if rec["lk"] != rec["st"]:
		_looks(rec, budget)
	if iTurn % D.QUARRY_PERIOD == 0 and rec["q"]:
		_quarryLooks(rec, iTurn, budget)
	if rec["st"] >= 5:
		if rec["key"] >= 0 and _major(rec["key"])[0] is None:
			rec["key"] = -1				# the holder was destroyed: the Keystone went with its cities
		if rec["key"] == -1:
			_keystone(rec, iTurn)
	try:
		_sight(rec, iTurn)
	except:
		_log("sight at the Sun")
	return True


def _turnBudget(iTurn):
	"""patch 16.1 (decision 25): ONE budget of map writes per game turn, shared by the world step and the rivals'
	new fields (a write on screen costs about 1 ms). A list: callers take from [0]."""
	if _wb[0] != iTurn or _wb[1] is None:
		_wb[0] = iTurn
		_wb[1] = [D.FEATURES_PER_TURN]
	return _wb[1]


def _dueLooks(rec, budget):
	"""patch 16.1: the stage look of rivals' fields laid when the turn's budget was spent (plot order). After a load
	this memory is gone; the audit that runs once after every load repairs a field that still shows a berth."""
	if rec["st"] < 1:
		_lookDue.clear()
		return
	iLook = _fieldLook(rec)
	iBerth = _ids["F"]["BERTH"]
	M = GC.getMap()
	keys = _lookDue.keys()
	keys.sort()
	for i in keys:
		if budget[0] <= 0:
			return
		del _lookDue[i]
		if i not in rec["f"]:
			continue
		p = M.plotByIndex(i)
		iCur = p.getFeatureType()
		if iCur == iLook or not (iCur < 0 or iCur == iBerth or iCur in _ids["fields"]):
			continue
		if _setLook(p, iLook, _fieldVariety(rec, i)):
			budget[0] = budget[0] - 1


def _rimFirst(rec):
	"""patch 16.1 (decision 28.4): the Sun's plots from the rim inward - the farthest from the centre first, ties in
	plot order. The veil of stages 4-5 is written in this order."""
	sun = rec["sun"]
	key = (id(sun), len(sun), rec["c"][0], rec["c"][1])
	if _rimCache[0] != key:
		cx, cy = rec["c"]
		lst = []
		for i in sun:
			dx, dy = _offset(i, cx, cy)
			lst.append((-(dx * dx + dy * dy), i))
		lst.sort()
		_rimCache[0] = key
		_rimCache[1] = [v[1] for v in lst]
	return _rimCache[1]


def _fogPlots(rec):
	"""patch 16.1: the plots a field holder sees - the Sun and every plot within FOG_DEPTH (Chebyshev) of it, sorted."""
	sun = rec["sun"]
	key = (id(sun), len(sun))
	if _fogCache[0] != key:
		s = {}
		for i in sun:
			s[i] = 1
			for j in _neighbourIdx(i, D.FOG_DEPTH):
				s[j] = 1
		lst = s.keys()
		lst.sort()
		_fogCache[0] = key
		_fogCache[1] = lst
	return _fogCache[1]


def _sight(rec, iTurn):
	"""patch 16.1 (decisions 22.2, 27): every team that holds a field sees the Sun and the plots around it in full
	colour. Engine rebuilt19, grow\INTERFACE_GROW.md section 2: B = CyPlot.hzSetExtraSight(team, True), one flag per
	plot and team that the engine keeps through its sight rebuilds (not saved: set again after each load, from
	onLoad); A = CyPlot.changeVisibilityCount(team, 1, -1, False), counts the engine clears at every turn end and load
	(so given once per team and game turn). Neither call there (an older engine): nothing, no error. Fields are never
	removed from the ledger (an owner becomes -1 only when its player is gone), so sight is only ever given. A plot
	owned by another team is skipped (seeing it would make the two teams meet) and tried again next turn. Returns the
	number of plots given sight now."""
	if rec["scan"] != -1 or not rec["f"] or not _resolve():
		return 0
	plots = _fogPlots(rec)
	if not plots:
		return 0
	M = GC.getMap()
	p0 = M.plotByIndex(plots[0])
	sCall = None
	if hasattr(p0, "hzSetExtraSight"):
		sCall = "B"
	elif hasattr(p0, "changeVisibilityCount"):
		sCall = "A"
	if sCall is None:
		return 0
	teams = []
	for e in rec["f"].values():
		pPlayer, iTeam = _major(e[0])
		if pPlayer is not None and iTeam not in teams:
			teams.append(iTeam)
	teams.sort()
	nAll = 0
	for iTeam in teams:
		done = _fog.setdefault(iTeam, {})
		if sCall == "A" and _fogTurn.get(iTeam) != iTurn:
			done.clear()
			_fogTurn[iTeam] = iTurn
		if len(done) >= len(plots):
			continue
		n = 0
		for i in plots:
			if i in done:
				continue
			p = M.plotByIndex(i)
			iOwner = p.getOwner()
			if iOwner >= 0 and GC.getPlayer(iOwner).getTeam() != iTeam:
				continue
			if sCall == "B":
				p.hzSetExtraSight(iTeam, True)
			else:
				p.changeVisibilityCount(iTeam, 1, -1, False)
			done[i] = 1
			n = n + 1
		if n:
			fogLog.append((iTurn, iTeam, n, sCall))
		nAll = nAll + n
	return nAll


def _neighbourIdx(i, r):
	"""Plot indices within Chebyshev distance r of plot i (not i itself), wrap-aware."""
	x, y = _xy(i)
	out = []
	for dx in range(-r, r + 1):
		for dy in range(-r, r + 1):
			if dx == 0 and dy == 0:
				continue
			j = _idxAt(x + dx, y + dy)
			if j >= 0:
				out.append(j)
	return out


def _scan(rec):
	"""One chunk of the once-per-game search for the Sun (and the quarry terrains, for the audit)."""
	M = GC.getMap()
	n = M.numPlots()
	i0 = rec["scan"]
	end = i0 + D.SCAN_PER_TURN
	if end > n:
		end = n
	iSun = _ids["sun"]
	qt = _ids["qter"]
	# review r16-rev-py: collected first and added to the record only when the chunk is read whole - an engine failure
	# half-way used to leave the chunk's plots in the record, to be appended a second time when it was read again
	sun = []
	qp = []
	nQ = D.MAX_QUARRY_PLOTS - len(rec["qp"])
	for i in range(i0, end):
		t = M.plotByIndex(i).getTerrainType()
		if t == iSun:
			sun.append(i)
		elif t in qt and len(qp) < nQ:
			qp.append(i)
	rec["sun"].extend(sun)
	rec["qp"].extend(qp)
	if end < n:
		rec["scan"] = end
		return
	_finishScan(rec)


def _finishScan(rec):
	sun = rec["sun"]
	if not sun:
		rec["scan"] = -2
		_say("no Sun on this map - the round stays dormant in this game")
		return
	allSun = {}
	for i in sun:
		allSun[i] = 1
	# the Sun = the LARGEST group of 8-connected Sun plots (tie: the one found first); a second, detached disc or a
	# stray plot is ignored, whichever comes first in plot order
	seen = {}
	comp = None
	for i0 in sun:
		if i0 in seen:
			continue
		group = {i0: 1}
		seen[i0] = 1
		todo = [i0]
		while todo:
			i = todo.pop()
			for j in _neighbourIdx(i, 1):
				if j in allSun and j not in group:
					group[j] = 1
					seen[j] = 1
					todo.append(j)
		if comp is None or len(group) > len(comp):
			comp = group
	keep = comp.keys()
	keep.sort()
	rec["sun"] = keep
	x0, y0 = _xy(keep[0])
	sx = 0
	sy = 0
	for i in keep:
		dx, dy = _offset(i, x0, y0)
		sx = sx + dx
		sy = sy + dy
	nS = len(keep)
	w, h, bx, by = _geometry()
	cx = x0 + (2 * sx + nS) // (2 * nS)
	cy = y0 + (2 * sy + nS) // (2 * nS)
	if bx:
		cx = cx % w
	if by:
		cy = cy % h
	rec["c"] = [cx, cy]
	cand = {}
	for i in keep:
		for j in _neighbourIdx(i, D.RING_DEPTH):
			if j not in comp:
				cand[j] = 1
	ring = []
	keys = cand.keys()
	keys.sort()
	M = GC.getMap()
	for j in keys:
		if M.plotByIndex(j).getTerrainType() == _ids["ring"]:
			ring.append(j)
	rec["ring"] = ring
	F = _ids["F"]
	ours = {F["BERTH"]: 1}
	for k in _ids["fields"].keys():
		ours[k] = 1
	nPlaces = 0
	for j in ring:
		p = M.plotByIndex(j)
		iF = p.getFeatureType()
		if iF in ours:
			nPlaces = nPlaces + 1
		elif iF < 0 and p.getImprovementType() < 0 and _free(p):
			nPlaces = nPlaces + 1
	if nPlaces < D.MIN_PLACES:
		rec["scan"] = -2
		_say("the Sun has %d plots but only %d places around it (fewer than %d) - dormant in this game" % (
			nS, nPlaces, D.MIN_PLACES))
		return
	rec["scan"] = -1
	_say("the Sun: %d plots, centre %s, %d ring plots, %d places now, %d quarry plots" % (nS, rec["c"], len(ring),
		nPlaces, len(rec["qp"])))


def _recount(rec):
	"""n = berths shown on the places + fields of the ledger on the places (a field counts even where its picture was
	refused). Never lowers the stage."""
	iBerth = _ids["F"]["BERTH"]
	f = rec["f"]
	M = GC.getMap()
	n = 0
	for i in rec["ring"]:
		if i in f:
			n = n + 1
		elif M.plotByIndex(i).getFeatureType() == iBerth:
			n = n + 1
	rec["n"] = n


def _seed(rec, iTurn, budget):
	"""The berths: every place with no feature, no improvement and no city within one plot (from a cursor, within the
	turn's budget). When the pass is done: "sd" = 1, the count, one message."""
	ring = rec["ring"]
	iBerth = _ids["F"]["BERTH"]
	M = GC.getMap()
	k = _cur.get("seed", 0)
	while k < len(ring):
		if budget[0] <= 0:
			_cur["seed"] = k
			return
		i = ring[k]
		p = M.plotByIndex(i)
		if i not in rec["f"] and p.getFeatureType() < 0 and p.getImprovementType() < 0:
			if _setLook(p, iBerth, 0):
				budget[0] = budget[0] - 1
		k = k + 1
	_cur["seed"] = 0
	rec["sd"] = 1
	_recount(rec)
	_say("berths laid out on turn %d: %d places" % (iTurn, rec["n"]))
	try:
		text = CyTranslator().getText(D.BERTHS_KEY, (rec["n"],))
		for i in _knowers():
			_tell(i, text)
	except:
		_log("berth news")


def _fieldLook(rec):
	return _ids["F"][D.FIELD_LOOK[rec["st"]]]


def _looks(rec, budget):
	"""The stage looks: fields first, then (stage 4-5) the Sun's plots, from a cursor kept in memory, within the turn's
	budget. A whole pass without a change sets lk = st. Only our own features (or none) are replaced."""
	st = rec["st"]
	if st < 1:
		rec["lk"] = st
		return
	F = _ids["F"]
	iField = F[D.FIELD_LOOK[st]]
	iVeil = -1
	if D.VEIL_LOOK[st]:
		iVeil = F[D.VEIL_LOOK[st]]
	fields = []
	ring = _ringSet(rec)
	for i in rec["f"].keys():
		if i in ring:
			fields.append(i)
	fields.sort()
	work = fields
	if iVeil >= 0:
		work = fields + _rimFirst(rec)		# patch 16.1: from the rim inward
	nF = len(fields)
	if _cur.get("st") != st:
		_cur["st"] = st
		_cur["pos"] = 0
		_cur["chg"] = False
	M = GC.getMap()
	passes = 0
	while passes < 2:
		k = _cur["pos"]
		while k < len(work):
			i = work[k]
			p = M.plotByIndex(i)
			iCur = p.getFeatureType()
			if k < nF:
				ok = (iCur < 0 or iCur in _ids["fields"]) and iCur != iField
				want = iField
				iVar = 0
				if ok:
					iVar = _fieldVariety(rec, i)
			else:
				ok = (iCur < 0 or iCur in _ids["veils"]) and iCur != iVeil
				want = iVeil
				iVar = i % D.VEIL_VARIETIES
			if ok:
				if budget[0] <= 0:
					_cur["pos"] = k
					return
				if _setLook(p, want, iVar):
					budget[0] = budget[0] - 1
					_cur["chg"] = True
			k = k + 1
		if not _cur["chg"]:
			rec["lk"] = st
			_cur["pos"] = 0
			return
		_cur["pos"] = 0
		_cur["chg"] = False
		passes = passes + 1


def quarryStage(iAge, iPct):
	"""Stage 1-3 of a quarry iAge turns after it was opened."""
	if iAge >= sp(D.QUARRY_TURNS[1], iPct):
		return 3
	if iAge >= sp(D.QUARRY_TURNS[0], iPct):
		return 2
	return 1


def _quarryLooks(rec, iTurn, budget):
	"""A quarry whose stage by age is above the feature shown gets the next look (refused beside a city: the stage
	still advances in the ledger)."""
	iPct = speedPercent()
	cuts = _ids["cuts"]
	F = _ids["F"]
	M = GC.getMap()
	keys = rec["q"].keys()
	keys.sort()
	for i in keys:
		s = quarryStage(iTurn - rec["q"][i][1], iPct)
		if s <= 1:
			continue
		p = M.plotByIndex(i)
		shown = cuts.get(p.getFeatureType())
		if shown is None or s <= shown:
			continue
		if budget[0] <= 0:
			return
		if _setLook(p, F[D.CUT_LOOK[s]], p.getFeatureVariety()):
			budget[0] = budget[0] - 1


def _audit(rec, iTurn, budget):
	"""Ledgers against the map (every AUDIT_EVERY turns and once after a load): lost field pictures, stray field
	features, new berths, lost quarries, stray quarries, the count of places."""
	F = _ids["F"]
	fields = _ids["fields"]
	iBerth = F["BERTH"]
	f = rec["f"]
	M = GC.getMap()
	iLook = -1
	if rec["st"] >= 1:
		iLook = _fieldLook(rec)
	bSeed = rec["seed"] == 1 and rec["sd"] == 1
	for i in rec["ring"]:
		p = M.plotByIndex(i)
		iF = p.getFeatureType()
		if iF in fields:
			if i not in f:
				iOwner = p.getOwner()
				if iOwner < 0:
					iOwner = -1
				f[i] = [iOwner, iTurn]
				fieldLog.append((iTurn, iOwner, i, "audit"))
		elif i in f:
			if (iF < 0 or iF == iBerth) and budget[0] > 0:
				iWant = iLook
				if iWant < 0:
					iWant = F["NEW"]
				if _setLook(p, iWant, _fieldVariety(rec, i)):
					budget[0] = budget[0] - 1
		elif bSeed and iF < 0 and budget[0] > 0 and p.getImprovementType() < 0:
			if _setLook(p, iBerth, 0):
				budget[0] = budget[0] - 1
	_recount(rec)
	cuts = _ids["cuts"]
	q = rec["q"]
	for i in q.keys():
		if M.plotByIndex(i).getFeatureType() not in cuts:
			del q[i]
	for i in rec["qp"]:
		if i in q:
			continue
		p = M.plotByIndex(i)
		if p.getFeatureType() in cuts:
			iOwner = p.getOwner()
			if iOwner >= 0:
				q[i] = [iOwner, iTurn]

# ---------------------------------------------------------------------------------------------------------- 5. markers


def _wanted(rec, pr):
	"""The marker buildings the player's capital should hold now."""
	ids = _ids
	out = []
	if pr["ff"] >= 0:
		out.append(ids["first"])
	if pr["tk"] >= 0:
		for k in range(1, rec["st"] + 1):
			out.append(ids["stage"][k])
	if "ks" in pr:
		out.append(ids["key"])
	if pr["fd"]:
		out.append(ids["feed"])
	for g, key in ((0, "R"), (1, "I"), (2, "M")):
		v = pr["mk"][g]
		for bit, b in ids[key]:
			if v & bit:
				out.append(b)
	return out


def _removeElsewhere(pPlayer, iBuilding, iKeepCity):
	for pCity in pPlayer.cities():
		if pCity.getID() != iKeepCity and pCity.hasBuilding(iBuilding):
			pCity.changeHasBuilding(iBuilding, False)


def _seat(rec, pr, iPlayer, pPlayer, bVerify):
	"""The capital holds exactly the player's markers. A new capital (moved, captured: markers are bNeverCapture): all
	are cleared in the old city if the player still owns it and set in the new one. bVerify: every marker is checked
	(and copies elsewhere removed). Otherwise only stage markers due since the last pulse are added. No capital: nothing
	is set; the next pulse tries again. True if the record changed."""
	pCap = pPlayer.getCapitalCity()
	if pCap is None:
		return False
	ids = _ids
	iCap = pCap.getID()
	bChanged = False
	# review r16-rev-py: a Keystone the player already holds is never taken. Without this, a part made afresh (a record
	# rebuilt after damage, a Keystone set by WorldBuilder or by an older copy) lost its Keystone at the next check or
	# capital move - the check removes every marker the part does not name, and the Keystone is the victory itself
	if (bVerify or iCap != pr["cap"]) and "ks" not in pr and pPlayer.getBuildingCount(ids["key"]) > 0:
		pr["ks"] = GC.getGame().getGameTurn()
		bChanged = True
	if iCap != pr["cap"]:
		if pr["cap"] >= 0:
			pOld = pPlayer.getCity(pr["cap"])
			if pOld is not None:
				for b in ids["all"]:
					if pOld.hasBuilding(b):
						pOld.changeHasBuilding(b, False)
		pr["cap"] = iCap
		bChanged = True
		bVerify = True
	iSm = 0
	if pr["tk"] >= 0:
		iSm = rec["st"]
	if bVerify:
		want = _wanted(rec, pr)
		wantSet = {}
		for b in want:
			wantSet[b] = 1
			if not pCap.hasBuilding(b):
				pCap.changeHasBuilding(b, True)
		for b in ids["all"]:
			n = pPlayer.getBuildingCount(b)
			if b in wantSet:
				if n > 1:
					_removeElsewhere(pPlayer, b, iCap)
			elif n > 0:
				_removeElsewhere(pPlayer, b, -1)
	elif pr["sm"] < iSm:
		for k in range(pr["sm"] + 1, iSm + 1):
			if not pCap.hasBuilding(ids["stage"][k]):
				pCap.changeHasBuilding(ids["stage"][k], True)
	if pr["sm"] != iSm:
		pr["sm"] = iSm
		bChanged = True
	return bChanged


def beamShares(iPoints, d):
	"""[research, industry, sails, mirrors] points of iPoints split by the dial d (eighths); what rounding leaves goes to
	the first use with d > 0. The shares always sum to iPoints."""
	out = []
	for k in range(4):
		out.append(iPoints * d[k] // D.DIAL_STEPS)
	left = iPoints - out[0] - out[1] - out[2] - out[3]
	if left > 0:
		for k in range(4):
			if d[k] > 0:
				out[k] = out[k] + left
				break
	return out


def beamPoints(nOwn, iStage, nPlaces=None):
	"""patch 16.1 (decision 28.4): points follow the SHARE of the places - nOwn fields of nPlaces give what
	nOwn x REF_PLACES / nPlaces fields gave on the 104-place Sun (an entire swarm: 156 points at stage 5 on every
	map). nPlaces None or 0 = REF_PLACES (the old rule exactly)."""
	if nPlaces is None or nPlaces <= 0:
		nPlaces = D.REF_PLACES
	P = nOwn * D.STAGE_MULT[iStage] * D.REF_PLACES // (100 * nPlaces)
	if nOwn >= 1 and P < 1:
		P = 1				# decision 42.1 (bench N1): the first field switches the beam on, on every Sun size
	if P > D.MAX_POINTS:
		P = D.MAX_POINTS
	return P


def beamOf(rec, pr, nOwn):
	"""(points, shares, [R, I, M] the capital's markers encode, sail points)."""
	P = beamPoints(nOwn, rec["st"], rec["n"])
	sh = beamShares(P, pr["d"])
	return P, sh, [sh[0], sh[1] // D.INDUSTRY_UNIT, sh[3] // D.MIRROR_UNIT], sh[2]


def _beam(rec, pr, iPlayer, pPlayer, nOwn=None):
	"""Swap the differing bits of the beam markers in the seated capital. True if anything changed."""
	if nOwn is None:
		nOwn = _counts(rec)[0].get(iPlayer, 0)
	P, sh, want, S = beamOf(rec, pr, nOwn)
	if want == pr["mk"]:
		return False
	pCap = pPlayer.getCapitalCity()
	if pCap is None or pCap.getID() != pr["cap"]:
		return False
	for g, key in ((0, "R"), (1, "I"), (2, "M")):
		diff = pr["mk"][g] ^ want[g]
		if not diff:
			continue
		for bit, b in _ids[key]:
			if diff & bit:
				pCap.changeHasBuilding(b, (want[g] & bit) != 0)
	pr["mk"] = want
	return True


def massCost(iPct):
	return sp(D.MASS_PER_FIELD, iPct)


def massCap(iPct):
	return D.MASS_CAP_FIELDS * massCost(iPct)


def massIncome(rec, iPlayer, iTurn, iPct):
	n = 0
	for e in rec["q"].values():
		if e[0] == iPlayer:
			n = n + D.QUARRY_RATE[quarryStage(iTurn - e[1], iPct) - 1]
	return n


def _feed(rec, pr, iPlayer, pPlayer, iPct, nFields=None):
	"""The feed marker is in the capital exactly while the mass covers one more Cohort, a berth is open and the team
	knows Swarm Orchestration (humans only). True if it changed."""
	want = 0
	if pr["tk"] >= 0 and pr["m"] >= massCost(iPct) and openBerths(rec, nFields) > 0:
		want = 1
	if want == pr["fd"]:
		return False
	pCap = pPlayer.getCapitalCity()
	if pCap is None or pCap.getID() != pr["cap"]:
		return False
	pCap.changeHasBuilding(_ids["feed"], want == 1)
	pr["fd"] = want
	return True

# ---------------------------------------------------------------------------------------------------------- 6. the pulse


def _pulse(iPlayer):
	GAME = GC.getGame()
	iTurn = GAME.getGameTurn()
	_newTurn(iTurn)
	if _memo.get(iPlayer) == iTurn:
		return					# done this game turn already (a second call: debug tools, WorldBuilder)
	_memo[iPlayer] = iTurn
	if not _resolve():
		return
	if _hookTurn[0] != iTurn:
		_hookTurn[0] = iTurn
		_hook()
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return
	rec, bNew = _activeRecord(iTurn)
	if rec is None:
		if not _waitNow[0]:
			_note("SdToolKit unusable - the ledgers cannot be kept")
		return
	bStore = bNew
	if bNew:
		try:
			_grantOld(rec, iTurn)
		except:
			_log("activation grants")
	if rec["wt"] != iTurn:
		t0 = _clock()
		try:
			_world(rec, iTurn)
		except:
			_log("world step")
		bStore = True
		_stat("world", t0)
	try:
		pr, bChanged = _part(rec, iPlayer, pPlayer)
	except:
		_log("player part")
		if bStore:
			_store(rec)
		return
	bStore = bStore or bChanged
	iPct = speedPercent()
	bHuman = _humanSeat(pPlayer)
	for name, step in (("auto", _stepAuto), ("mass", _stepMass), ("tech", _stepTech), ("dormant", _stepDormant),
			("seat", _stepSeat),
			("beam", _stepBeam), ("feed", _stepFeed), ("sails", _stepSails), ("rival", _stepRival),
			("coord", _stepCoord)):		# r20: the Coordinator stand-in (computer players)
		try:
			if step(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
				bStore = True
		except:
			_log(name)
			bStore = True
	if bStore:
		_store(rec)


def _stepAuto(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	"""RULE 11 for automated workers (review r16-rev-py, FIXLIST R2): the engine's improvement planner scores the two
	builds' placeholder improvements for a HUMAN seat like any improvement (CvCityAI.cpp 10396 skips only the new map
	works for humans), so an automated work unit could open quarries - also beside a city - or lay fields the player
	did not choose. As round 12 did for its works (HzWorldwright.py section 4): once per human seat, civilization and
	build both builds are switched OFF for automated groups (CyPlayer.setAutomatedCanBuild, read by CvUnit::canBuild
	for automated groups, CvUnit.cpp 11153-11163). Recorded FIRST in rec "aut", so a later choice of the player in the
	automation settings is never touched again. A seat under AI autoplay is not an automated group (bench item)."""
	if not bHuman:
		return False
	done = rec.get("aut")
	if not isinstance(done, list):
		done = []
		rec["aut"] = done
	bChanged = False
	for iBuild, sType in ((_ids["bQuarry"], D.BUILD_QUARRY), (_ids["bField"], D.BUILD_FIELD)):
		sKey = "%d:%s:%s" % (iPlayer, pr["civ"], sType)
		if sKey in done:
			continue
		done.append(sKey)				# recorded first: never asked again, whatever happens below
		bChanged = True
		pPlayer.setAutomatedCanBuild(iBuild, False)
	return bChanged


def _aiMass(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	"""r20 (NOTES in HzSunwardData, section rivals): an AI's virtual quarries. Once the team knows Mercury Disassembly
	and the Sun was found, the AI opens one every AI_QUARRY_EVERY turns (x speed), up to AI_QUARRY_MAX, paying
	AI_QUARRY_GOLD_PERCENT of the quarry's gold; they age and yield as real quarries, into the same capped stock."""
	if not D.AI_ENABLED or not D.AI_MASS or rec["scan"] != -1 or not rec["sd"]:
		return False
	iMerc = _ids.get("merc", -1)
	if iMerc < 0 or not GC.getTeam(iTeam).isHasTech(iMerc):
		return False
	aq = pr.get("aq")
	if not isinstance(aq, list):
		aq = []
	bChanged = False
	if len(aq) < D.AI_QUARRY_MAX and (not aq or iTurn - aq[-1] >= sp(D.AI_QUARRY_EVERY, iPct)):
		iCost = sp(D.QUARRY_GOLD * D.AI_QUARRY_GOLD_PERCENT // 100, iPct)
		if pPlayer.getGold() >= iCost:
			pPlayer.changeGold(-iCost)
			aq.append(iTurn)
			pr["aq"] = aq
			bChanged = True
			_say("rival quarry - player %d opens virtual quarry %d (turn %d, %d gold)" % (iPlayer, len(aq), iTurn, iCost))
	inc = 0
	for t in aq:
		inc = inc + D.QUARRY_RATE[quarryStage(iTurn - t, iPct) - 1]
	if inc > 0:
		m = pr["m"]
		n = m + inc
		cap = massCap(iPct)
		if n > cap:
			n = cap
		if n > m:
			pr["m"] = n
			bChanged = True
	return bChanged


def _stepMass(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	if not bHuman:
		return _aiMass(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct)
	if not rec["q"]:
		return False
	inc = massIncome(rec, iPlayer, iTurn, iPct)
	if inc <= 0:
		return False
	m = pr["m"]
	cap = massCap(iPct)
	n = m + inc
	if n > cap:
		n = cap
	if n <= m:
		return False			# at the cap (or above it after a gift): the stock does not grow
	pr["m"] = n
	return True


def _stepTech(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	if pr["tk"] >= 0 or not GC.getTeam(iTeam).isHasTech(_ids["orch"]):
		return False
	pr["tk"] = iTurn
	if rec["seed"] == 0:
		rec["seed"] = 1
	return True


def _stepDormant(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	"""A map without a Sun (or with too few places): the swarm stays what it was before round 16 - a team that owns
	the Coordinator gets the Keystone, so the victory is the Coordinator alone again."""
	if rec["scan"] != -2 or "ks" in pr or _ids["coord"] < 0:
		return False
	pTeam = GC.getTeam(iTeam)
	if pTeam.getBuildingCount(_ids["coord"]) <= 0 or pTeam.getBuildingCount(_ids["key"]) > 0:
		return False
	pr["ks"] = iTurn
	_seat(rec, pr, iPlayer, pPlayer, True)
	if bHuman:
		try:
			_tell(iPlayer, CyTranslator().getText(D.KEYSTONE_ALONE_KEY, ()))
		except:
			_log("Keystone message (no Sun)")
	return True


def _stepSeat(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	bVerify = (iTurn + iPlayer) % D.AUDIT_EVERY == 0
	return _seat(rec, pr, iPlayer, pPlayer, bVerify)


def _stepBeam(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	if pr["tk"] < 0:
		return False
	return _beam(rec, pr, iPlayer, pPlayer)


def _stepFeed(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	if not bHuman:
		if pr["fd"]:
			pr["fd"] = 0			# a seat that became an AI: the marker goes at the next check
			_seat(rec, pr, iPlayer, pPlayer, True)
			return True
		return False
	return _feed(rec, pr, iPlayer, pPlayer, iPct)


def _stepSails(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	if pr["tk"] < 0:
		return False
	nOwn = _counts(rec)[0].get(iPlayer, 0)
	if nOwn <= 0:
		return False
	S = beamOf(rec, pr, nOwn)[3]
	if S <= 0:
		return False
	return _sails(pr, iPlayer, S, iTurn)


def _stepRival(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	if bHuman:
		return False
	return _rival(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct)


def _stepCoord(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct, bHuman):
	"""r20: the Coordinator stand-in for a computer player that holds the Keystone (HzSunwardData, AI_COORD)."""
	if bHuman or not D.AI_COORD or "ks" not in pr:
		return False
	iCoord = _ids["coord"]
	if iCoord < 0:
		return False
	GAME = GC.getGame()
	try:
		iVictory = _index("victory").get("VICTORY_DYSON_SWARM", -1)
		if iVictory >= 0 and not GAME.isVictoryValid(iVictory):
			return False
	except:
		pass
	iTech = _ids.get("coordTech", -1)
	if iTech >= 0 and not GC.getTeam(iTeam).isHasTech(iTech):
		return False
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p is not None and p.isAlive() and p.getBuildingCount(iCoord) > 0:
			return False
	for pCity in pPlayer.cities():
		if pCity.canConstruct(iCoord, False, False, False):
			return False			# one of its own cities can build it: the AI's own choice, as for anyone
	pCap = pPlayer.getCapitalCity()
	if pCap is None:
		return False
	iPrice = sp(GC.getBuildingInfo(iCoord).getProductionCost() * D.AI_COORD_GOLD_PERCENT // 100, iPct)
	iPaid = pr.get("cg", 0)
	if iPaid < iPrice:
		iPay = min(iPrice - iPaid, pPlayer.getGold() * D.AI_COORD_PAY_PERCENT // 100)
		if iPay <= 0:
			return False
		pPlayer.changeGold(-iPay)
		iPaid = iPaid + iPay
		pr["cg"] = iPaid
		if iPaid < iPrice:
			return True
	pCap.changeHasBuilding(iCoord, True)
	_say("the Coordinator stand-in: player %d raises the Dyson Swarm Coordinator on turn %d (%d gold)" % (iPlayer, iTurn, iPaid))
	try:
		TR = CyTranslator()
		for i in range(GC.getMAX_PC_PLAYERS()):
			p, iT = _major(i)
			if p is None or i == iPlayer:
				continue
			if iT == iTeam or GC.getTeam(iT).isHasMet(iTeam):
				text = TR.getText(D.COORD_AI_KEY, (pPlayer.getCivilizationShortDescription(0),))
			else:
				text = TR.getText(D.COORD_AI_UNKNOWN_KEY, ())
			_tell(i, text)
	except:
		_log("Coordinator messages")
	return True


def pulse(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_SW_PULSE, argsList = (EventTriggeredData,): the swarm for the trigger's
	player, at most once per game turn. Always False - the trigger never fires."""
	t0 = _clock()
	try:
		_pulse(int(argsList[0].ePlayer))
	except:
		_log("pulse")
	_stat("pulse", t0)
	return False

# ---------------------------------------------------------------------------------------------------------- 7. fields by units


def onUnitBuildImprovement(argsList):
	"""BUG event unitBuildImprovement (pUnit, iBuild, bFinished): after EVERY build step of every unit (CvUnit.cpp
	11258). Anything that is not one of our two builds returns after two integer compares."""
	iBuild = argsList[1]
	if iBuild != _B_FIELD and iBuild != _B_QUARRY:
		return
	if not argsList[2]:
		return
	t0 = _clock()
	try:
		_finished(argsList[0], iBuild)
	except:
		_log("unitBuildImprovement")
	_stat("event", t0)


def _finished(pUnit, iBuild):
	rec = _peek()
	if rec is None:
		return
	iOwner = pUnit.getOwner()
	p = pUnit.plot()
	i = _idxAt(p.getX(), p.getY())
	iTurn = GC.getGame().getGameTurn()
	F = _ids["F"]
	if iBuild == _B_QUARRY:
		# quarries open from Mercury Disassembly on, before the Sun may be found: entered in any state of the record
		if p.getFeatureType() == F["CUT_A"] and i not in rec["q"]:
			rec["q"][i] = [iOwner, iTurn]
			_store(rec)
		return
	if rec["scan"] != -1 or p.getFeatureType() != F["NEW"] or i in rec["f"] or i not in _ringSet(rec):
		return
	_layField(rec, i, p, iOwner, iTurn, "unit")
	_store(rec)


def _layField(rec, i, p, iOwner, iTurn, sHow):
	"""A new field of iOwner on place i (plot p): the ledger, the first-field marker, the stage, the look, the owner's
	beam (the AI's own pulse and the unit's event alike)."""
	rec["f"][i] = [iOwner, iTurn]
	fieldLog.append((iTurn, iOwner, i, sHow))
	_checkStage(rec, iTurn)
	if rec["st"] >= 1:
		if sHow != "ai":
			_setLook(p, _fieldLook(rec), _fieldVariety(rec, i))
		else:
			b = _turnBudget(iTurn)		# patch 16.1 (decision 25): a rival's write counts against the turn's budget
			if b[0] > 0:
				if _setLook(p, _fieldLook(rec), _fieldVariety(rec, i)):
					b[0] = b[0] - 1
			else:
				_lookDue[i] = 1
	# else: still seeding (X7): the plot keeps the engine's FILMS_NEW; the stage looks follow when the stage comes
	pPlayer, iTeam = _major(iOwner)
	if pPlayer is None:
		return
	pr, bNew = _part(rec, iOwner, pPlayer)
	bFirst = pr["ff"] < 0
	if bFirst:
		pr["ff"] = iTurn
	_seat(rec, pr, iOwner, pPlayer, bFirst)
	if pr["tk"] >= 0:
		_beam(rec, pr, iOwner, pPlayer)


def onUnitBuilt(argsList):
	"""BUG event unitBuilt (pCity, pUnit): a Collector Cohort of a human seat costs its owner the mass of one field."""
	try:
		pUnit = argsList[1]
		if _U_COHORT < 0 or pUnit.getUnitType() != _U_COHORT:
			return
		iPlayer = pUnit.getOwner()
		pPlayer, iTeam = _major(iPlayer)
		if pPlayer is None or not _humanSeat(pPlayer):
			return
		rec = _peek()
		if rec is None:
			return
		pr, bNew = _part(rec, iPlayer, pPlayer)
		iPct = speedPercent()
		pr["m"] = pr["m"] - massCost(iPct)
		_feed(rec, pr, iPlayer, pPlayer, iPct)
		_store(rec)
	except:
		_log("unitBuilt")

# ---------------------------------------------------------------------------------------------------------- 8. rivals


def _aiFields(by):
	n = 0
	for iOwner, k in by.items():
		if iOwner < 0 or iOwner >= GC.getMAX_PC_PLAYERS():
			continue
		p = GC.getPlayer(iOwner)
		if p is not None and not _humanSeat(p):
			n = n + k
	return n


def _rival(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	"""An AI that has known Swarm Orchestration long enough buys fields now and then (DECISIONS 9.6; r20: with the mass
	of its virtual quarries and gold, up to the caps of HzSunwardData, section rivals). It never
	touches a human's city, unit or field, uses an open berth in its own territory first, else an unowned one, never
	beside a city. True if the record changed."""
	if not D.AI_ENABLED or pr["tk"] < 0 or rec["scan"] != -1 or not rec["sd"]:
		return False
	if iTurn - pr["tk"] < sp(D.AI_LAG, iPct) or iTurn - pr["ai"] < sp(D.AI_PERIOD, iPct):
		return False
	n = rec["n"]
	if n <= 0:
		return False
	by, total = _counts(rec)
	if openBerths(rec, total) <= 0:
		return False				# review r16-rev-py: no berth open - no walk over the ring (every AI, every turn)
	iCost = sp(D.COHORT_COST * D.AI_GOLD_PERCENT // 100, iPct)
	# patch 16.1 (decision 28.4): max(1, round(places / REF_PLACES)) fields per purchase turn, each paid, the caps
	# checked before each one
	nBuy = (n + D.REF_PLACES // 2) // D.REF_PLACES
	if nBuy < 1:
		nBuy = 1
	nBuy = nBuy * D.AI_BUY_MULT				# r20: up to AI_BUY_MULT x as many, as far as mass and gold reach
	iMass = massCost(iPct)
	bought = []
	while len(bought) < nBuy:
		if D.AI_MASS and pr["m"] < iMass:
			break						# r20: each field costs the AI one field's mass, as a Cohort costs a human
		target = _rivalTarget(rec, iPlayer, pPlayer, n, iCost)
		if target is None:
			break
		pPlayer.changeGold(-iCost)
		if D.AI_MASS:
			pr["m"] = pr["m"] - iMass
		bought.append(target[0])
		_layField(rec, target[0], target[1], iPlayer, iTurn, "ai")
	if not bought:
		return False
	pr["ai"] = iTurn
	try:
		TR = CyTranslator()
		# FIXLIST X6: "Rome has unfurled ...", the short description with a singular verb (CvPythonPlayerLoader.cpp 48);
		# patch 16.1: one message per purchase turn, at its first field
		text = TR.getText(D.RIVAL_KEY, (pPlayer.getCivilizationShortDescription(0),))
		x, y = _xy(bought[0])
		for i in range(GC.getMAX_PC_PLAYERS()):
			p, iT = _major(i)
			if p is None or i == iPlayer or not _humanSeat(p):
				continue
			if iT == iTeam or GC.getTeam(iT).isHasMet(iTeam):
				_tell(i, text, x, y)
	except:
		_log("rival news")
	for i in bought:
		_say("rival field - player %d on plot %d (turn %d, %d gold)" % (iPlayer, i, iTurn, iCost))
	return True


def _rivalTarget(rec, iPlayer, pPlayer, n, iCost):
	"""(plot index, plot) of the next field this AI may buy now, or None: the caps after the purchase, the gold, an open
	berth in its own territory first, else an unowned one, never beside a city."""
	by, total = _counts(rec)
	if openBerths(rec, total) <= 0:
		return None
	# review r16-rev-py: the caps hold AFTER the purchase ("at most 15 / 45 percent", DECISIONS 9.6); the test before
	# the purchase let each AI end one field above its share (16 of 104 = 15.4 percent) and all AIs above theirs
	if (by.get(iPlayer, 0) + 1) * 100 > D.AI_MAX_SHARE * n:
		return None
	if (_aiFields(by) + 1) * 100 > D.AI_TOTAL_SHARE * n:
		return None
	if pPlayer.getGold() < iCost:
		return None
	iBerth = _ids["F"]["BERTH"]
	M = GC.getMap()
	target = None
	for bOwn in (True, False):
		for i in rec["ring"]:
			if i in rec["f"]:
				continue
			p = M.plotByIndex(i)
			if p.getFeatureType() != iBerth:
				continue
			iOwner = p.getOwner()
			if bOwn and iOwner != iPlayer:
				continue
			if not bOwn and iOwner >= 0:
				continue
			if _free(p):
				target = (i, p)
				break
		if target is not None:
			break
	return target

# ---------------------------------------------------------------------------------------------------------- 9. the Keystone


def _grant(rec, iPlayer, pPlayer, iTurn):
	pr, bNew = _part(rec, iPlayer, pPlayer)
	if "ks" in pr:
		return pr
	pr["ks"] = iTurn
	_seat(rec, pr, iPlayer, pPlayer, True)
	return pr


def _grantOld(rec, iTurn):
	"""At activation: a team that already holds the Coordinator gets the Keystone in its leader's capital - nothing a
	player earned is taken (round 15's Landfall rule)."""
	for iTeam in rec["old"]:
		iLeader = GC.getTeam(iTeam).getLeaderID()
		pPlayer, t = _major(iLeader)
		if pPlayer is None or t != iTeam:
			pPlayer = None
			for i in range(GC.getMAX_PC_PLAYERS()):
				p, t = _major(i)
				if p is not None and t == iTeam:
					iLeader = i
					pPlayer = p
					break
		if pPlayer is None:
			continue
		_grant(rec, iLeader, pPlayer, iTurn)
		try:
			_tell(iLeader, CyTranslator().getText(D.KEYSTONE_OLD_KEY, ()))
		except:
			_log("Keystone message (activation)")


def _keystone(rec, iTurn):
	"""Stage 5: the living player with the most fields (tie: the earlier first field) gets the Keystone if the share is
	at least KEYSTONE_FLOOR percent of the places, or when no berth is open any more. r20 (2026-12-13, the user: "they
	should be able to win the Swarm keystone as well"): a computer player too - before r20 only a human seat."""
	by, total = _counts(rec)
	best = None
	for iOwner, k in by.items():
		pPlayer, iTeam = _major(iOwner)
		if pPlayer is None or k <= 0:
			continue
		pr = rec["p"].get(iOwner)
		iFF = 1 << 30
		if pr is not None and pr["ff"] >= 0:
			iFF = pr["ff"]
		cand = (-k, iFF, iOwner)
		if best is None or cand < best[0]:
			best = (cand, pPlayer, iTeam)
	if best is None:
		return
	k = -best[0][0]
	iWinner = best[0][2]
	if k * 100 < D.KEYSTONE_FLOOR * rec["n"] and openBerths(rec, total) > 0:
		return
	rec["key"] = iWinner
	_grant(rec, iWinner, best[1], iTurn)
	_say("the Keystone goes to player %d on turn %d (%d of %d places)" % (iWinner, iTurn, k, rec["n"]))
	# FIXLIST X8: the holder hears of it from batch SF's Keystone story alone (gated exactly by the marker, weight -1,
	# so it fires for every holder in a game with events - and the Keystone is earned only there). The module's own
	# line for the holder is gone. The others hear one line, by the civilization's short description (FIXLIST X6).
	try:
		TR = CyTranslator()
		for i in range(GC.getMAX_PC_PLAYERS()):
			p, iT = _major(i)
			if p is None or i == iWinner:
				continue
			if iT == best[2] or GC.getTeam(iT).isHasMet(best[2]):
				text = TR.getText(D.KEYSTONE_OTHER_KEY, (best[1].getCivilizationShortDescription(0),))
			else:
				text = TR.getText(D.KEYSTONE_UNKNOWN_KEY, ())
			_tell(i, text)
	except:
		_log("Keystone messages")

# ---------------------------------------------------------------------------------------------------------- 10. the hooks


def _voyagesRecord():
	"""Round 15's record (the same object SdToolKit holds) or None."""
	HV = _module("HzVoyages")
	if HV is None:
		return None, None
	res = HV._load()
	r15 = res
	if isinstance(res, tuple):
		if not res[0]:
			return None, None
		r15 = res[1]
	if not isinstance(r15, dict):
		return None, None
	return HV, r15


def _sails(pr, iPlayer, S, iTurn):
	"""Hook a (round 15): the sail points shorten the player's flights in round 15's own ledger: each flight in the
	air gains min(SAIL_CAP, S x SAIL_PCT) percent of a turn per turn; a whole turn comes off T while T > 2, the arrival
	stays in the future and at most SAIL_MAX_OFF percent of the flight is taken. Marked in the entry ("sw" turns taken,
	"sc" credit). True if our record changed."""
	HV, r15 = _voyagesRecord()
	if r15 is None:
		return False
	parts = r15.get("p")
	if not isinstance(parts, dict):
		return False
	p15 = parts.get(iPlayer)
	if not isinstance(p15, dict) or p15.get("civ") != pr["civ"]:
		return False
	ships = p15.get("ships")
	if not isinstance(ships, dict):
		return False
	credit = S * D.SAIL_PCT
	if credit > D.SAIL_CAP:
		credit = D.SAIL_CAP
	bR15 = False
	iOff = 0
	keys = ships.keys()
	keys.sort()
	for k in keys:
		e = ships[k]
		if not isinstance(e, dict) or e.get("o") or e.get("st") != 0:
			continue
		L = e.get("L")
		T = e.get("T")
		if not _isInt(L) or not _isInt(T) or iTurn >= L + T:
			continue
		sc = e.get("sc", 0) + credit
		sw = e.get("sw", 0)
		while sc >= 100 and T > 2 and L + T > iTurn + 1 and sw * 100 < D.SAIL_MAX_OFF * (T + sw):
			T = T - 1
			sw = sw + 1
			sc = sc - 100
			iOff = iOff + 1
		if sc > 100:
			sc = 100				# a flight at its limit keeps no more than one turn of credit
		e["T"] = T
		e["sc"] = sc
		e["sw"] = sw
		bR15 = True
	if bR15:
		HV._store(r15)
	if iOff:
		pr["off"] = pr["off"] + iOff
		return True
	return False


def _hookMirrors():
	"""Hook b (round 12): one bonus row per mirror-beam bit appended to round 12's stages M1 M2 V1 V2 (never twice), and
	round 12's cap raised to SOL_CAP (never lowered). In memory only. True if the rows are in."""
	W = _module("HzWorldwrightData")
	if W is None:
		return False
	stages = getattr(W, "STAGES", None)
	if not isinstance(stages, (tuple, list)):
		return False
	bAny = False
	for s in stages:
		if not isinstance(s, dict) or s.get("id") not in D.MIRROR_STAGES:
			continue
		bonus = s.get("bonus")
		if not isinstance(bonus, list):
			continue
		have = {}
		for row in bonus:
			try:
				for a in row[1]:
					if a[0] == "building":
						have[a[1]] = 1
			except:
				pass
		for v in D.BITS_M:
			sType = D.B_BEAM_M % v
			if sType not in have:
				bonus.append((v * D.MIRROR_PCT, [("building", sType)]))
		bAny = True
	# review r16-rev-py: the cap only while round 16 RUNS in this game (an active record on a map with a Sun,
	# DECISIONS 9.7). Raised at every start it changed round 12 in every game: its own M1 rows reach 300 percent
	# (HzWorldwrightData.py 113), so the 250 cap bound without any mirror beam. Our rows are inert until someone holds
	# a BEAM_M marker. Restored (only what we raised, never below the file's own) when another game is loaded.
	sol = getattr(W, "SOL", None)
	if isinstance(sol, dict) and _isInt(sol.get("cap")):
		orig = getattr(W, "_hzSunwardCap", None)
		if _runs():
			if sol["cap"] < D.SOL_CAP:
				if orig is None:
					W._hzSunwardCap = sol["cap"]
				sol["cap"] = D.SOL_CAP
		elif orig is not None:
			if sol["cap"] == D.SOL_CAP:
				sol["cap"] = orig
			W._hzSunwardCap = None
	return bAny


def _runs():
	"""Round 16 runs in this game: an active record on a map whose Sun was found (not scanning, not dormant)."""
	try:
		rec = _peek()
		return rec is not None and rec["scan"] == -1
	except:
		return False


def _hookEpilogue():
	"""Hook c (round 8): HzCrescendo.swarmEpilogue (looked up at call time by hzSwarmEpilogue) is bound to _epilogue;
	round 8's own function is kept. Never twice; never our own (or an older copy of ours) as "the original"."""
	HC = _module("HzCrescendo")
	if HC is None:
		return False
	cur = getattr(HC, "swarmEpilogue", None)
	if cur is None:
		return False
	if cur is _epilogue:
		return True
	# round 8's own function is also kept ON round 8's module (in memory): after a Python reload the bound function is
	# an older copy of ours whose globals are gone (a dropped module's dict is cleared to None) or are this copy's own
	orig = getattr(HC, "_hzSunwardOrig", None)
	if getattr(cur, "__module__", "") != __name__:
		orig = cur										# the file's own function (a fresh start, or round 8 reloaded)
	if orig is None or getattr(orig, "__module__", "") == __name__:
		return False
	HC._hzSunwardOrig = orig
	_ORIG[0] = orig
	HC.swarmEpilogue = _epilogue
	return True


def _epilogue(argsList):
	"""Round 8's Epilogue (the Kept Sun) waits for the Keystone while round 16 is active on a map with a Sun; in every
	other case, and on any error, round 8's own answer."""
	orig = _ORIG[0]
	try:
		rec = _peek()
		if rec is None or rec["scan"] == -2 or not _resolve():
			return orig(argsList)
		pPlayer = GC.getPlayer(int(argsList[0].ePlayer))
		if GC.getTeam(pPlayer.getTeam()).getBuildingCount(_ids["key"]) <= 0:
			return False
		return orig(argsList)
	except:
		_log("Epilogue rule")
		try:
			return orig(argsList)
		except:
			_log("round 8's Epilogue rule")
			return False


def _hookDestiny():
	"""Hook c (round 8): the destiny report shows three stations (only if round 8's tuple is still the file's own)."""
	HD = _module("HzCrescendoData")
	if HD is None:
		return False
	cur = getattr(HD, "EXTRA_DESTINIES", None)
	if not _runs():
		# review r16-rev-py: before the Sun is found, on a map without one and in another game loaded later, the
		# report keeps round 8's single station (the First Field and Keystone stations cannot be reached there)
		if cur == D.DESTINIES_R16:
			HD.EXTRA_DESTINIES = D.DESTINIES_R8
		return False
	if cur == D.DESTINIES_R16:
		return True
	if cur != D.DESTINIES_R8:
		return False
	HD.EXTRA_DESTINIES = D.DESTINIES_R16
	return True


def _hook():
	"""The three hooks, each on its own; safe to call any number of times."""
	for name, fn in (("mirrors", _hookMirrors), ("epilogue", _hookEpilogue), ("destiny", _hookDestiny)):
		try:
			HOOKS[name] = bool(fn())
		except:
			_log("hook %s" % name)
			HOOKS[name] = False
	try:
		HOOKS["sails"] = _module("HzVoyages") is not None
	except:
		HOOKS["sails"] = False

# ---------------------------------------------------------------------------------------------------------- 11. the dial


def setDial(iPlayer, iUse, iStep):
	"""One eighth more (+1) or less (-1) for use iUse (0 research, 1 industry, 2 sails, 3 mirrors). "+" takes it from
	the other use with the most eighths (the first of them on a tie); "-" gives it to research (from research: to
	industry). The markers follow at once. True if the dial changed. Called on every machine (net message)."""
	try:
		if iUse < 0 or iUse > 3 or (iStep != 1 and iStep != -1):
			return False
		rec = _peek()
		if rec is None or not _resolve():
			return False
		pPlayer, iTeam = _major(iPlayer)
		if pPlayer is None:
			return False
		pr = rec["p"].get(iPlayer)
		if pr is None or pr.get("civ") != _civType(pPlayer):
			return False
		d = pr["d"]
		if iStep > 0:
			if d[iUse] >= D.DIAL_STEPS:
				return False
			src = -1
			for k in range(4):
				if k != iUse and d[k] > 0 and (src < 0 or d[k] > d[src]):
					src = k
			if src < 0:
				return False
			d[src] = d[src] - 1
			d[iUse] = d[iUse] + 1
		else:
			if d[iUse] <= 0:
				return False
			dst = 0
			if iUse == 0:
				dst = 1
			d[iUse] = d[iUse] - 1
			d[dst] = d[dst] + 1
		pr["chg"] = pr["chg"] + 1
		_seat(rec, pr, iPlayer, pPlayer, False)
		_beam(rec, pr, iPlayer, pPlayer)
		_store(rec)
		return True
	except:
		_log("setDial")
		return False


def requestDial(iPlayer, iUse, iStep):
	"""The tab's click: in a network game a mod net message (applied on every machine by onModNetMessage), else
	setDial at once."""
	try:
		if GC.getGame().isNetworkMultiPlayer():
			CyMessageControl().sendModNetMessage(D.SW_NET_ID, iPlayer, iUse, iStep, 0)
			return True
	except:
		_log("dial message")
		return False
	return setDial(iPlayer, iUse, iStep)


def onModNetMessage(argsList):
	try:
		if argsList[0] != D.SW_NET_ID:
			return
		setDial(int(argsList[1]), int(argsList[2]), int(argsList[3]))
	except:
		_log("ModNetMessage")


def giveMass(iPlayer, nFields):
	"""Mass for nFields fields (a story's gift) - may exceed the stock's cap. True if given."""
	try:
		rec = _peek()
		pPlayer, iTeam = _major(iPlayer)
		if rec is None or pPlayer is None or not _resolve():
			return False
		pr, bNew = _part(rec, iPlayer, pPlayer)
		iPct = speedPercent()
		pr["m"] = pr["m"] + nFields * massCost(iPct)
		if _humanSeat(pPlayer):
			_seat(rec, pr, iPlayer, pPlayer, False)
			_feed(rec, pr, iPlayer, pPlayer, iPct)
		_store(rec)
		return True
	except:
		_log("giveMass")
		return False


def giveMassCallback(argsList):
	"""PythonCallback of a story choice (argsList = (eEvent, EventTriggeredData)): mass for one field."""
	try:
		giveMass(int(argsList[1].ePlayer), 1)
	except:
		_log("giveMassCallback")

# ---------------------------------------------------------------------------------------------------------- 12. stories


def _own(rec, iPlayer):
	"""The player's part if it is this civilization's, else None."""
	pr = rec["p"].get(iPlayer)
	if pr is None:
		return None
	try:
		if pr.get("civ") != _civType(GC.getPlayer(iPlayer)):
			return None
	except:
		return None
	return pr


def _ownQuarryStage(rec, iPlayer):
	iPct = speedPercent()
	iTurn = GC.getGame().getGameTurn()
	best = 0
	for e in rec["q"].values():
		if e[0] == iPlayer:
			s = quarryStage(iTurn - e[1], iPct)
			if s > best:
				best = s
	return best


def _solStarted(ids):
	try:
		import SdToolKit
		r12 = SdToolKit.sdGetGlobal(D.RECORD_MOD, D.WW_RECORD_KEY)
		st = r12["sol"]["st"]
		for k in ids:
			if k in st:
				return True
	except:
		pass
	return False


def _rule(sKey, rec, iPlayer):
	by, total = _counts(rec)
	nOwn = by.get(iPlayer, 0)
	if sKey == "berths":
		return rec["scan"] == -1 and rec["sd"] == 1 and rec["n"] > 0
	if sKey.startswith("stage_"):
		return rec["scan"] == -1 and rec["st"] == int(sKey[6])		# decision 11.2: only while it is the CURRENT stage
	if sKey == "tenth":
		return nOwn >= D.TENTH_FIELDS
	if sKey in ("cut1", "cut2", "cut3"):
		return _ownQuarryStage(rec, iPlayer) >= int(sKey[3])
	pr = _own(rec, iPlayer)
	if sKey == "dial":
		return pr is not None and pr["chg"] >= 1 and beamPoints(nOwn, rec["st"], rec["n"]) >= D.DIAL_POINTS
	if sKey == "sails":
		return pr is not None and pr["off"] >= 1
	if sKey == "mirrors":
		return _solStarted(("M1", "M2"))
	if sKey == "shade":
		return _solStarted(("V1", "V2"))
	iTeam = GC.getPlayer(iPlayer).getTeam()
	if sKey == "rival":
		if nOwn < 1:
			return False
		for iOwner, k in by.items():
			if iOwner == iPlayer or iOwner < 0 or k < 1:
				continue
			p, iT = _major(iOwner)
			if p is not None and iT != iTeam and GC.getTeam(iTeam).isHasMet(iT):
				return True
		return False
	if sKey == "crowded":
		nOther = 0
		for iOwner, k in by.items():
			if iOwner >= 0 and iOwner != iPlayer:
				nOther = nOther + k
		return rec["n"] > 0 and nOther * D.CROWDED_PART >= rec["n"]
	return False


def story(sTrigger, iPlayer):
	"""The story rule of the trigger Type for the player, answered from the record. False for an unknown trigger
	(logged once), without an active record, and on any error."""
	sKey = D.STORIES.get(sTrigger)
	if sKey is None:
		_note("story: %s calls hzSunwardStory but has no rule in HzSunwardData.STORIES - it never fires" % sTrigger)
		return False
	rec = _peek()
	if rec is None:
		return False
	return bool(_rule(sKey, rec, iPlayer))


def _triggerType(iTrigger):
	global _triggerTypes
	if _triggerTypes is None:
		table = {}
		for sType, i in _index("trigger").items():
			table[i] = sType
		_triggerTypes = table
	return _triggerTypes.get(iTrigger, "")


def storyCanDo(argsList):
	"""Trigger PythonCanDo hzSunwardStory, argsList = (EventTriggeredData,). False on any error."""
	t0 = _clock()
	bOk = False
	try:
		data = argsList[0]
		bOk = story(_triggerType(int(data.eTrigger)), int(data.ePlayer))
	except:
		_log("story")
		bOk = False
	_stat("story", t0)
	return bOk

# ---------------------------------------------------------------------------------------------------------- 13. API (read only)
# For the Swarm tab (batch SU), the Book and the bench. Nothing here writes the record or the game.


def stageName(iStage):
	if iStage < 1 or iStage > 5:
		return u""
	return CyTranslator().getText(D.STAGE_KEYS[iStage], ())


def forecast(rec=None):
	"""(next stage, turns to it) from the fields laid in the last FORECAST_WINDOW turns; None if no work is in progress,
	the swarm is entire or there is no record."""
	try:
		if rec is None:
			rec = _peek()
		if rec is None or rec["scan"] != -1 or rec["st"] >= 5:
			return None
		iTurn = GC.getGame().getGameTurn()
		by, total = _counts(rec)
		laid = 0
		for e in rec["f"].values():
			if iTurn - e[1] < D.FORECAST_WINDOW:
				laid = laid + 1
		if laid <= 0:
			return None
		nxt = rec["st"] + 1
		need = thresholds(rec["n"])[nxt - 1] - total
		if need < 0:
			need = 0
		return (nxt, -((-need * D.FORECAST_WINDOW) // laid))
	except:
		_log("forecast")
		return None


def summary(iViewer=-1):
	"""dict for the tab, or None without an active record: state ("scanning" / "dormant" / "active"), stage, stageName,
	stT, n (places), fields, open, thresholds, key (player or -1), centre, forecast, whole (the points an entire
	swarm would give now - patch 16.1)."""
	try:
		rec = _peek()
		if rec is None:
			return None
		state = "active"
		if rec["scan"] >= 0:
			state = "scanning"
		elif rec["scan"] == -2:
			state = "dormant"
		by, total = _counts(rec)
		return {"state": state, "stage": rec["st"], "stageName": stageName(rec["st"]), "stT": list(rec["stT"]),
			"n": rec["n"], "fields": total, "open": openBerths(rec, total), "thresholds": thresholds(rec["n"]),
			"key": rec["key"], "centre": list(rec["c"]), "forecast": forecast(rec), "seeded": rec["sd"],
			"whole": beamPoints(rec["n"], rec["st"], rec["n"])}		# patch 16.1: an entire swarm's points now
	except:
		_log("summary")
		return None


def chart():
	"""(sun, places) for the chart: sun = [(dx, dy)] of the Sun's plots, places = [(dx, dy, kind, owner)] of the ring
	plots, offsets from the Sun's centre; kind "field" (owner = builder or -1), "berth", "blocked" (not a place now).
	([], []) without an active record."""
	try:
		rec = _peek()
		if rec is None or rec["scan"] != -1 or not _resolve():
			return [], []
		cx, cy = rec["c"]
		sun = []
		for i in rec["sun"]:
			sun.append(_offset(i, cx, cy))
		iBerth = _ids["F"]["BERTH"]
		M = GC.getMap()
		places = []
		for i in rec["ring"]:
			dx, dy = _offset(i, cx, cy)
			if i in rec["f"]:
				places.append((dx, dy, "field", rec["f"][i][0]))
			elif M.plotByIndex(i).getFeatureType() == iBerth:
				places.append((dx, dy, "berth", -1))
			else:
				places.append((dx, dy, "blocked", -1))
		return sun, places
	except:
		_log("chart")
		return [], []


def owners(iViewer=-1):
	"""[row] per owner of fields: owner (player or -1), fields, permille of the places, points, rel ("own" / "team" /
	"met" / "unknown" / "nobody"), adj. Sorted by fields, most first. [] without an active record."""
	out = []
	try:
		rec = _peek()
		if rec is None:
			return out
		by, total = _counts(rec)
		iVTeam = -1
		if iViewer >= 0:
			iVTeam = GC.getPlayer(iViewer).getTeam()
		TR = CyTranslator()
		for iOwner, k in by.items():
			pPlayer, iTeam = _major(iOwner)
			if pPlayer is None:
				rel = "nobody"
				adj = u""
			elif iViewer < 0:
				rel = "met"
				adj = pPlayer.getCivilizationAdjective(0)
			elif iOwner == iViewer:
				rel = "own"
				adj = pPlayer.getCivilizationAdjective(0)
			elif iTeam == iVTeam:
				rel = "team"
				adj = pPlayer.getCivilizationAdjective(0)
			elif GC.getTeam(iVTeam).isHasMet(iTeam):
				rel = "met"
				adj = pPlayer.getCivilizationAdjective(0)
			else:
				rel = "unknown"
				adj = TR.getText(D.UNKNOWN_KEY, ())
			per = 0
			if rec["n"] > 0:
				per = k * 1000 // rec["n"]
			out.append({"owner": iOwner, "fields": k, "permille": per, "points": beamPoints(k, rec["st"], rec["n"]), "rel": rel,
				"adj": adj})
		out.sort(lambda a, b: cmp((-a["fields"], a["owner"]), (-b["fields"], b["owner"])))
	except:
		_log("owners")
		return []
	return out


def playerInfo(iPlayer):
	"""dict of the player's own numbers for the tab, or None: mass, cap, cost, income, quarries [stage 1, 2, 3],
	affordable (fields), dial (eighths), points, shares, markers [R, I, M], sails, off, chg, tk, ff, keystone."""
	try:
		rec = _peek()
		if rec is None:
			return None
		pr = _own(rec, iPlayer)
		if pr is None:
			return None
		iPct = speedPercent()
		iTurn = GC.getGame().getGameTurn()
		qs = [0, 0, 0]
		for e in rec["q"].values():
			if e[0] == iPlayer:
				s = quarryStage(iTurn - e[1], iPct)
				qs[s - 1] = qs[s - 1] + 1
		nOwn = _counts(rec)[0].get(iPlayer, 0)
		P, sh, mk, S = beamOf(rec, pr, nOwn)
		cost = massCost(iPct)
		aff = 0
		if pr["m"] > 0:
			aff = pr["m"] // cost
		return {"mass": pr["m"], "cap": massCap(iPct), "cost": cost, "income": massIncome(rec, iPlayer, iTurn, iPct),
			"quarries": qs, "affordable": aff, "dial": list(pr["d"]), "fields": nOwn, "points": P, "shares": sh,
			"markers": mk, "sails": S, "off": pr["off"], "chg": pr["chg"], "tk": pr["tk"], "ff": pr["ff"],
			"keystone": "ks" in pr}
	except:
		_log("playerInfo")
		return None


def swarmFacts(iPlayer):
	"""Book source (HzHistory.registerFacts): [(turn, clause)] - the player's first field, 10 / 25 / 50 fields, the
	stages the player saw (knew Swarm Orchestration), the Keystone."""
	out = []
	try:
		rec = _peek()
		if rec is None:
			return out
		pr = _own(rec, iPlayer)
		if pr is None:
			return out
		if pr["ff"] >= 0:
			out.append((pr["ff"], D.BOOK_FIRST_FIELD))
		turns = []
		for e in rec["f"].values():
			if e[0] == iPlayer:
				turns.append(e[1])
		turns.sort()
		for m in D.BOOK_MILESTONES:
			if len(turns) >= m:
				out.append((turns[m - 1], D.BOOK_FIELDS % {"n": m}))
		if pr["tk"] >= 0:
			for k in range(1, rec["st"] + 1):
				if rec["stT"][k] >= 0:
					out.append((rec["stT"][k], D.BOOK_STAGE % {"name": D.STAGE_BOOK_NAMES[k]}))
		if "ks" in pr:
			out.append((pr["ks"], D.BOOK_KEYSTONE))
	except:
		_log("Book facts")
		return []
	return out


def report():
	"""Bench: the ledgers' sizes, the stage, the queue, STATS and the hook state."""
	lines = []
	try:
		rec = _peek()
		if rec is None:
			lines.append("no active record")
		else:
			by, total = _counts(rec)
			lines.append("scan %d sun %d ring %d places %d fields %d open %d quarries %d stage %d looks %d key %d" % (
				rec["scan"], len(rec["sun"]), len(rec["ring"]), rec["n"], total, openBerths(rec, total), len(rec["q"]),
				rec["st"], rec["lk"], rec["key"]))
			keys = rec["p"].keys()
			keys.sort()
			for i in keys:
				pr = rec["p"][i]
				lines.append("player %d fields %d mass %d dial %s markers %s cap %d tk %d ff %d off %d ks %s" % (
					i, by.get(i, 0), pr["m"], pr["d"], pr["mk"], pr["cap"], pr["tk"], pr["ff"], pr["off"],
					pr.get("ks", "-")))
			lines.append("look queue pos %s stage %s" % (_cur.get("pos"), _cur.get("st")))
	except:
		lines.append("report failed")
	lines.append("STATS %s HOOKS %s" % (STATS, HOOKS))
	return lines

# ---------------------------------------------------------------------------------------------------------- 14. BUG events


def _noEvents():
	try:
		return bool(GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS))
	except:
		return False


def _noEventsKeystones():
	"""GAMEOPTION_NO_EVENTS (review r16-rev-py): the DLL never tests a trigger in such a game (CvPlayer::doEvents
	22801-22804), so the pulse never runs, no field can be laid and no Keystone could ever be earned - the Dyson Swarm
	victory, which needs the Coordinator AND the Keystone, would be lost. As on a map without a Sun (_stepDormant): a
	team that owns the Coordinator gets the Keystone in the city that holds it. No record is used: the building is the
	state. Called when the Coordinator is built and after a load. Number of Keystones set."""
	if not _ids or _ids["coord"] < 0:
		return 0
	n = 0
	done = {}
	for i in range(GC.getMAX_PC_PLAYERS()):
		pPlayer, iTeam = _major(i)
		if pPlayer is None or iTeam in done:
			continue
		pTeam = GC.getTeam(iTeam)
		if pTeam.getBuildingCount(_ids["coord"]) <= 0 or pTeam.getBuildingCount(_ids["key"]) > 0:
			continue
		for pCity in pPlayer.cities():
			if pCity.hasBuilding(_ids["coord"]):
				pCity.changeHasBuilding(_ids["key"], True)
				done[iTeam] = 1
				n = n + 1
				if _humanSeat(pPlayer):
					try:
						_tell(i, CyTranslator().getText(D.KEYSTONE_ALONE_KEY, ()))
					except:
						_log("Keystone message (no events)")
				break
	return n


def onBuildingBuilt(argsList):
	"""BUG event buildingBuilt (pCity, iBuilding): only the Coordinator in a game without events matters (one integer
	compare for every other building)."""
	if argsList[1] != _B_COORD:
		return
	try:
		if _noEvents():
			_noEventsKeystones()
	except:
		_log("buildingBuilt")


def onLoad(argsList):
	resetCaches()
	try:
		_resolve()
		_hook()
		_sightAfterLoad()
		if _noEvents():
			_noEventsKeystones()
	except:
		_log("load")


def onGameStart(argsList):
	resetCaches()
	try:
		_resolve()
		_hook()
	except:
		_log("game start")


class HzSunward:
	"""BUG <events module="HzSunward"/>: created with the event manager (game start, and again after a Python reload)."""

	def __init__(self, eventManager):
		for ev, fn in (("unitBuildImprovement", onUnitBuildImprovement), ("unitBuilt", onUnitBuilt),
				("OnLoad", onLoad), ("GameStart", onGameStart), ("ModNetMessage", onModNetMessage),
				("buildingBuilt", onBuildingBuilt)):
			try:
				eventManager.addEventHandler(ev, fn)
			except:
				_log("register %s" % ev)
		try:
			_resolve()
			_hook()
		except:
			_log("hook")
		try:
			import HzHistory
		except:
			HzHistory = None				# round 12 not installed: no Book, no tab (expected, not an error)
		if HzHistory is not None:
			try:
				# after a Python reload the registry may still hold the old copy's function: drop it (round 15 review)
				src = getattr(HzHistory, "FACT_SOURCES", None)
				if isinstance(src, list):
					for fn in src[:]:
						if fn is not swarmFacts and getattr(fn, "__name__", "") == "swarmFacts" and \
								getattr(fn, "__module__", "") == __name__:
							src.remove(fn)
				if hasattr(HzHistory, "registerFacts"):
					HzHistory.registerFacts(swarmFacts)
			except:
				_log("register the Book facts")
			try:
				import HzSunwardScreen			# batch SU: the Swarm tab; absent until SU is installed
			except:
				HzSunwardScreen = None
			if HzSunwardScreen is not None and hasattr(HzHistory, "registerTab"):
				try:
					HzHistory.registerTab(4, "HzSwarmTab", "Swarm", HzSunwardScreen.draw, HzSunwardScreen.handle)
				except:
					_log("register the Swarm tab")


def _sightAfterLoad():
	"""patch 16.1: the engine forgets the extra sight with every map it reads; give it again at once (onLoad runs
	after the engine's own rebuild at load, CvEventManager.onLoadGame -> onFinalInitialized)."""
	try:
		ok, rec = _load()
		if ok and _valid(rec) and rec.get("v") == D.VERSION:
			_sight(rec, GC.getGame().getGameTurn())
	except:
		_log("sight after a load")
