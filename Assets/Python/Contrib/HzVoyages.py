## HzVoyages.py - Horizons pack, round 15 "The Long Voyages", batch LV: the ledger of the departed ships.
##
## Installed as Assets\Python\Contrib\HzVoyages.py with its tables HzVoyagesData.py. Callers:
##   hzVoyagesPulse    PythonCanDo of EVENTTRIGGER_HZ_LV_PULSE (iWeight -1): pulse() - ALWAYS False
##   hzVoyagesStory    PythonCanDo of the round-15 stories that need a rule (batches LS LP): storyCanDo()
##   (both thin wrappers sit in EntryPoints\CvRandomEventInterface.py between "# horizons-voyages begin / end")
##   <events module="HzVoyages"/> in Config\init.xml: the class HzVoyages below (OnLoad, GameStart, the Landfall rule,
##   the Book facts and - if batch LO's HzVoyagesScreen.py is installed - the Voyages tab).
## Specification: HorizonsDev\content\r15\PYTHON_SPEC_R15.md; notes with the engine facts (file and line of every call):
## HorizonsDev\content\r15\staging\LV\_work\notes_LV.md.
##
## THE PULSE (the route of rounds 8 and 11). The DLL tests every iWeight -1 trigger once per game turn for every player
## that is no NPC, at the start of that player's turn (CvPlayer::doEvents), after testing the trigger's technology
## (Generation Ships) in C++. pulse() does the work and answers False, so the trigger never fires and opens no popup.
## Under GAMEOPTION_NO_EVENTS nothing of this module runs (as rounds 8, 11 and 13).
##
## THE LEDGER. One record in the save: SdToolKit.sdGetGlobal("Horizons", "voyages") (BugData pickles it; never
## CyGame.setScriptData). Per player and departed ship: launch turn L, travel turns T, light delay D, the highest stage
## whose news was handled st. Everything else is computed: the news of stage s (1 landfall .. 4 daughter world) reaches
## home on turn L + T + S[s-1] + D (S = stage offsets of the game speed). A ship is FOUND, never reported: a Departure
## Hall without a ledger entry makes one (new game, running game and rivals alike). An entry outlives its hall.
##
## WHAT COMES HOME (information only). A marker building per colony and stage (BUILDING_HZ_LV_<STAR>_S1..S4, effects in
## XML) in the owner's capital, replaced at each stage and given back every KEEP_PERIOD turns if the capital moved or
## lost it; a research burst per message (a share of the current technology's cost); a feast at word of landfall.
## Python never writes a city yield, so a recalculation changes nothing.
##
## RIVALS. The AI never builds or departs a ship (CvPlayerAI::AI_unitValue, outcome missions), so on an AI player's own
## pulse this module launches for it under the rules of DECISIONS_R15 4.1 and does exactly what the human Depart does to
## the world state (citizens, food, Departure Hall, feast, culture, the live news, the world unit count) plus gold. It
## never touches a human player's city or unit.
##
## THE LANDFALL RULE. HzCrescendo looks its rules up by name at pulse time (_RULES); while this module is installed its
## own function answers "landfall" (word of the team's first real arrival is in); a team that owned The Fleet Is Away
## before round 15 became active keeps round 8's flat timer. Nothing of round 8's file is changed: without this module
## the dictionary is the file's again.
##
## Defensive: every entry point catches its own exceptions, writes the FIRST failure of each to PythonErr.log and returns
## the safe default (pulse False and the turn goes on; a story False; the Landfall rule round 8's own answer). A damaged
## or unknown record is set aside under "bad" and a fresh one is seeded from the Departure Halls. Without HzCrescendo,
## HzHistory or SdToolKit the module still loads and idles where it must.
## Multiplayer: every change is a pure function of the game state, the XML and the record; nothing random is drawn here
## except by the engine's own initUnit (synchronised).
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *
import HzVoyagesData as D

GC = CyGlobalContext()
MIN_INT = -2147483648
INT_LIMIT = 2000000000			# research progress is an int in the engine: never push it past this

# ---------------------------------------------------------------------------------------------------------- state
# Session memory only (the record in the save is section 1):
_errors = []			# entry points / notes logged once
_types = {}				# kind -> {Type: index}
_memo = {}				# player -> game turn of its last pulse
_lastTurn = None		# game turn last seen (smaller = another game was loaded)
_checked = None			# (game turn, id of the record) validated last
_known = None			# star keys that are in anybody's ledger (rebuilt from the record when None)
_orphanTurn = None		# game turn of the last orphan step (one per game turn)
_shipCache = None		# [ship dict] of the ships this game has, table order
_triggerTypes = None	# trigger index -> Type (stories)
_humanCache = None		# (game turn, {team: 1} of teams with a human seat, humanNeed()) - the rivals' step, once a turn
_ORIG = [None]			# round 8's Landfall rule while ours is in HzCrescendo._RULES
STATS = {"pulse": [0, 0.0, 0.0], "story": [0, 0.0, 0.0]}	# calls, seconds, worst call (bench: PYTHON_SPEC 11)
launchLog = []			# (turn, player, star key) of the rivals' launches - tests / bench
newsLog = []			# (turn, player, star key, stage, "news" / "catchup" / "orphan") - tests / bench


def resetCaches():
	"""Forget everything this module remembers in the session (load, new game, tests; harmless at any time)."""
	global _types, _memo, _lastTurn, _checked, _known, _orphanTurn, _shipCache, _triggerTypes, _humanCache
	_types = {}
	_memo = {}
	_lastTurn = None
	_checked = None
	_known = None
	_orphanTurn = None
	_shipCache = None
	_triggerTypes = None
	_humanCache = None
	del launchLog[:]
	del newsLog[:]


def _note(where):
	"""Log a condition (not an exception) once per session."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzVoyages: %s - not logged again\n" % where)
	except:
		pass


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzVoyages: %s failed (%s: %s) - safe default used; further failures of it are not logged\n"
			% (where, getattr(t, "__name__", t), v))
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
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


# Every Type is looked up in a name table built from the infos (once per kind and session), never with
# getInfoTypeForString: an unknown name asked that way writes into Xml_MissingTypes.log, and a Type of a batch that
# was left out of an install must simply be skipped.
_KINDS = {
	"building": ("getNumBuildingInfos", "getBuildingInfo"),
	"unit": ("getNumUnitInfos", "getUnitInfo"),
	"tech": ("getNumTechInfos", "getTechInfo"),
	"trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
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


def _id(kind, sType):
	if not sType:
		return -1
	return _index(kind).get(sType, -1)


def _newTurn(iTurn):
	"""Drop the per-turn memory when the game turn runs backwards (another game, or an earlier save, was loaded)."""
	global _lastTurn, _memo, _checked, _known, _orphanTurn, _humanCache
	if _lastTurn is not None and iTurn < _lastTurn:
		_memo = {}
		_checked = None
		_known = None
		_orphanTurn = None
		_humanCache = None
	_lastTurn = iTurn


def _isInt(x):
	return isinstance(x, int) or type(x).__name__ == "long"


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


def _teamHasHumanSeat(iTeam):
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p is not None and p.isAlive() and p.getTeam() == iTeam and _humanSeat(p):
			return True
	return False


def _civType(pPlayer):
	iCiv = pPlayer.getCivilizationType()
	if iCiv < 0:
		return ""
	return GC.getCivilizationInfo(iCiv).getType()


def _adjective(iPlayer, pr):
	"""The owner's civilization adjective (a part moved to "gone" after its slot was reused: its civilization's own)."""
	try:
		if pr is not None and "id" in pr:
			for i in range(GC.getNumCivilizationInfos()):
				info = GC.getCivilizationInfo(i)
				if info.getType() == pr.get("civ"):
					return info.getAdjective()
			return u"?"
		return GC.getPlayer(iPlayer).getCivilizationAdjective(0)
	except:
		_log("adjective")
		return u"?"

# ------------------------------------------------------------------------------------------------ 0. turn arithmetic


def speedPercent():
	GAME = GC.getGame()
	return GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()


def _ceilDiv(a, b):
	return -((-a) // b)


def travelTurns(iYears, iPct):
	"""Turns of the flight: ceil(years x speed / (YEARS_PER_TURN x 100)), at least TRAVEL_MIN."""
	n = _ceilDiv(iYears * iPct, D.YEARS_PER_TURN * 100)
	if n < D.TRAVEL_MIN:
		n = D.TRAVEL_MIN
	return n


def delayTurns(iLy100, iPct):
	"""Turns a message needs: ceil(light years x speed / (YEARS_PER_TURN x 100)), at least DELAY_MIN (integer: ly x 100)."""
	n = _ceilDiv(iLy100 * iPct, D.YEARS_PER_TURN * 100 * 100)
	if n < D.DELAY_MIN:
		n = D.DELAY_MIN
	return n


def stageOffsets(iPct=None):
	"""[0, foothold, settlement, daughter world]: turns after arrival, STAGE_MIN_GAP apart at least."""
	if iPct is None:
		iPct = speedPercent()
	out = [0]
	for y in D.STAGE_YEARS[1:]:
		n = _ceilDiv(y * iPct, D.YEARS_PER_TURN * 100)
		if n < 1:
			n = 1
		if n < out[-1] + D.STAGE_MIN_GAP:
			n = out[-1] + D.STAGE_MIN_GAP
		out.append(n)
	return out


def newsTurn(e, iStage, S=None):
	"""Game turn on which the news of stage iStage (1-4) of ledger entry e reaches home."""
	if S is None:
		S = stageOffsets()
	return e["L"] + e["T"] + S[iStage - 1] + e["D"]


def arrivalTurn(e):
	return e["L"] + e["T"]


def progressPermille(e, iTurn):
	"""How far along its way the ship is on iTurn (0-1000)."""
	n = (iTurn - e["L"]) * 1000 // max(1, e["T"])
	if n < 0:
		return 0
	if n > 1000:
		return 1000
	return n


def knownStage(e, iTurn, S=None):
	"""The highest stage whose news is home on iTurn (0 = none yet) - computed, independent of the pulse order."""
	if S is None:
		S = stageOffsets()
	n = 0
	while n < 4 and newsTurn(e, n + 1, S) <= iTurn:
		n += 1
	return n


def _feastTurns(iPct):
	n = D.FEAST_TURNS * iPct // 100
	if n < D.FEAST_MIN:
		n = D.FEAST_MIN
	return n


def _scaled(iTurns, iPct):
	n = iTurns * iPct // 100
	if n < 1:
		n = 1
	return n

# ------------------------------------------------------------------------------------------------ 1. the ships


def _ships():
	"""[ship dict] of D.SHIPS whose Departure Hall this game has (table order). XML only: once per session."""
	global _shipCache
	if _shipCache is None:
		out = []
		for row in D.SHIPS:
			(sKey, sStar, sKind, sUnit, sHall, sTech, iLy100, iYears, iCit, iCul, iCost, sNews, sUnitKey, sLy,
				iRed) = row
			iHall = _id("building", sHall)
			if iHall < 0:
				continue
			markers = []
			for n in range(1, 5):
				markers.append(_id("building", D.MARKER_PATTERN % (sKey, n)))
			out.append({"key": sKey, "star": sStar, "kind": sKind, "unit": _id("unit", sUnit), "hall": iHall,
				"tech": _id("tech", sTech), "ly100": iLy100, "years": iYears, "cit": iCit, "cul": iCul, "cost": iCost,
				"news": sNews, "ukey": sUnitKey, "ly": sLy, "red": iRed, "markers": markers})
		_shipCache = out
	return _shipCache


def _ship(sKey):
	for s in _ships():
		if s["key"] == sKey:
			return s
	return None


def ships():
	"""API: the ships of this game as dicts (key, star, kind, ly, years, cit, red, ...). Read only."""
	return list(_ships())

# ------------------------------------------------------------------------------------------------ 2. the record
# {"v": 1, "t0": turn of activation, "old": [teams that owned The Fleet Is Away at t0],
#  "p": {player: {"civ": civilization Type, "tm": team, "ships": {star key: entry}, "tech": {star key: turn the AI
#        first held the ship's technology}, "last": turn of the AI's last launch, "due": per mille of research owed}},
#  "gone": [parts of players whose slot was taken by another civilization, each with "id" = the old slot],
#  "bad": a record set aside as damaged (kept, never read)}
# entry = {"L": launch turn, "T": travel turns, "D": light delay, "st": highest stage handled (0-4),
#          optional "ai": 1 (rivals' launch), "seed": 1 (found at activation), "o": turn the owner was found gone}


def _sdk():
	import SdToolKit
	return SdToolKit


def _load():
	"""(usable, record): the stored record ({} if none), or (False, None) if SdToolKit cannot be used (logged once)."""
	try:
		rec = _sdk().sdGetGlobal(D.RECORD_MOD, D.RECORD_KEY)
	except:
		_log("record (SdToolKit)")
		return False, None
	if rec is None:
		rec = {}
	return True, rec


def _store(rec):
	_sdk().sdSetGlobal(D.RECORD_MOD, D.RECORD_KEY, rec)


def _validEntry(e):
	if not isinstance(e, dict):
		return False
	for k in ("L", "T", "D", "st"):
		if not _isInt(e.get(k)):
			return False
	if e["T"] < 1 or e["D"] < 1 or e["st"] < 0 or e["st"] > 4:
		return False
	return True


def _validPart(pr):
	if not isinstance(pr, dict):
		return False
	if not isinstance(pr.get("civ"), basestring):
		return False
	ships = pr.get("ships")
	if not isinstance(ships, dict):
		return False
	for k, e in ships.items():
		if not isinstance(k, basestring) or not _validEntry(e):
			return False
	tech = pr.get("tech", {})
	if not isinstance(tech, dict):
		return False
	for k, t in tech.items():
		if not _isInt(t):
			return False
	for k in ("last", "due", "tm"):
		if k in pr and not _isInt(pr[k]):
			return False
	return True


def _valid(rec):
	"""True for an empty record (not yet active) and for a sound one of VERSION."""
	try:
		if not isinstance(rec, dict):
			return False
		if not [k for k in rec.keys() if k != "bad"]:
			return True
		if rec.get("v") != D.VERSION or not _isInt(rec.get("t0")):
			return False
		old = rec.get("old")
		if not isinstance(old, list):
			return False
		for t in old:
			if not _isInt(t):
				return False
		parts = rec.get("p")
		if not isinstance(parts, dict):
			return False
		for k, pr in parts.items():
			if not _isInt(k) or not _validPart(pr):
				return False
		gone = rec.get("gone", [])
		if not isinstance(gone, list):
			return False
		for pr in gone:
			if not _validPart(pr) or not _isInt(pr.get("id")):
				return False
		return True
	except:
		return False


def _fleetTeams():
	"""Teams that own The Fleet Is Away now (round 8's marker; [] if round 8 is not installed)."""
	iFleet = _id("building", D.FLEET_AWAY)
	out = []
	if iFleet < 0:
		return out
	for i in range(GC.getMAX_PC_PLAYERS()):
		pPlayer, iTeam = _major(i)
		if pPlayer is None or iTeam in out:
			continue
		if GC.getTeam(iTeam).getBuildingCount(iFleet) > 0:
			out.append(iTeam)
	return out


def _activate(rec, iTurn):
	rec["v"] = D.VERSION
	rec["t0"] = iTurn
	rec["old"] = _fleetTeams()
	rec["p"] = {}
	rec["gone"] = []
	try:
		sys.stdout.write("HzVoyages: ledger activated on turn %d (old Fleet teams %s)\n" % (iTurn, rec["old"]))
	except:
		pass


def _activeRecord(iTurn):
	"""The record for the pulse: validated once per game turn, set aside and replaced if damaged, activated if new.
	None if SdToolKit cannot be used."""
	global _checked, _known
	ok, rec = _load()
	if not ok:
		return None
	bStore = False
	key = (iTurn, id(rec))
	if _checked != key:
		if not _valid(rec):
			_note("the stored ledger was damaged or of another version - set aside under 'bad', a fresh one is seeded "
				"from the Departure Halls")
			rec = {"bad": rec}
			bStore = True
		_known = None
	if not rec.get("v"):
		_activate(rec, iTurn)
		_known = None
		bStore = True
	if bStore:
		_store(rec)
	_checked = (iTurn, id(rec))
	return rec


def _peek():
	"""The record for readers (stories, the Landfall rule, the API): sound and active, else None. Writes nothing."""
	global _checked, _known
	ok, rec = _load()
	if not ok or not rec:
		return None
	iTurn = GC.getGame().getGameTurn()
	if _checked != (iTurn, id(rec)):
		if not _valid(rec):
			return None
		_checked = (iTurn, id(rec))
		_known = None					# another record object (a load): the star set is rebuilt from it
	if not rec.get("v"):
		return None
	return rec


def _allParts(rec):
	"""[(player id, part, in "gone")] of the record."""
	out = []
	keys = rec.get("p", {}).keys()
	keys.sort()
	for k in keys:
		out.append((k, rec["p"][k], False))
	for pr in rec.get("gone", []):
		out.append((pr["id"], pr, True))
	return out


def _knownStars(rec):
	global _known
	if _known is None:
		s = {}
		for iP, pr, bGone in _allParts(rec):
			for k in pr["ships"].keys():
				s[k] = 1
		_known = s
	return _known


def _part(rec, iPlayer, pPlayer, iTeam):
	"""(part, changed): the player's part, created as needed; a part of another civilization (slot reused) is moved to
	"gone" with its ships (they fly on as orphans) and a fresh one starts."""
	global _known
	parts = rec["p"]
	sCiv = _civType(pPlayer)
	pr = parts.get(iPlayer)
	if pr is not None and pr.get("civ") == sCiv:
		if pr.get("tm") != iTeam:
			pr["tm"] = iTeam
			return pr, True
		return pr, False
	if pr is not None:
		_retire(rec, iPlayer, pr, GC.getGame().getGameTurn())
	pr = {"civ": sCiv, "tm": iTeam, "ships": {}, "tech": {}, "last": -100000, "due": 0}
	parts[iPlayer] = pr
	_known = None
	return pr, True


def _retire(rec, iPlayer, pr, iTurn):
	"""The part of a civilization whose slot another civilization now holds leaves "p": with ships it moves to "gone"
	(they fly on as orphans, world news only), without ships it is dropped. (review r15-rev-py: shared by _part and
	the orphan step, so a reused slot whose new civilization never pulses is caught too.)"""
	global _known
	if rec["p"].get(iPlayer) is pr:
		del rec["p"][iPlayer]
	if pr.get("ships"):
		pr["id"] = iPlayer
		for e in pr["ships"].values():
			if not e.get("o"):
				e["o"] = max(1, iTurn)
		rec.setdefault("gone", []).append(pr)
	_known = None

# ------------------------------------------------------------------------------------------------ 3. finding the ships


def _cityWith(pPlayer, iBuilding):
	pCapital = pPlayer.getCapitalCity()
	if pCapital is not None and pCapital.hasBuilding(iBuilding):
		return pCapital
	for pCity in pPlayer.cities():
		if pCity.hasBuilding(iBuilding):
			return pCity
	return None


def turnOfYear(iYear, iHi):
	"""The LATEST game turn in [0, iHi] whose game year is <= iYear (0 if even turn 0 is later): the rule of
	HzCrescendo._turnsSince / HzAtlas._departureYear - never early, a few turns late at most where turns share a year."""
	GAME = GC.getGame()
	if iHi <= 0:
		return 0
	if GAME.getTurnYear(iHi) <= iYear:
		return iHi
	if GAME.getTurnYear(0) > iYear:
		return 0
	lo = 0
	hi = iHi			# year(lo) <= iYear < year(hi)
	while hi - lo > 1:
		mid = (lo + hi) // 2
		if GAME.getTurnYear(mid) <= iYear:
			lo = mid
		else:
			hi = mid
	return lo


def _launchTurn(pPlayer, iHall, iHi):
	"""Launch turn of a hall found now: from its build year (CyCity.getBuildingOriginalTime = the game YEAR the hall
	was put in), never later than iHi; iHi itself if the year is unknown."""
	if iHi < 0:
		iHi = 0
	pCity = _cityWith(pPlayer, iHall)
	if pCity is None:
		return iHi
	iYear = pCity.getBuildingOriginalTime(iHall)
	if iYear == MIN_INT:
		return iHi
	return turnOfYear(iYear, iHi)


def _newEntry(s, iLaunch, iPct):
	return {"L": iLaunch, "T": travelTurns(s["years"], iPct), "D": delayTurns(s["ly100"], iPct), "st": 0}


def _findHalls(rec, pr, iPlayer, pPlayer, iTurn, iPct):
	"""Step 2: a Departure Hall of a star nobody's ledger knows makes an entry. At most 12 stored-count calls; none once
	all twelve stars are known. True if the record changed."""
	known = _knownStars(rec)
	bChanged = False
	bSeed = rec["t0"] == iTurn
	for s in _ships():
		if s["key"] in known:
			continue
		if pPlayer.getBuildingCount(s["hall"]) <= 0:
			continue
		iHi = iTurn - 1
		if bSeed:
			iHi = iTurn
		e = _newEntry(s, _launchTurn(pPlayer, s["hall"], iHi), iPct)
		if bSeed:
			e["seed"] = 1
		pr["ships"][s["key"]] = e
		known[s["key"]] = 1
		bChanged = True
		try:
			sys.stdout.write("HzVoyages: player %d - ship for %s in the ledger, launched turn %d, T %d, D %d%s\n" % (
				iPlayer, s["key"], e["L"], e["T"], e["D"], (bSeed and " (found at activation)") or ""))
		except:
			pass
	return bChanged

# ------------------------------------------------------------------------------------------------ 4. stages, markers


def _removeEverywhere(pPlayer, iBuilding, pKeep=None):
	"""Take the building out of every city of the player (but pKeep)."""
	if pPlayer.getBuildingCount(iBuilding) <= 0:
		return
	for pCity in pPlayer.cities():
		if pKeep is not None and pCity.getID() == pKeep.getID():
			continue
		if pCity.hasBuilding(iBuilding):
			pCity.changeHasBuilding(iBuilding, False)


def _setMarker(pPlayer, s, iStage):
	"""Stage iStage of the colony: every other marker of the star leaves the player's cities, the stage's marker goes
	into the capital (none without a capital: the keep step gives it later). Markers missing from the game: skipped."""
	iWant = -1
	if iStage >= 1:
		iWant = s["markers"][iStage - 1]
	for m in s["markers"]:
		if m >= 0 and m != iWant:
			_removeEverywhere(pPlayer, m)
	if iWant < 0:
		return
	pCapital = pPlayer.getCapitalCity()
	if pCapital is None:
		return
	if not pCapital.hasBuilding(iWant):
		pCapital.changeHasBuilding(iWant, True)
	if pPlayer.getBuildingCount(iWant) > 1:
		_removeEverywhere(pPlayer, iWant, pCapital)		# a copy elsewhere would double the effects (review r15-rev-py)


def _tell(iPlayer, szText, iButton, pCity):
	iX = -1
	iY = -1
	if pCity is not None:
		iX = pCity.getX()
		iY = pCity.getY()
	szIcon = None
	if iButton >= 0:
		szIcon = GC.getBuildingInfo(iButton).getButton()
	iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	CyInterface().addMessage(iPlayer, False, D.MESSAGE_TIME, szText, None,
		InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT, szIcon, iColor, iX, iY, iX >= 0, iX >= 0)


def _newsRecipients(iOwner, iOwnerTeam):
	"""Players (not the owner) who may hear news naming the owner: alive, and on the owner's team or on a team that has
	met it (CyTeam.isHasMet, CyTeamInterface.cpp 134). A negative team hears nothing (isHasMet does not guard it)."""
	out = []
	if iOwnerTeam < 0:
		return out
	for i in range(GC.getMAX_PC_PLAYERS()):
		if i == iOwner:
			continue
		p = GC.getPlayer(i)
		if p is None or not p.isAlive():
			continue
		iT = p.getTeam()
		if iT < 0:
			continue
		if iT == iOwnerTeam or GC.getTeam(iT).isHasMet(iOwnerTeam):
			out.append(i)
	return out


def _worldNews(iOwner, iOwnerTeam, szText):
	"""A line to every living player (not the owner) whose team has met the owner's team, and one replay line."""
	iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	for i in range(GC.getMAX_PC_PLAYERS()):
		if i == iOwner:
			continue
		p = GC.getPlayer(i)
		if p is None or not p.isAlive():
			continue
		iT = p.getTeam()
		if iT < 0 or iOwnerTeam < 0:
			continue					# CyTeam.isHasMet does not guard a negative index
		if iT == iOwnerTeam or GC.getTeam(iT).isHasMet(iOwnerTeam):
			CyInterface().addMessage(i, False, D.MESSAGE_TIME, szText, None,
				InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT, None, iColor, -1, -1, False, False)
	GC.getGame().addReplayMessage(ReplayMessageTypes.REPLAY_MESSAGE_MAJOR_EVENT, iOwner, szText, -1, -1, iColor)


def _stages(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	"""Step 3: every stage whose news is home is handled: the marker, the burst, the feast at landfall, the messages.
	A ship two or more stages behind (a running game at activation, a return after removal) is caught up in one pulse:
	one marker (the last), the bursts of every stage passed, ONE summary message. True if the record changed."""
	S = stageOffsets(iPct)
	TR = CyTranslator()
	catch = []
	bChanged = False
	keys = pr["ships"].keys()
	keys.sort()
	for sKey in keys:
		e = pr["ships"][sKey]
		if e.get("o") or e["st"] >= 4:
			continue
		n = e["st"]
		due = []
		while n < 4 and newsTurn(e, n + 1, S) <= iTurn:
			n += 1
			due.append(n)
		if not due:
			continue
		e["st"] = n
		bChanged = True
		s = _ship(sKey)
		if s is None:
			continue						# a ship of a star this game does not have: the record only
		# review r15-rev-py: the research owed goes into the record at once (an engine failure further down used to
		# lose the bursts of every ship handled before it), and each ship's effects fail on their own
		iBurst = 0
		for k in due:
			iBurst += D.BURST_PERMILLE[k - 1]
		pr["due"] = pr.get("due", 0) + iBurst
		try:
			_setMarker(pPlayer, s, n)
			pCapital = pPlayer.getCapitalCity()
			if 1 in due and pCapital is not None:
				pCapital.changeHappinessTimer(_feastTurns(iPct))
		except:
			_log("stage marker / feast")
			pCapital = None
		iButton = s["markers"][n - 1]
		if iButton < 0:
			iButton = s["hall"]
		if len(due) > 1 or (e.get("seed") and rec["t0"] == iTurn):
			catch.append(u"%s (%s)" % (s["star"], TR.getText(D.STAGE_KEYS[n - 1], ())))
			newsLog.append((iTurn, iPlayer, sKey, n, "catchup"))
			try:
				szWorld = TR.getText(D.WORLD_KEYS[n - 1], (s["star"], _adjective(iPlayer, None)))
				GC.getGame().addReplayMessage(ReplayMessageTypes.REPLAY_MESSAGE_MAJOR_EVENT, iPlayer, szWorld, -1, -1,
					GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT"))
			except:
				_log("catch-up replay line")
			continue
		newsLog.append((iTurn, iPlayer, sKey, n, "news"))
		try:
			_tell(iPlayer, TR.getText(D.OWN_KEYS[n - 1], (s["star"], s["ly"])), iButton, pCapital)
			_worldNews(iPlayer, iTeam, TR.getText(D.WORLD_KEYS[n - 1], (s["star"], _adjective(iPlayer, None))))
		except:
			_log("stage messages")
	if catch:
		try:
			_tell(iPlayer, TR.getText(D.CATCHUP_KEY, (u", ".join(catch),)), -1, pPlayer.getCapitalCity())
		except:
			_log("catch-up message")
	if pr.get("due", 0) > 0:
		if _pay(pr, iPlayer, pPlayer, iTeam):
			bChanged = True
	return bChanged


def _pay(pr, iPlayer, pPlayer, iTeam):
	"""Pay the owed research (per mille of the current technology's cost, x RECEIVER_PERCENT with the Long Watch
	Receiver) into the technology being researched; with none, it stays owed. True if paid."""
	iTech = pPlayer.getCurrentResearch()
	if iTech < 0:
		return False
	pTeam = GC.getTeam(iTeam)
	iMult = 100
	iRec = _id("building", D.RECEIVER)
	if iRec >= 0 and pPlayer.getBuildingCount(iRec) > 0:
		iMult = D.RECEIVER_PERCENT
	iCost = pTeam.getResearchCost(iTech)
	iAmount = iCost * pr["due"] * iMult // 100000		# Python long arithmetic: no overflow here
	if iAmount > D.BURST_CAP:
		iAmount = D.BURST_CAP
	iRoom = INT_LIMIT - pTeam.getResearchProgress(iTech)
	if iAmount > iRoom:
		iAmount = iRoom
	if iAmount <= 0:
		pr["due"] = 0
		return True
	pTeam.changeResearchProgress(iTech, int(iAmount), iPlayer)
	pr["due"] = 0							# only after the payment went in (review r15-rev-py)
	try:
		TR = CyTranslator()
		_tell(iPlayer, TR.getText(D.BURST_KEY, (int(iAmount), GC.getTechInfo(iTech).getDescription())), -1, None)
	except:
		_log("burst message")
	return True


def _keep(pr, iPlayer, pPlayer):
	"""Step 4 (every KEEP_PERIOD turns): the capital holds exactly the marker of each colony's stage; a marker lost
	(capital moved, captured, razed) is given again, a copy elsewhere and an earlier stage's marker are taken away."""
	pCapital = None
	for sKey in pr["ships"].keys():
		e = pr["ships"][sKey]
		if e.get("o") or e["st"] < 1:
			continue
		s = _ship(sKey)
		if s is None:
			continue
		iWant = s["markers"][e["st"] - 1]
		for m in s["markers"]:
			if m < 0:
				continue
			if m != iWant:
				_removeEverywhere(pPlayer, m)
				continue
			if pCapital is None:
				pCapital = pPlayer.getCapitalCity()
				if pCapital is None:
					return				# no capital this turn: the next keep turn tries again
			if not pCapital.hasBuilding(m):
				pCapital.changeHasBuilding(m, True)
			if pPlayer.getBuildingCount(m) > 1:
				_removeEverywhere(pPlayer, m, pCapital)


def _orphans(rec, iTurn, iPct):
	"""Step 6 (once per game turn): ships whose owner is gone become orphans; their later stages are world news only
	(no marker, no burst) to everyone who had met the owner. True if the record changed."""
	bChanged = False
	S = None
	TR = None
	for iP, pr, bGone in _allParts(rec):
		bDead = bGone
		if not bGone:
			p = GC.getPlayer(iP)
			if p is None or not p.isAlive():
				bDead = True
			elif pr.get("civ") != _civType(p):
				# review r15-rev-py: the slot was taken by another civilization. _part only sees that on the new
				# civilization's own pulse, which never comes without Generation Ships: retire the part here.
				_retire(rec, iP, pr, iTurn)
				bGone = True
				bDead = True
				bChanged = True
		for sKey in pr["ships"].keys():
			e = pr["ships"][sKey]
			if bDead and not e.get("o"):
				e["o"] = max(1, iTurn)
				bChanged = True
			if not e.get("o"):
				continue					# a living owner's ship: its own pulse handles it
			if e["st"] >= 4:
				continue
			if S is None:
				S = stageOffsets(iPct)
			n = knownStage(e, iTurn, S)
			if n <= e["st"]:
				continue
			e["st"] = n
			bChanged = True
			s = _ship(sKey)
			if s is None:
				continue
			newsLog.append((iTurn, iP, sKey, n, "orphan"))
			if TR is None:
				TR = CyTranslator()
			try:
				sAdj = _adjective(iP, (bGone and pr) or None)
				_worldNews(iP, pr.get("tm", -1), TR.getText(D.WORLD_KEYS[n - 1], (s["star"], sAdj)))
			except:
				_log("orphan news")
	return bChanged

# ------------------------------------------------------------------------------------------------ 5. rivals


def _teamShips(rec, iTeam):
	"""Ships in the ledger of the living players of the team."""
	n = 0
	for iP, pr, bGone in _allParts(rec):
		if bGone or pr.get("tm") != iTeam:
			continue
		for e in pr["ships"].values():
			if not e.get("o"):
				n += 1
	return n


def humanNeed():
	"""The most Departure Halls any living team with a human seat still needs for The Fleet Is Away (0-FLEET_NEEDED)."""
	iNeed = 0
	seen = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		pPlayer, iTeam = _major(i)
		if pPlayer is None or iTeam in seen or not _humanSeat(pPlayer):
			continue
		seen.append(iTeam)
		pTeam = GC.getTeam(iTeam)
		iHave = 0
		for s in _ships():
			if pTeam.getBuildingCount(s["hall"]) > 0:
				iHave += 1
		n = D.FLEET_NEEDED - iHave
		if n > iNeed:
			iNeed = n
	return iNeed


def _humanTeams(iTurn):
	"""{team: 1} of the living teams with a human seat, found once per game turn (review r15-rev-py: the loop over
	all 40 player slots was made again by every AI on its launch turn)."""
	global _humanCache
	if _humanCache is None or _humanCache[0] != iTurn:
		teams = {}
		for i in range(GC.getMAX_PC_PLAYERS()):
			pPlayer, iT = _major(i)
			if pPlayer is not None and _humanSeat(pPlayer):
				teams[iT] = 1
		_humanCache = (iTurn, teams)
	return _humanCache[1]


def _humanMaking(teams, iUnit):
	"""True if a human team has the ship in a production queue (CyTeam.getUnitMaking, CyTeamInterface.cpp 39 ->
	CvTeam::getUnitMaking, CvTeam.cpp 2370). review r15-rev-py: CyGame.isUnitMaxedOut counts ships MADE only, so
	without this an AI could take a star whose ship a human is building and void the human's production."""
	for iT in teams.keys():
		if GC.getTeam(iT).getUnitMaking(iUnit) > 0:
			return True
	return False


def _humanNeedOf(teams):
	"""humanNeed() for the given human teams: their halls are counted on every call (12 stored counts per team), so a
	hall built or lost this turn counts at once."""
	iNeed = 0
	for iT in teams.keys():
		pTeam = GC.getTeam(iT)
		iHave = 0
		for s in _ships():
			if pTeam.getBuildingCount(s["hall"]) > 0:
				iHave += 1
		if D.FLEET_NEEDED - iHave > iNeed:
			iNeed = D.FLEET_NEEDED - iHave
	return iNeed


def freeStars():
	"""Stars whose ship nobody has built yet (CyGame.isUnitMaxedOut: iMaxGlobalInstances 1 counts units EVER made)."""
	GAME = GC.getGame()
	n = 0
	for s in _ships():
		if s["unit"] >= 0 and not GAME.isUnitMaxedOut(s["unit"], 0):
			n += 1
	return n


def _launchCity(pPlayer):
	"""The AI's largest city that is neither in disorder nor occupied (the Depart outcome's own tests)."""
	pBest = None
	iBest = -1
	for pCity in pPlayer.cities():
		if pCity.isDisorder() or pCity.isOccupation():
			continue
		n = pCity.getPopulation()
		if n > iBest:
			iBest = n
			pBest = pCity
	return pBest


def _rivals(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	"""Step 5 (an AI player's own pulse, every AI_PERIOD turns staggered by player id): launch the cheapest ship that
	passes every rule of PYTHON_SPEC_R15 section 6. True if the record changed."""
	if (iTurn + iPlayer) % D.AI_PERIOD != 0:
		return False
	humanTeams = _humanTeams(iTurn)
	if iTeam in humanTeams:
		return False
	GAME = GC.getGame()
	pTeam = GC.getTeam(iTeam)
	bChanged = False
	iLag = _scaled(D.AI_LAG, iPct)
	seen = pr.setdefault("tech", {})
	cand = []
	for s in _ships():
		if s["unit"] < 0 or s["tech"] < 0:
			continue
		if GAME.isUnitMaxedOut(s["unit"], 0) or not pTeam.isHasTech(s["tech"]):
			continue
		iSeen = seen.get(s["key"])
		if iSeen is None:
			iSeen = iTurn
			seen[s["key"]] = iTurn
			bChanged = True
		if iTurn - iSeen >= iLag and not _humanMaking(humanTeams, s["unit"]):
			cand.append((s["cost"], s["key"], s))
	if not cand:
		return bChanged
	if iTurn - pr.get("last", -100000) < _scaled(D.AI_GAP, iPct):
		return bChanged
	if _teamShips(rec, iTeam) >= D.AI_MAX_PER_TEAM:
		return bChanged
	if D.AI_RESERVE and freeStars() - 1 < _humanNeedOf(humanTeams):
		return bChanged
	pCity = _launchCity(pPlayer)
	if pCity is None:
		return bChanged
	cand.sort()
	iGold = pPlayer.getGold()
	for iCost, sKey, s in cand:
		if pCity.getPopulation() < s["cit"] + D.AI_POP_MARGIN:
			continue
		iPrice = pPlayer.getUnitProductionNeeded(s["unit"]) * D.AI_GOLD_PERCENT // 100
		if iGold < iPrice:
			continue
		if _launch(rec, pr, iPlayer, pPlayer, s, pCity, iPrice, iTurn, iPct):
			return True
		return bChanged
	return bChanged


def _launch(rec, pr, iPlayer, pPlayer, s, pCity, iPrice, iTurn, iPct):
	"""What the human Depart does (Horizons_AX / DV_CIV4UnitInfos.xml, OUTCOME_HZ_*_DEPART, line by line), for an AI:
	the ship is made (that takes the star for the whole world), the citizens leave, the food box is halved, the hall
	rises, the feast, the outcome's culture, the live news to the civilizations that have met it (patch 15.1); then gold, the ship is
	consumed (kill with delay, as CvUnit::doOutcomeMission does), and the ledger entry is written."""
	GAME = GC.getGame()
	pUnit = pPlayer.initUnit(s["unit"], pCity.getX(), pCity.getY(), UnitAITypes.NO_UNITAI,
		DirectionTypes.DIRECTION_SOUTH)
	if not GAME.isUnitMaxedOut(s["unit"], 0):
		_note("rivals: the ship %s was not counted after initUnit - no launch" % s["key"])
		if pUnit is not None:
			pUnit.kill(True, -1)
		return False
	# review r15-rev-py: from here the star is taken for the whole world (the unit count stays), so the ledger entry
	# and the kill must happen whatever fails below - else the star is lost to everyone and an idle ship stays behind
	pr["last"] = iTurn
	pr["ships"][s["key"]] = _newEntry(s, iTurn, iPct)
	pr["ships"][s["key"]]["ai"] = 1
	_knownStars(rec)[s["key"]] = 1
	launchLog.append((iTurn, iPlayer, s["key"]))
	try:
		pCity.changePopulation(-s["cit"])
		iHalf = pCity.growthThreshold() // 2
		if pCity.getFood() > iHalf:
			pCity.setFood(iHalf)
		if not pCity.hasBuilding(s["hall"]):
			pCity.changeHasBuilding(s["hall"], True)
		pCity.changeHappinessTimer(_feastTurns(iPct))
		pCity.changeCulture(iPlayer, s["cul"] * iPct // 100, True)
		pPlayer.changeGold(-iPrice)
	except:
		_log("rivals: the launch's effects")
	try:
		TR = CyTranslator()
		sText = TR.getText(s["news"], (pPlayer.getCivilizationAdjective(0), TR.getText(s["ukey"], ()), pCity.getName(),
			s["cit"], s["star"], s["ly"], s["years"]))
		iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
		# patch 15.1 (decision 24 F6): the line names the civilization, so only living players whose team has met the
		# launcher's team (and the launcher's own team mates) get it; the tab shows the others "an unknown power"
		for i in _newsRecipients(iPlayer, pPlayer.getTeam()):
			CyInterface().addMessage(i, False, 16, sText, None, 0, None, iColor, pCity.getX(), pCity.getY(), False,
				False)
	except:
		_log("rivals: departure news")
	try:
		if pUnit is not None:
			pUnit.kill(True, -1)
	except:
		_log("rivals: the ship's kill")
	try:
		sys.stdout.write("HzVoyages: rival launch - player %d sends the ship for %s from %s (turn %d, %d gold)\n" % (
			iPlayer, s["key"], pCity.getName(), iTurn, iPrice))
	except:
		pass
	return True

# ------------------------------------------------------------------------------------------------ 6. the pulse


def _pulse(iPlayer):
	global _orphanTurn
	GAME = GC.getGame()
	iTurn = GAME.getGameTurn()
	_newTurn(iTurn)
	if _memo.get(iPlayer) == iTurn:
		return					# done this game turn already (a second call: debug tools, WorldBuilder)
	_memo[iPlayer] = iTurn
	try:
		_hook()
	except:
		_log("hook")
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return
	rec = _activeRecord(iTurn)
	if rec is None:
		_note("SdToolKit unusable - the ledger cannot be kept")
		return
	iPct = speedPercent()
	bStore = False
	try:
		bStore = _gap(rec, iTurn)
	except:
		_log("gap")
	if _orphanTurn != iTurn:
		_orphanTurn = iTurn
		try:
			bStore = _orphans(rec, iTurn, iPct) or bStore
		except:
			_log("orphans")
			bStore = True
	try:
		pr, bChanged = _part(rec, iPlayer, pPlayer, iTeam)
		bStore = bChanged or bStore
	except:
		_log("player part")
		if bStore:
			_store(rec)
		return
	for name, step in (("halls", _stepHalls), ("stages", _stepStages), ("keep", _stepKeep), ("rivals", _stepRivals)):
		try:
			if step(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
				bStore = True
		except:
			_log(name)
			bStore = True
	if bStore:
		_store(rec)


def _gap(rec, iTurn):
	"""Record key "seen" = the last game turn a pulse ran. Once active, some player pulses every turn, so a jump of more
	than one turn means this module was absent (removed and installed again): a team that came to own The Fleet Is
	Away meanwhile was promised round 8's flat timer, so every team owning it now joins "old" (review r15-rev-py;
	PYTHON_SPEC 7 "never slower than the old rule for a team that already had The Fleet Is Away"). True if changed."""
	seen = rec.get("seen")
	if seen == iTurn:
		return False
	if _isInt(seen) and iTurn > seen + 1:
		old = rec.setdefault("old", [])
		for t in _fleetTeams():
			if t not in old:
				old.append(t)
				try:
					sys.stdout.write("HzVoyages: turns %d-%d without a pulse - team %d keeps round 8's Landfall timer\n"
						% (seen + 1, iTurn - 1, t))
				except:
					pass
	rec["seen"] = iTurn
	return True


def _stepHalls(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	return _findHalls(rec, pr, iPlayer, pPlayer, iTurn, iPct)


def _stepStages(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	return _stages(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct)


def _stepKeep(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	if (iTurn + iPlayer) % D.KEEP_PERIOD == 0:
		_keep(pr, iPlayer, pPlayer)
	return False


def _stepRivals(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct):
	if _humanSeat(pPlayer):
		return False
	return _rivals(rec, pr, iPlayer, pPlayer, iTeam, iTurn, iPct)


def pulse(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_LV_PULSE, argsList = (EventTriggeredData,): the ledger for the trigger's
	player, at most once per game turn. Always False - the trigger never fires."""
	t0 = _clock()
	try:
		_pulse(int(argsList[0].ePlayer))
	except:
		_log("pulse")
	_stat("pulse", t0)
	return False

# ------------------------------------------------------------------------------------------------ 7. the Landfall rule


def _hook():
	"""Put _ruleLandfall under "landfall" in HzCrescendo._RULES and remember round 8's own rule. Nothing happens when
	round 8 is not installed, has no _RULES or no "landfall" rule. Safe to call any number of times."""
	try:
		import HzCrescendo
	except:
		return
	rules = getattr(HzCrescendo, "_RULES", None)
	if not isinstance(rules, dict) or D.LANDFALL_RULE not in rules:
		return
	cur = rules[D.LANDFALL_RULE]
	if cur is _ruleLandfall:
		return
	orig = getattr(HzCrescendo, "_ruleLandfall", None)		# the file's own function, whatever the dict holds
	if orig is None and getattr(cur, "__module__", "") != __name__:
		orig = cur
	if orig is None or getattr(orig, "__module__", "") == __name__:
		return													# round 8's rule cannot be found: leave the dict alone
	_ORIG[0] = orig
	rules[D.LANDFALL_RULE] = _ruleLandfall


def _ruleLandfall(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""HzCrescendo calls this for a team that owns The Fleet Is Away (its own gate). Word of Landfall when the word of
	the team's first real arrival is home. A team in "old" (The Fleet Is Away before round 15 was active), a ledger
	that is not active or sound, and any error: round 8's own rule answers."""
	orig = _ORIG[0]
	try:
		rec = _peek()
		if rec is None or iTeam in rec.get("old", []):
			return orig(iPlayer, pPlayer, iTeam, pTeam, iGate)
		iTurn = GC.getGame().getGameTurn()
		S = stageOffsets()
		for iP, pr, bGone in _allParts(rec):
			if bGone:
				continue
			p = GC.getPlayer(iP)
			if p is None or not p.isAlive() or p.getTeam() != iTeam:
				continue
			for e in pr["ships"].values():
				if newsTurn(e, 1, S) <= iTurn:
					return True
		return False
	except:
		_log("Landfall rule")
		try:
			return orig(iPlayer, pPlayer, iTeam, pTeam, iGate)
		except:
			_log("round 8's Landfall rule")
			return False

# ------------------------------------------------------------------------------------------------ 8. stories


def _own(rec, iPlayer):
	pr = rec.get("p", {}).get(iPlayer)
	if pr is None:
		return []
	try:
		if pr.get("civ") != _civType(GC.getPlayer(iPlayer)):
			return []
	except:
		return []
	out = []
	keys = pr["ships"].keys()
	keys.sort()
	for k in keys:
		out.append((k, pr["ships"][k]))
	return out


def _fraction(e, iPermille):
	"""Turns after launch at which the ship has covered iPermille of its way."""
	return _ceilDiv(e["T"] * iPermille, 1000)


def _approachTurn(e):
	"""First Light: the ship is APPROACH_PERMILLE of its way along and the message it sent from there has come home
	(it crosses that share of the distance); always before the word of landfall."""
	n = e["L"] + _fraction(e, D.APPROACH_PERMILLE) + _ceilDiv(e["D"] * D.APPROACH_PERMILLE, 1000)
	iLast = e["L"] + e["T"] + e["D"] - 1
	if n > iLast:
		n = iLast
	return n


def _rApproach(rec, iPlayer, iTurn, sStar):
	for k, e in _own(rec, iPlayer):
		if k == sStar:
			return iTurn >= _approachTurn(e)
	return False


def _rCarrier(rec, iPlayer, iTurn, x):
	n = _scaled(D.CARRIER_TURNS, speedPercent())
	for k, e in _own(rec, iPlayer):
		if iTurn - e["L"] >= n:
			return True
	return False


def _rSilence(rec, iPlayer, iTurn, x):
	first = None
	for k, e in _own(rec, iPlayer):
		if first is None or e["L"] < first["L"]:
			first = e
	return first is not None and iTurn - first["L"] >= _fraction(first, D.SILENCE_PERMILLE)


def _rShield(rec, iPlayer, iTurn, x):
	for k, e in _own(rec, iPlayer):
		if iTurn - e["L"] >= _fraction(e, D.SHIELD_PERMILLE):
			return True
	return False


def _rTwoSkies(rec, iPlayer, iTurn, x):
	return len(_own(rec, iPlayer)) > 0


def _rWait(rec, iPlayer, iTurn, x):
	for k, e in _own(rec, iPlayer):
		if iTurn < arrivalTurn(e):
			return True
	return False


def _metTeam(iPlayer, iOtherTeam):
	iTeam = GC.getPlayer(iPlayer).getTeam()
	return iOtherTeam >= 0 and iOtherTeam != iTeam and GC.getTeam(iTeam).isHasMet(iOtherTeam)


def _rRivalSail(rec, iPlayer, iTurn, x):
	for iP, pr, bGone in _allParts(rec):
		if iP == iPlayer and not bGone:
			continue
		if pr["ships"] and _metTeam(iPlayer, pr.get("tm", -1)):
			return True
	return False


def _rStarTaken(rec, iPlayer, iTurn, x):
	pTeam = GC.getTeam(GC.getPlayer(iPlayer).getTeam())
	iTeam = GC.getPlayer(iPlayer).getTeam()
	for iP, pr, bGone in _allParts(rec):
		if pr.get("tm") == iTeam and not bGone:
			continue
		for k in pr["ships"].keys():
			s = _ship(k)
			if s is not None and s["tech"] >= 0 and pTeam.isHasTech(s["tech"]):
				return True
	return False


def _rOrphan(rec, iPlayer, iTurn, x):
	for iP, pr, bGone in _allParts(rec):
		if not _metTeam(iPlayer, pr.get("tm", -1)):
			continue
		for e in pr["ships"].values():
			if e.get("o") and e["o"] < arrivalTurn(e):
				return True
	return False


def _rQuietAir(rec, iPlayer, iTurn, x):
	S = stageOffsets()
	for k, e in _own(rec, iPlayer):
		if newsTurn(e, 1, S) <= iTurn:
			return True
	return False


def _rConversation(rec, iPlayer, iTurn, x):
	S = stageOffsets()
	best = None
	for k, e in _own(rec, iPlayer):
		s = _ship(k)
		if s is None or newsTurn(e, 1, S) > iTurn:
			continue
		if best is None or s["ly100"] < best[0]:
			best = (s["ly100"], e)
	if best is None:
		return False
	e = best[1]
	return iTurn >= newsTurn(e, 1, S) + D.CONVERSATION_FACTOR * e["D"]


def _rLastShip(rec, iPlayer, iTurn, x):
	known = _knownStars(rec)
	for s in _ships():
		if s["key"] not in known:
			return False
	return len(_ships()) > 0


_STORIES = {
	"EVENTTRIGGER_HZ_LP_CARRIER": (_rCarrier, None),
	"EVENTTRIGGER_HZ_LP_SILENCE": (_rSilence, None),
	"EVENTTRIGGER_HZ_LP_SHIELD": (_rShield, None),
	"EVENTTRIGGER_HZ_LP_TWO_SKIES": (_rTwoSkies, None),
	"EVENTTRIGGER_HZ_LP_WAIT": (_rWait, None),
	"EVENTTRIGGER_HZ_LP_RIVAL_SAIL": (_rRivalSail, None),
	"EVENTTRIGGER_HZ_LP_STAR_TAKEN": (_rStarTaken, None),
	"EVENTTRIGGER_HZ_LP_ORPHAN": (_rOrphan, None),
	"EVENTTRIGGER_HZ_LP_QUIET_AIR": (_rQuietAir, None),
	"EVENTTRIGGER_HZ_LP_CONVERSATION": (_rConversation, None),
	"EVENTTRIGGER_HZ_LP_LAST_SHIP": (_rLastShip, None),
}
for _row in D.SHIPS:
	_STORIES["EVENTTRIGGER_HZ_LS_%s_APPROACH" % _row[0]] = (_rApproach, _row[0])


def story(sTrigger, iPlayer):
	"""The story rule of the trigger Type for the player, answered from the record. False for an unknown trigger
	(logged once), without an active ledger, and on any error."""
	entry = _STORIES.get(sTrigger)
	if entry is None:
		_note("story: %s calls hzVoyagesStory but has no rule in HzVoyages._STORIES - it never fires" % sTrigger)
		return False
	rec = _peek()
	if rec is None:
		return False
	fn, arg = entry
	return bool(fn(rec, iPlayer, GC.getGame().getGameTurn(), arg))


def _triggerType(iTrigger):
	global _triggerTypes
	if _triggerTypes is None:
		table = {}
		for sType, i in _index("trigger").items():
			table[i] = sType
		_triggerTypes = table
	return _triggerTypes.get(iTrigger, "")


def storyCanDo(argsList):
	"""Trigger PythonCanDo hzVoyagesStory, argsList = (EventTriggeredData,). False on any error."""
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

# ------------------------------------------------------------------------------------------------ 9. API (read only)
# For the Voyages tab (batch LO), the Book and the bench. Nothing here writes the record or the game.


def turnYearText(iTurn):
	try:
		y = GC.getGame().getTurnYear(iTurn)
		if y < 0:
			return u"%d BC" % -y
		return u"AD %d" % y
	except:
		return u"turn %d" % iTurn


def ledger(iViewer=-1):
	"""[row dict] of every ship in the ledger, sorted by launch turn, for the viewer (a player id; -1 = all, unfiltered):
	key, star, kind, ly (text), ly100, years, owner (player id), team, rel ("own" / "team" / "met" / "unknown"),
	adj (owner's adjective; the UNKNOWN_KEY text when rel is "unknown"), L, T, D, arrive (turn), news (4 news turns),
	stage (the highest stage whose news is home now), next (turn of the next news, None after the last), progress
	(per mille of the way), ai, seed, orphan (0 / 1). [] without an active ledger or on any error."""
	out = []
	try:
		rec = _peek()
		if rec is None:
			return out
		iTurn = GC.getGame().getGameTurn()
		S = stageOffsets()
		iVTeam = -1
		if iViewer >= 0:
			iVTeam = GC.getPlayer(iViewer).getTeam()
		TR = CyTranslator()
		for iP, pr, bGone in _allParts(rec):
			iTm = pr.get("tm", -1)
			if iViewer < 0:
				rel = "met"
			elif iP == iViewer and not bGone:
				rel = "own"
			elif iTm == iVTeam and not bGone:
				rel = "team"
			elif iTm >= 0 and GC.getTeam(iVTeam).isHasMet(iTm):
				rel = "met"
			else:
				rel = "unknown"
			if rel == "unknown":
				adj = TR.getText(D.UNKNOWN_KEY, ())
			else:
				adj = _adjective(iP, (bGone and pr) or None)
			for k, e in pr["ships"].items():
				s = _ship(k)
				if s is None:
					continue
				news = []
				for n in range(1, 5):
					news.append(newsTurn(e, n, S))
				iStage = knownStage(e, iTurn, S)
				iNext = None
				if iStage < 4:
					iNext = news[iStage]
				orphan = 0
				if e.get("o"):
					orphan = 1
				out.append({"key": k, "star": s["star"], "kind": s["kind"], "ly": s["ly"], "ly100": s["ly100"],
					"years": s["years"], "owner": iP, "team": iTm, "rel": rel, "adj": adj, "L": e["L"], "T": e["T"],
					"D": e["D"], "arrive": arrivalTurn(e), "news": news, "stage": iStage, "next": iNext,
					"progress": progressPermille(e, iTurn), "ai": e.get("ai", 0), "seed": e.get("seed", 0),
					"orphan": orphan})
		out.sort(lambda a, b: cmp((a["L"], a["key"]), (b["L"], b["key"])))
	except:
		_log("ledger")
		return []
	return out


def stageName(iStage):
	"""The stage's name (1-4) in the player's language; u"" for 0."""
	if iStage < 1 or iStage > 4:
		return u""
	return CyTranslator().getText(D.STAGE_KEYS[iStage - 1], ())


def voyagesFacts(iPlayer):
	"""Book source (HzHistory.registerFacts): [(turn, clause)] - the player's own launches, words of landfall and
	daughter worlds, and those of the civilizations the player has met."""
	out = []
	try:
		for r in ledger(iPlayer):
			if r["rel"] == "unknown":
				continue
			d = {"kind": r["kind"], "star": r["star"], "ly": r["ly"], "years": r["years"], "civ": r["adj"]}
			if r["rel"] == "own":
				out.append((r["L"], D.BOOK_LAUNCH_OWN % d))
				if r["stage"] >= 1:
					out.append((r["news"][0], D.BOOK_LANDFALL_OWN % d))
				if r["stage"] >= 4:
					out.append((r["news"][3], D.BOOK_DAUGHTER_OWN % d))
			else:
				out.append((r["L"], D.BOOK_LAUNCH_OTHER % d))
				if r["stage"] >= 1:
					out.append((r["news"][0], D.BOOK_LANDFALL_OTHER % d))
				if r["stage"] >= 4:
					out.append((r["news"][3], D.BOOK_DAUGHTER_OTHER % d))
	except:
		_log("Book facts")
		return []
	return out


def report():
	"""Bench: one line per ledger entry, the STATS and the hook state."""
	lines = []
	for r in ledger(-1):
		lines.append("%s owner %d L %d T %d D %d stage %d next %s ai %d orphan %d" % (r["key"], r["owner"], r["L"],
			r["T"], r["D"], r["stage"], r["next"], r["ai"], r["orphan"]))
	lines.append("STATS %s hooked %s" % (STATS, _ORIG[0] is not None))
	return lines

# ------------------------------------------------------------------------------------------------ 10. BUG events


def onLoad(argsList):
	resetCaches()
	try:
		_hook()
	except:
		_log("hook on load")


def onGameStart(argsList):
	resetCaches()
	try:
		_hook()
	except:
		_log("hook at game start")


class HzVoyages:
	"""BUG <events module="HzVoyages"/>: created with the event manager (game start, and again after a Python reload)."""

	def __init__(self, eventManager):
		for ev, fn in (("OnLoad", onLoad), ("GameStart", onGameStart)):
			try:
				eventManager.addEventHandler(ev, fn)
			except:
				_log("register %s" % ev)
		try:
			_hook()
		except:
			_log("hook")
		try:
			import HzHistory
		except:
			HzHistory = None				# round 12 not installed: no Book (expected, not an error)
		if HzHistory is not None:
			try:
				# review r15-rev-py: after a Python reload the registry may still hold the old copy's function, and
				# registerFacts only refuses the same object - drop the old copy so the Book does not tell it twice
				src = getattr(HzHistory, "FACT_SOURCES", None)
				if isinstance(src, list):
					for fn in src[:]:
						if fn is not voyagesFacts and getattr(fn, "__name__", "") == "voyagesFacts" and \
								getattr(fn, "__module__", "") == __name__:
							src.remove(fn)
				if hasattr(HzHistory, "registerFacts"):
					HzHistory.registerFacts(voyagesFacts)
			except:
				_log("register the Book facts")
		try:
			import HzVoyagesScreen				# batch LO: the Voyages tab; absent until LO is installed
		except:
			HzVoyagesScreen = None
		if HzVoyagesScreen is not None:
			try:
				HzVoyagesScreen.register(eventManager)
			except:
				_log("register the Voyages tab")
