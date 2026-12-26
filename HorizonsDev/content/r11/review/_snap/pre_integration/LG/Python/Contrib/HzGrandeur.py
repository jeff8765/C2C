## HzGrandeur.py - Horizons pack, round 11 "Grandeur", batch LG: the Ages of Glory (a thread capstone proclaims an Age:
## a golden age for its builder and a proclamation to the world), the story pacer of the round-11 stories, and the
## prospectors of round 11 (the map resources of batch WM for a map made before them, placed a deposit at a time).
##
## Installed as Assets\Python\Contrib\HzGrandeur.py together with its generated tables HzGrandeurData.py (never edited
## by hand: HorizonsDev\staging\LG\_work\gen_lg.py). The only callers are the thin wrappers that
## HorizonsDev\staging\LG\_work\apply_core_patch_lg.py inserts into EntryPoints\CvRandomEventInterface.py (payload
## staging\LG\Python\wrappers_LG.py, fenced by "# horizons-grandeur begin" / "# horizons-grandeur end"):
##   hzGrandeurPulse       PythonCanDo of EVENTTRIGGER_HZ_LG_PULSE (iWeight -1): pulse() - ALWAYS False
##   hzGrandeurStoryTurn   PythonCanDo of the round-11 stories (batches EA EB EC): storyTurn()
##   hzGrandeurCanAsk / hzGrandeurCanSend / hzGrandeurDoSend / hzGrandeurDecline / hzGrandeurAskHelp
##                         EVENTTRIGGER_HZ_LG_SURVEYORS and its two events: canAsk / canSend / doSend / doDecline /
##                         getAskHelp (the one question before WM's resources are placed on a running map)
##
## THE PULSE (the route round 8 proved, HzCrescendo.pulse). The DLL tests every iWeight -1 trigger once per game turn
## for every player that is no NPC: CvPlayer::setTurnActive(true) -> doTurn() (CvPlayer.cpp 12271-12275) -> doEvents()
## (3844-3847) -> trigger() -> initTriggeredData(e, true) -> PythonCanDo (22641-22647, 21337-21343). The trigger never
## fires: pulse() always answers False. That is why it is not an event with a callback: a FIRED trigger opens the event
## popup for a human player (CvPlayer::trigger, 22852-22858) - and the Ages must come without any popup. A trigger that
## never fires is never marked fired, so it stays possible without bRecurring (isEventTriggerPossible 23066).
## Its OrPreReqs (the live column-25 technologies) keep it silent before the cut-off column. Under GAMEOPTION_NO_EVENTS
## doEvents returns at once (22617): no Age, no prospecting in such a game.
##
## AGES OF GLORY. A player that owns a thread capstone (D.CAPSTONES: rounds 7, 8 and 11) that it has not proclaimed yet
## proclaims ONE of them per game turn (table order): CyPlayer.changeGoldenAgeTurns(n) with n = the player's own golden-
## age length (CvPlayer::getGoldenAgeLength = GOLDEN_AGE_LENGTH x the game speed x the player's golden-age modifier,
## CvPlayer.cpp 9560-9563, CvGame.cpp 3167-3170) divided by AGE_DIVISOR, at least AGE_MIN_TURNS. From 0 the engine
## starts the golden age itself (CvPlayer::changeGoldenAgeTurns 9495-9558: yields, its own "golden age" message and
## replay line); a running one is extended by n. Then one message (CyInterface.addMessage, MESSAGE_TYPE_MAJOR_EVENT:
## the on-screen line and the turn log, never a popup) to every living player whose team has met the builder's team,
## the builder's own team with the length of the golden age and an arrow to the capstone, and one replay line.
## Remembered per civilization in ONE SdToolKit value ("Horizons", "grandeur"), pickled into the save by BugData, so it
## survives save and load; written only when something is proclaimed. A capstone built before round 11 was installed is
## found on the first pulse and proclaimed like a new one - one per player per turn, never a burst. Humans and AI alike.
## Without SdToolKit nothing is proclaimed (a proclamation that cannot be remembered would come again every turn).
## Cost per player per turn: one getBuildingCount per capstone of the game (a stored per-player count, CvPlayer.cpp -
## independent of the number of cities) and, only when one is owned, one dictionary lookup in the record.
##
## THE STORY PACER (DECISIONS_R11 11). Stateless: a story of D.STORIES (era, rank 0-5) may fire only on game turns with
## turn % STORY_PERIOD == (STORY_SPACING x rank + STORY_SHIFT) % STORY_PERIOD. The era window itself is the trigger's
## own XML (its technology and ObsoleteTechs), as in rounds 7 and 8. STORY_SHIFT 2: round 7's stories own the multiples
## of 8 (HzTapestry.storyTurn), round 8's 8r + 4 (HzCrescendo.storyTurn) - so no round-11 story shares their turns.
##
## THE PROSPECTORS (batch WM's prospect_WM.tsv and notes_WM.md "The running game"). The map resources of D.PROSPECT
## that had NO copy on the map when the pulse first looked (a map made before round 11; on a new map the engine has
## placed them and nothing is done or asked, ever). The map is read a slice of PROSPECT_CHUNK plots per turn (session
## memory; a reload reads it again), so no turn pays for a whole-map scan. Then the human player is ASKED once
## (EVENTTRIGGER_HZ_LG_SURVEYORS, round 9's form - coordinator's ruling; section 5); "not now" = nothing is ever placed;
## a game without a human seat places without a question. After "yes", ONE deposit per game turn in the whole game, in
## this order: (1) WM's guarantee - for every human player, once per resource of rule "human", on the first turn his
## team knows its reveal technology: if he has no copy in his cities' work radius, one EXTRA copy on a plot he owns
## there (unworked first, featureless first; the own range not applied, only no touching copy); no such ground: none;
## (2) WM's spread - while a resource is below its count, one copy first on each land mass / water body of SPREAD_AREA
## plots or more that has ground, the one with the most ground first; (3) uniform copies up to the engine's own count
## (round 7's _target = the engine's calculateNumBonusesToAdd, rolled once per game and kept in the record; the
## guarantee copies come on top). Never on a plot that holds a resource, an improvement or a city.
## Placement rules from round 7's HzTapestry (_bonusTerrains, _ranges, _target - called, not copied); the spacing test
## is this module's own because it must read the live map turns after the reading (round 7's works on a snapshot taken
## in the same callback).
##
## Multiplayer: every change to the game is a pure function of the game state, the XML and the synchronised random
## numbers (getSorenRandNum, drawn in doTurn on every machine alike). Session caches hold only what every machine
## computes identically.
##
## Defensive by design: every entry point catches its own exceptions, writes the FIRST failure of each to PythonErr.log
## and returns the safe default (pulse: False and nothing done; story: False - review LG 2026-11-28: an unpaced weight -1
## story fires on the first turn it can, so a failing pacer or a story missing from D.STORIES would let every such story
## of the player's era window come at once, a wall of popups; a story that never fires is the safe failure).
##
## Review LG (2026-11-28) also: a human seat under AI autoplay (isHumanDisabled) still counts as human (no "no human
## seat" placement without the question, no lost guarantee); a plot with a round-10 complementary improvement and no
## primary one counts as improved (CyPlot.hasAnyImprovement where the engine has it); a plot dropped from a resource's
## UNIFORM pool for spacing stays ground for the guarantee; a declined question is settled before the map is read; the
## session's map reading belongs to the loaded game's record (another game loaded at a later turn reads again).
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *
import HzGrandeurData as D

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
AGE_DIVISOR = 3				# an Age = a third of the player's golden-age length ...
AGE_MIN_TURNS = 4			# ... and never fewer turns than this
MESSAGE_TIME = 16
STORY_PERIOD = 48			# DECISIONS_R11 11: six stories per era, 8 turns apart
STORY_SPACING = 8
STORY_SHIFT = 2				# see the header: rounds 7 and 8 own the residues 0 and 4 modulo 8
PROSPECT_CHUNK = 2000		# plots read per turn while the prospectors map the world (Giant Sol: 14 turns)
PROSPECT_TRIES = 12			# candidate plots tried per turn before the turn is given up
SPREAD_AREA = 100			# WM: one copy first on each land mass / water body of at least this many plots
GUARANTEE_TRIES = 1			# WM 5: the guarantee is looked for once (the reveal moment); no ground = no copy ...
GUARANTEE_RETRY = 50		# ... (with more tries, they would come this many turns apart)
ASK_SHARE = (2, 3)			# WM 1: the question comes while at least two thirds of WM's resources have no copy
RECORD_MOD = "Horizons"		# SdToolKit mod id of the pack (HzCrescendo uses "crescendo" under it)
RECORD_KEY = "grandeur"		# the one stored value of this module
# radius-2 city plots (CvGlobals aiCityPlotX / aiCityPlotY, indices 1-20; HzFirmament.CITY_PLOT_DX / DY)
CITY_DX = (0, 1, 1, 1, 0, -1, -1, -1, 0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1)
CITY_DY = (1, 1, 0, -1, -1, -1, 0, 1, 2, 2, 1, 0, -1, -2, -2, -2, -1, 0, 1, 2)

# ---------------------------------------------------------------------------------------------------------- state
# Session memory only (the record in the save is section 1):
_errors = []			# entry points / notes logged once
_types = {}				# kind -> {Type: index} (XML only)
_memo = {}				# player -> game turn of its last pulse (the "done this turn" memo)
_lastTurn = None		# game turn last seen (smaller = another game was loaded: per-turn memory dropped)
_capCache = None		# [(building index, Type, thread text key)] of the capstones in this game - XML only
_storyTable = None		# trigger index -> slot of every round-11 story - XML only
_prospectTurn = None	# game turn of the last prospecting step (one per game turn)
_scan = None			# the prospectors' map reading, see _prospectScan
_bonusCache = None		# [(bonus, Type, guarantee rule)] of D.PROSPECT in this game - XML only
_waitTurn = None		# the turn in which another round's question gate was first seen holding (LG waits that turn)
_layers = None			# does CyPlot have hasAnyImprovement (round 10's engine)? - looked at once per session
ageLog = []				# (game turn, player, capstone Type, turns added, golden age was running) - tests / bench
prospectLog = []		# (game turn, bonus Type, x, y, "guarantee" / "area" / "more", owner of the plot) - tests / bench
# test switches (OFF in play; a bench scenario turns them on with setTestMode, as HzTapestry / HzFirmament)
TEST_ACTIVE_AS_HUMAN = False
TEST_FORCE_CHOICE = 0


def resetCaches():
	"""Forget everything this module remembers in the session (tests; harmless at any time)."""
	global _types, _memo, _lastTurn, _capCache, _storyTable, _prospectTurn, _scan, _bonusCache, _waitTurn, _layers
	_waitTurn = None
	_layers = None
	_types = {}
	_memo = {}
	_lastTurn = None
	_capCache = None
	_storyTable = None
	_prospectTurn = None
	_scan = None
	_bonusCache = None
	del ageLog[:]
	del prospectLog[:]


def _note(where):
	"""Log a condition (not an exception) once per session."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzGrandeur: %s - not logged again\n" % where)
	except:
		pass


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzGrandeur: %s failed (%s: %s) - safe default used; further failures of it are not logged\n"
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
		sys.stdout.write("HzGrandeur: %s\n" % line)
	except:
		pass


# Every Type of the tables is looked up in a name table built from the infos (one pass per kind and session), never
# with getInfoTypeForString: an unknown name asked that way writes into Xml_MissingTypes.log, and a Type of a batch
# that was left out of an install must simply be skipped.
_KINDS = {
	"building": ("getNumBuildingInfos", "getBuildingInfo"),
	"trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
	"terrain": ("getNumTerrainInfos", "getTerrainInfo"),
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


def _newTurn(iTurn):
	"""Drop the per-turn memory when the game turn runs backwards (another game, or an earlier save, was loaded)."""
	global _lastTurn, _memo, _prospectTurn, _scan
	if _lastTurn is not None and iTurn < _lastTurn:
		_memo = {}
		_prospectTurn = None
		_scan = None
	_lastTurn = iTurn

# ------------------------------------------------------------------------------------------------ 1. the record
# SdToolKit.sdGetGlobal("Horizons", "grandeur") = {"p": {player: {"civ": civilization Type, "ages": {capstone Type:
# game turn proclaimed}}}, "pr": {"set": [bonus Types missing at the first look], "t": {Type: copies wanted},
# "last": turn of the last deposit, "done": 0 / 1}}. BugData pickles it into the save (never CyGame.setScriptData).
# A player's part carries its civilization's Type: a slot taken over by another civilization starts afresh.


def _records():
	"""The stored record (a dict), or None if SdToolKit cannot be used (logged once)."""
	try:
		import SdToolKit
		rec = SdToolKit.sdGetGlobal(RECORD_MOD, RECORD_KEY)
		if rec is None:
			rec = {}
		return rec
	except:
		_log("records")
		return None


def _store(rec):
	import SdToolKit
	SdToolKit.sdSetGlobal(RECORD_MOD, RECORD_KEY, rec)


def _civType(pPlayer):
	iCiv = pPlayer.getCivilizationType()
	if iCiv < 0:
		return ""
	return GC.getCivilizationInfo(iCiv).getType()


def _playerPart(rec, iPlayer, pPlayer):
	"""The player's part of the record, created (and a part of another civilization replaced) as needed. The caller
	stores the record when it changes it."""
	parts = rec.get("p")
	if parts is None:
		parts = {}
		rec["p"] = parts
	sCiv = _civType(pPlayer)
	pr = parts.get(iPlayer)
	if pr is None or pr.get("civ") != sCiv:
		pr = {"civ": sCiv, "ages": {}}
		parts[iPlayer] = pr
	return pr

# ------------------------------------------------------------------------------------------------ 2. Ages of Glory


def _capstones():
	"""[(building index, Type, thread text key)] for the capstones of D.CAPSTONES that this game has, table order."""
	global _capCache
	if _capCache is None:
		table = _index("building")
		out = []
		for sType, sKey, iRound in D.CAPSTONES:
			i = table.get(sType, -1)
			if i >= 0:
				out.append((i, sType, sKey))
		_capCache = out
	return _capCache


def ageTurns(pPlayer):
	"""Turns of golden age an Age gives this player: its golden-age length / AGE_DIVISOR, at least AGE_MIN_TURNS."""
	iTurns = pPlayer.getGoldenAgeLength() // AGE_DIVISOR
	if iTurns < AGE_MIN_TURNS:
		iTurns = AGE_MIN_TURNS
	return iTurns


def _capstoneCity(pPlayer, iBuilding):
	"""The player's city that holds the building (capital first, then the others); None if none does."""
	pCapital = pPlayer.getCapitalCity()
	if pCapital is not None and pCapital.hasBuilding(iBuilding):
		return pCapital
	for pCity in pPlayer.cities():
		if pCity.hasBuilding(iBuilding):
			return pCity
	return None


def _proclaim(iPlayer, pPlayer, entry, iTurn):
	iBuilding, sType, sKey = entry
	iTurns = ageTurns(pPlayer)
	bRunning = pPlayer.getGoldenAgeTurns() > 0
	pPlayer.changeGoldenAgeTurns(iTurns)
	ageLog.append((iTurn, iPlayer, sType, iTurns, bRunning))
	_say("the Age of %s for player %d (%s): %d turns of golden age%s (turn %d)" % (sKey, iPlayer, sType, iTurns,
		(bRunning and " added to a running one") or "", iTurn))
	try:
		_announce(iPlayer, pPlayer, iBuilding, sKey, iTurns, bRunning)
	except:
		_log("announce")


def _announce(iPlayer, pPlayer, iBuilding, sKey, iTurns, bRunning):
	"""The proclamation: one line to every living player whose team has met the builder's team (the builder's own team
	with the length of its golden age and an arrow to the capstone), one replay line. Messages only - no popup."""
	TR = CyTranslator()
	szThread = TR.getText(sKey, ())
	szCiv = pPlayer.getCivilizationShortDescription(0)
	szAll = TR.getText("TXT_KEY_HZ_LG_AGE_PROCLAIMED", (szThread, szCiv))
	if bRunning:
		szOwn = szAll + u" " + TR.getText("TXT_KEY_HZ_LG_AGE_EXTENDED", (iTurns,))
	else:
		szOwn = szAll + u" " + TR.getText("TXT_KEY_HZ_LG_AGE_GOLDEN", (iTurns,))
	iX = -1
	iY = -1
	pCity = _capstoneCity(pPlayer, iBuilding)
	if pCity is not None:
		iX = pCity.getX()
		iY = pCity.getY()
	szIcon = GC.getBuildingInfo(iBuilding).getButton()
	iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	eMajor = InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT
	iTeam = pPlayer.getTeam()
	for iOther in range(GC.getMAX_PC_PLAYERS()):
		pOther = GC.getPlayer(iOther)
		if pOther is None or not pOther.isAlive():
			continue
		iTeamX = pOther.getTeam()
		if iOther == iPlayer:
			CyInterface().addMessage(iOther, False, MESSAGE_TIME, szOwn, None, eMajor, szIcon, iColor, iX, iY, iX >= 0,
				iX >= 0)
		elif iTeamX == iTeam:
			# a team mate: the proclamation with the arrow, but not "our golden age" - the golden age is the builder's
			CyInterface().addMessage(iOther, False, MESSAGE_TIME, szAll, None, eMajor, szIcon, iColor, iX, iY, iX >= 0,
				iX >= 0)
		elif iTeamX >= 0 and GC.getTeam(iTeamX).isHasMet(iTeam):
			CyInterface().addMessage(iOther, False, MESSAGE_TIME, szAll, None, eMajor, szIcon, iColor, -1, -1, False,
				False)
	GC.getGame().addReplayMessage(ReplayMessageTypes.REPLAY_MESSAGE_MAJOR_EVENT, iPlayer, szAll, iX, iY, iColor)


def _ages(iPlayer, pPlayer, iTurn):
	"""At most ONE proclamation per player per game turn (the first owned, unproclaimed capstone in table order)."""
	owned = []
	for entry in _capstones():
		if pPlayer.getBuildingCount(entry[0]) > 0:
			owned.append(entry)
	if not owned:
		return					# the usual answer: one stored count per capstone of the game
	rec = _records()
	if rec is None:
		_note("Ages: SdToolKit unusable - no Age is proclaimed (it could not be remembered)")
		return
	pr = _playerPart(rec, iPlayer, pPlayer)
	ages = pr["ages"]
	for entry in owned:
		if entry[1] in ages:
			continue
		ages[entry[1]] = iTurn		# remembered first: a failure in the proclamation never repeats it
		_store(rec)
		_proclaim(iPlayer, pPlayer, entry, iTurn)
		return


def _pulse(iPlayer):
	iTurn = GC.getGame().getGameTurn()
	_newTurn(iTurn)
	if _memo.get(iPlayer) == iTurn:
		return					# done this game turn already (a second call: debug tools, WorldBuilder)
	_memo[iPlayer] = iTurn
	if iPlayer < 0 or iPlayer >= GC.getMAX_PC_PLAYERS():
		return
	pPlayer = GC.getPlayer(iPlayer)
	if pPlayer is None or not pPlayer.isAlive() or pPlayer.isNPC():
		return
	try:
		_ages(iPlayer, pPlayer, iTurn)
	except:
		_log("Ages")
	try:
		_prospect(iTurn)
	except:
		_log("prospectors")


def pulse(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_LG_PULSE, argsList = (EventTriggeredData,): the Ages and the prospectors
	for the trigger's player, at most once per game turn. Always False - the trigger never fires."""
	try:
		_pulse(int(argsList[0].ePlayer))
	except:
		_log("pulse")
	return False


def agesReport(iPlayer):
	"""For tests and the bench: [(capstone Type, owned copies, game turn proclaimed or None)] of the player. Changes
	nothing; [] on any failure."""
	out = []
	try:
		pPlayer = GC.getPlayer(iPlayer)
		rec = _records()
		ages = {}
		if rec is not None:
			pr = rec.get("p", {}).get(iPlayer)
			if pr is not None and pr.get("civ") == _civType(pPlayer):
				ages = pr.get("ages", {})
		for i, sType, sKey in _capstones():
			out.append((sType, pPlayer.getBuildingCount(i), ages.get(sType)))
	except:
		_log("agesReport")
		return []
	return out

# ------------------------------------------------------------------------------------------------ 3. stories


def _stories():
	"""{trigger index: slot} of every story of D.STORIES that this game has. XML + table only: once per session."""
	global _storyTable
	if _storyTable is None:
		table = {}
		triggers = _index("trigger")
		for sType in D.STORIES.keys():
			i = triggers.get(sType, -1)
			if i < 0:
				continue
			iEra, iRank = D.STORIES[sType]
			table[i] = (STORY_SPACING * iRank + STORY_SHIFT) % STORY_PERIOD
		_storyTable = table
	return _storyTable


def storyTurn(argsList):
	"""Trigger PythonCanDo of the round-11 stories (hzGrandeurStoryTurn), argsList = (EventTriggeredData,). True only on
	the story's own slot (game turn % STORY_PERIOD == slot). A trigger that calls this but is not in the table (a story
	gen_lg.py could not place): False, its Type logged once - it never fires until the table holds it. On any error:
	False, logged once. (Review LG: rounds 7 and 8 answer True in both cases; for a weight -1 story that means it fires on
	the first turn it can, together with every other such story of the era window - a wall of popups. Never firing is
	the safe failure.)"""
	try:
		iTrigger = int(argsList[0].eTrigger)
		iSlot = _stories().get(iTrigger)
		if iSlot is None:
			sType = "trigger %d" % iTrigger
			try:
				sType = GC.getEventTriggerInfo(iTrigger).getType()
			except:
				pass
			_note("storyTurn: %s calls hzGrandeurStoryTurn but is not in HzGrandeurData.STORIES - it never fires (run "
				"gen_lg.py)" % sType)
			return False
		return GC.getGame().getGameTurn() % STORY_PERIOD == iSlot
	except:
		_log("storyTurn")
		return False

# ------------------------------------------------------------------------------------------------ 4. the prospectors
# The record part "pr": {"seen": [Types looked at], "set": [Types missing at the first look = the work], "ask": absent
# (not asked) / 1 (the human said yes) / 0 (declined: nothing is ever placed) / 2 (a game without a human seat), "t":
# {Type: copies wanted}, "last": turn of the last deposit, "done": 0 / 1 (the copies), "g": [guarantees settled
# "player Type"], "gr" / "gn": {key: retry turn / tries}, "gx": {Type: guarantee copies placed}, "gall": 0 / 1}.


def setTestMode(bActiveAsHuman=True, iForceChoice=0):
	"""Bench only (as HzTapestry / HzFirmament): the ACTIVE player is asked although the harness runs it as AI; with
	iForceChoice 2 choice 1 is not possible, so the AI takes choice 2."""
	global TEST_ACTIVE_AS_HUMAN, TEST_FORCE_CHOICE
	TEST_ACTIVE_AS_HUMAN = bActiveAsHuman
	TEST_FORCE_CHOICE = iForceChoice


def _isAsked(ePlayer):
	"""A human player - or, with the test switch, the active player."""
	if TEST_ACTIVE_AS_HUMAN and ePlayer == GC.getGame().getActivePlayer():
		return True
	pPlayer = GC.getPlayer(ePlayer)
	return pPlayer is not None and bool(pPlayer.isHuman())


def _isHumanSeat(ePlayer):
	"""A human player's seat, ALSO while C2C's AI autoplay runs it (CyPlayer.isHuman is False then: CvPlayer::isHumanPlayer
	without bCountDisabled, CvPlayer.h 154; isHumanDisabled is the autoplay flag, CyPlayer.cpp 153). Used where "is
	there a human" decides for good (a game without a human seat; the human's guarantee) - the question itself still
	goes only to a player who plays (_isAsked)."""
	if _isAsked(ePlayer):
		return True
	pPlayer = GC.getPlayer(ePlayer)
	return pPlayer is not None and bool(pPlayer.isHumanDisabled())


def _improved(pPlot):
	"""Any improvement on the plot: the primary one, or (round 10's engine, MAP_MULTIPLE_IMPROVEMENTS) a complementary
	one on a plot without a primary - CyPlot.hasAnyImprovement where the binding exists, else getImprovementType."""
	global _layers
	if _layers is None:
		_layers = hasattr(pPlot, "hasAnyImprovement")
	if _layers:
		return bool(pPlot.hasAnyImprovement())
	return pPlot.getImprovementType() >= 0


def _tapestry():
	"""Round 7's module (its placement helpers), or None when it cannot be imported."""
	try:
		import HzTapestry
		return HzTapestry
	except:
		return None


def _firmament():
	"""Round 9's module (the work radius of a city, its question's gate), or None."""
	try:
		import HzFirmament
		return HzFirmament
	except:
		return None


def _prospectBonuses():
	"""[(bonus, Type, guarantee rule)] of D.PROSPECT that stand in this game's map-resource list (iPlacementOrder
	> -1), table order. XML only: once per session."""
	global _bonusCache
	if _bonusCache is None:
		byType = {}
		for i in range(GC.getNumMapBonuses()):
			iBonus = GC.getMapBonus(i)
			info = GC.getBonusInfo(iBonus)
			if info is not None:
				byType[info.getType()] = iBonus
		out = []
		for sType, sRule in D.PROSPECT:
			if sType in byType:
				out.append((byType[sType], sType, sRule))
		_bonusCache = out
	return _bonusCache


def _prospectScan(lWork, HzT, st):
	"""The prospectors' reading of the map, PROSPECT_CHUNK plots per call (one call per game turn): for each resource
	of lWork the number of plots that can have it (canHaveBonus; cities included, as round 7 counts them), the
	candidate plots (no resource, no improvement, no city) with their area, the ground per area (candidates), and the
	areas that already hold a copy. A resource that has no copy and no plot inside its latitude limits is read once
	more without them (round 7's rule, WM 2): a second pass for those only. Returns the finished reading, or None while
	it is still reading. Session memory: after a reload it reads the map again.
	"cands" = the GROUND of a resource (a plot leaves it when it can no longer take the resource: a resource, an
	improvement, a city, canHaveBonus); "pool" = the plots the UNIFORM placement may still draw (a plot also leaves it
	when it fails the spacing) - the guarantee (own range not applied) and the question's view read the ground.
	The reading belongs to the record part st of the game it was made in (BugData unpickles a new record object for
	every loaded game): another game - also one loaded at a later turn - is read afresh."""
	global _scan
	MAP = GC.getMap()
	key = (MAP.numPlots(), MAP.getGridWidth(), MAP.getGridHeight(), tuple([b[0] for b in lWork]))
	if _scan is None or _scan["key"] != key or _scan["owner"] is not st:
		elig = {}
		cands = {}
		ground = {}
		has = {}
		for iBonus, sType, sRule in lWork:
			elig[iBonus] = 0
			cands[iBonus] = []
			ground[iBonus] = {}
			has[iBonus] = {}
		_scan = {"key": key, "next": 0, "n": MAP.numPlots(), "w": MAP.getGridWidth(), "h": MAP.getGridHeight(),
			"wrapX": MAP.isWrapX(), "wrapY": MAP.isWrapY(), "byTerrain": _byTerrain(lWork, HzT), "elig": elig,
			"cands": cands, "ground": ground, "has": has, "areaOf": {}, "size": {}, "nolat": {}, "pass": 1,
			"done": False, "owner": st, "pool": {}}
	if _scan["done"]:
		return _scan
	iStart = _scan["next"]
	iEnd = iStart + PROSPECT_CHUNK
	if iEnd > _scan["n"]:
		iEnd = _scan["n"]
	byTerrain = _scan["byTerrain"]
	elig = _scan["elig"]
	cands = _scan["cands"]
	ground = _scan["ground"]
	has = _scan["has"]
	areaOf = _scan["areaOf"]
	bNoLat = _scan["pass"] == 2
	for iIndex in range(iStart, iEnd):
		pPlot = MAP.plotByIndex(iIndex)
		iHere = pPlot.getBonusType(-1)
		if iHere >= 0:
			if iHere in has and not bNoLat:
				has[iHere][pPlot.getArea()] = 1		# a copy that stands: its area needs no "first on the area"
			continue
		lHere = byTerrain.get(pPlot.getTerrainType())
		if not lHere:
			continue
		bFree = None
		for iBonus in lHere:
			if pPlot.canHaveBonus(iBonus, bNoLat):
				elig[iBonus] += 1
				if bFree is None:
					bFree = not pPlot.isCity() and not _improved(pPlot)
					if bFree and iIndex not in areaOf:
						areaOf[iIndex] = pPlot.getArea()
				if bFree:
					cands[iBonus].append(iIndex)
					iArea = areaOf[iIndex]
					ground[iBonus][iArea] = ground[iBonus].get(iArea, 0) + 1
	_scan["next"] = iEnd
	if iEnd < _scan["n"]:
		return None
	if _scan["pass"] == 1:
		lAgain = []
		for entry in lWork:
			if elig[entry[0]] == 0 and MAP.getNumBonuses(entry[0]) == 0:
				lAgain.append(entry)
				_scan["nolat"][entry[0]] = 1
		if lAgain:
			_scan["pass"] = 2
			_scan["next"] = 0
			_scan["byTerrain"] = _byTerrain(lAgain, HzT)
			return None
	_scan["done"] = True
	for iBonus in cands.keys():
		_scan["pool"][iBonus] = list(cands[iBonus])
	return _scan


def _byTerrain(lWork, HzT):
	byTerrain = {}
	for iBonus, sType, sRule in lWork:
		for iTerrain in HzT._bonusTerrains(iBonus):
			if iTerrain in byTerrain:
				byTerrain[iTerrain].append(iBonus)
			else:
				byTerrain[iTerrain] = [iBonus]
	return byTerrain


def _areaSize(scan, iArea):
	"""Plots of an area (CyArea.getNumTiles), once per area and session."""
	n = scan["size"].get(iArea)
	if n is None:
		n = GC.getMap().getArea(iArea).getNumTiles()
		scan["size"][iArea] = n
	return n


def _spacingOk(scan, pPlot, iIndex, iBonus, iClass, iClassRange, iRange):
	"""CvMapGenerator::canPlaceBonusAt's spacing on the LIVE map, on the plot's area only: no resource of the same class
	within the class range, no copy of this resource within iRange (the larger of class and own range)."""
	iReach = iRange
	if iClassRange > iReach:
		iReach = iClassRange
	if iReach <= 0:
		return True
	MAP = GC.getMap()
	iW = scan["w"]
	iH = scan["h"]
	x = iIndex % iW
	y = iIndex // iW
	iArea = pPlot.getArea()
	for dy in range(-iReach, iReach + 1):
		yy = y + dy
		if yy < 0 or yy >= iH:
			if not scan["wrapY"]:
				continue
			yy = yy % iH
		for dx in range(-iReach, iReach + 1):
			xx = x + dx
			if xx < 0 or xx >= iW:
				if not scan["wrapX"]:
					continue
				xx = xx % iW
			if xx == x and yy == y:
				continue
			pOther = MAP.plot(xx, yy)
			iOther = pOther.getBonusType(-1)
			if iOther < 0:
				continue
			iDist = dx
			if iDist < 0:
				iDist = -iDist
			if dy > iDist:
				iDist = dy
			elif -dy > iDist:
				iDist = -dy
			bClash = False
			if iOther == iBonus and iDist <= iRange:
				bClash = True
			elif iClassRange > 0 and iDist <= iClassRange and (iOther == iBonus or
					GC.getBonusInfo(iOther).getBonusClassType() == iClass):
				bClash = True
			if bClash and pOther.getArea() == iArea:
				return False
	return True


def _plotOk(scan, iIndex, iBonus, ranges):
	"""May the resource be put on this plot NOW: no resource, no improvement, no city, canHaveBonus (without the
	latitude limits for a resource read in the second pass), the spacing, and the iMinLandPercent rule of a water plot
	(as round 7's _placeBonus). The CyPlot, or None."""
	return _plotTest(scan, iIndex, iBonus, ranges)[0]


def _plotTest(scan, iIndex, iBonus, ranges):
	"""(CyPlot, 0) if the resource may be put on this plot now; (None, 1) if the plot can no longer take it at all (it
	leaves the resource's ground); (None, 2) if only the spacing or the land share refuses it (it stays ground)."""
	pPlot = GC.getMap().plotByIndex(iIndex)
	if pPlot.getBonusType(-1) >= 0 or pPlot.isCity() or _improved(pPlot):
		return None, 1
	if not pPlot.canHaveBonus(iBonus, iBonus in scan["nolat"]):
		return None, 1
	iClass, iClassRange, iRange = ranges
	if not _spacingOk(scan, pPlot, iIndex, iBonus, iClass, iClassRange, iRange):
		return None, 2
	iMinLand = GC.getBonusInfo(iBonus).getMinLandPercent()
	if iMinLand > 0 and pPlot.isWater():
		MAP = GC.getMap()
		if MAP.getNumBonusesOnLand(iBonus) * 100 // (MAP.getNumBonuses(iBonus) + 1) < iMinLand:
			return None, 2
	return pPlot, 0


def _takeFrom(scan, iBonus, lPool, ranges, GAME):
	"""Draw plots of lPool (indices) at random until one passes the test (at most PROSPECT_TRIES); a plot that fails
	leaves the resource's uniform pool for good, and its ground too when it can no longer take the resource at all
	(review LG: a plot refused only by the uniform spacing stays ground for the human's guarantee, whose own range is
	not applied). Returns (index, CyPlot) or None."""
	cands = scan["cands"][iBonus]
	pool = scan["pool"][iBonus]
	lFree = list(lPool)
	iTries = 0
	while lFree and iTries < PROSPECT_TRIES:
		iTries += 1
		iIndex = lFree.pop(GAME.getSorenRandNum(len(lFree), "HzGrandeur prospect"))
		pPlot, iWhy = _plotTest(scan, iIndex, iBonus, ranges)
		if pPlot is not None:
			return iIndex, pPlot
		if iIndex in pool:
			pool.remove(iIndex)
		if iWhy == 1 and iIndex in cands:
			cands.remove(iIndex)
	return None


def _workRadius(scan, pPlayer):
	"""{plot index: CyCity} of the work radius of the player's cities, city plots left out: round 9's
	HzFirmament._cityPlots (radius 1 for a city without culture or under "larger cities" unless it works a farther
	ring, radius 2 / 3 when it does - CvCity::getNumCityPlots has no binding); without HzFirmament radius 1, the radius
	every city has."""
	HzF = _firmament()
	iW = scan["w"]
	iH = scan["h"]
	out = {}
	for pCity in pPlayer.cities():
		lIdx = None
		if HzF is not None:
			try:
				lIdx = HzF._cityPlots(pCity, scan)
			except:
				_log("prospectors: work radius")
				lIdx = None
		if lIdx is None:
			lIdx = []
			x = pCity.getX()
			y = pCity.getY()
			for k in range(8):
				xx = x + CITY_DX[k]
				yy = y + CITY_DY[k]
				if xx < 0 or xx >= iW:
					if not scan["wrapX"]:
						continue
					xx = xx % iW
				if yy < 0 or yy >= iH:
					if not scan["wrapY"]:
						continue
					yy = yy % iH
				lIdx.append(yy * iW + xx)
		for j in lIdx:
			if j not in out:
				out[j] = pCity
	return out


def _guaranteePlot(scan, iBonus, iPlayer, radius, iClass, GAME):
	"""WM 5: (index, CyPlot) of the guarantee copy in the player's work radius, or None. Only a candidate plot he owns;
	unworked plots first, then worked ones; inside each group plots without a feature first; random among equals. The
	own range is NOT applied - the copy may only not touch another copy of the same resource (range 1); the class
	range (0 for WM's MISC / SEAFOOD) still is."""
	MAP = GC.getMap()
	tiers = [[], [], [], []]
	for j in scan["cands"][iBonus]:
		pCity = radius.get(j)
		if pCity is None:
			continue
		pPlot = MAP.plotByIndex(j)
		if pPlot.getOwner() != iPlayer:
			continue
		k = 0
		if pCity.isWorkingPlot(pPlot):
			k = 2
		if pPlot.getFeatureType() >= 0:
			k += 1
		tiers[k].append(j)
	ranges = (iClass, 0, 1)
	for lTier in tiers:
		while lTier:
			j = lTier.pop(GAME.getSorenRandNum(len(lTier), "HzGrandeur guarantee"))
			pPlot = _plotOk(scan, j, iBonus, ranges)
			if pPlot is not None:
				return j, pPlot
	return None


def _hasCopyIn(iBonus, iPlayer, radius):
	"""Does a copy of the resource stand on a plot the player owns inside the work radius of one of his cities?"""
	return iBonus in _radiusCopies(iPlayer, radius)


def _radiusCopies(iPlayer, radius):
	"""{resource: 1} of the resources standing on plots the player owns in his work radius - ONE pass over the radius
	(review LG: _hasCopyIn read the whole radius again for every resource due; 14 resources due in one turn of a
	160-city empire were about 14 x 3 x 3,000 engine calls)."""
	out = {}
	MAP = GC.getMap()
	for j in radius.keys():
		pPlot = MAP.plotByIndex(j)
		iHere = pPlot.getBonusType(-1)
		if iHere >= 0 and pPlot.getOwner() == iPlayer:
			out[iHere] = 1
	return out


def _guarantee(scan, st, lWork, iTurn, GAME):
	"""WM 5, the first-copy guarantee for the human player, where honest: for every living human player and every
	resource of rule "human", ONCE per game, on the first turn on which his team knows the resource's reveal technology
	(after the question was answered yes): if no copy stands on a plot he owns in his cities' work radius, one EXTRA
	copy there (_guaranteePlot); no such ground: nothing (WM: "no forest on the steppe") - tried GUARANTEE_TRIES times,
	GUARANTEE_RETRY turns apart. Returns (entry, (index, CyPlot), CyCity, key) or None; sets st["gall"] when no human
	player has an open guarantee left."""
	bOpen = False
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive() or not _isHumanSeat(iPlayer):
			continue
		pTeam = GC.getTeam(pPlayer.getTeam())
		radius = None
		copies = None
		for entry in lWork:
			iBonus, sType, sRule = entry
			if sRule != "human":
				continue
			key = "%d %s" % (iPlayer, sType)
			if key in st["g"]:
				continue
			if not scan["cands"][iBonus]:
				st["g"].append(key)			# no candidate plot anywhere on this map: nothing honest to give
				continue
			bOpen = True
			if st["gr"].get(key, -1) > iTurn:
				continue
			iTech = GC.getBonusInfo(iBonus).getTechReveal()
			if iTech >= 0 and not pTeam.isHasTech(iTech):
				continue
			if radius is None:
				radius = _workRadius(scan, pPlayer)
				copies = _radiusCopies(iPlayer, radius)
			if iBonus in copies:
				st["g"].append(key)			# he has one already: nothing to guarantee
				continue
			got = _guaranteePlot(scan, iBonus, iPlayer, radius,
				GC.getBonusInfo(iBonus).getBonusClassType(), GAME)
			if got is not None:
				return entry, got, radius[got[0]], key
			n = st["gn"].get(key, 0) + 1
			st["gn"][key] = n
			if n >= GUARANTEE_TRIES:
				st["g"].append(key)			# his land has no ground for it: settled without a copy
			else:
				st["gr"][key] = iTurn + GUARANTEE_RETRY
	if not bOpen:
		st["gall"] = 1
	return None


def _spreadPick(scan, lWork, targets, gx):
	"""WM 4: per resource (table order) while it is below its count: one copy first on each area (land mass or water
	body) of at least SPREAD_AREA plots that has ground and no copy yet, the area with the most ground first. Returns
	(entry, [candidate indices on that area]) or None."""
	MAP = GC.getMap()
	areaOf = scan["areaOf"]
	for entry in lWork:
		iBonus = entry[0]
		if MAP.getNumBonuses(iBonus) - gx.get(entry[1], 0) >= targets[entry[1]]:
			continue						# "until the target is used"
		has = scan["has"][iBonus]
		ground = scan["ground"][iBonus]
		areas = []
		for iArea in ground.keys():
			if ground[iArea] > 0 and iArea not in has and _areaSize(scan, iArea) >= SPREAD_AREA:
				areas.append((-ground[iArea], iArea))
		areas.sort()
		for negN, iArea in areas:
			lPool = []
			for j in scan["pool"][iBonus]:
				if areaOf.get(j) == iArea:
					lPool.append(j)
			if lPool:
				return entry, lPool
			ground[iArea] = 0			# its ground is used up (taken or dropped)
	return None


def _report(iBonus, pPlot, pCity):
	"""One message to the owner of the plot, if its team can see the resource (reveal technology) and has revealed
	the plot; nothing for anyone else (no knowledge is handed out)."""
	iOwner = pPlot.getOwner()
	if iOwner < 0:
		return
	pOwner = GC.getPlayer(iOwner)
	if pOwner is None or not pOwner.isAlive():
		return
	iTeam = pOwner.getTeam()
	info = GC.getBonusInfo(iBonus)
	iTech = info.getTechReveal()
	if iTech >= 0 and not GC.getTeam(iTeam).isHasTech(iTech):
		return
	if not pPlot.isRevealed(iTeam, False):
		return
	TR = CyTranslator()
	if pCity is not None and pCity.getOwner() == iOwner:
		szText = TR.getText("TXT_KEY_HZ_LG_PROSPECT_NEAR", (info.getDescription(), pCity.getName()))
	else:
		szText = TR.getText("TXT_KEY_HZ_LG_PROSPECT_LAND", (info.getDescription(),))
	CyInterface().addMessage(iOwner, False, MESSAGE_TIME, szText, None, InterfaceMessageTypes.MESSAGE_TYPE_INFO,
		info.getButton(), GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT"), pPlot.getX(), pPlot.getY(), True, True)


def _noHumanSeat():
	"""True in a game without a living human player (an AI-only game: its AIs get the resources without a question)."""
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is not None and pPlayer.isAlive() and _isHumanSeat(iPlayer):
			return False
	return True


def _prospect(iTurn):
	"""One step of the prospectors per game turn (the first pulse of the turn does it)."""
	global _prospectTurn
	if not D.PROSPECT or _prospectTurn == iTurn:
		return
	_prospectTurn = iTurn
	lAll = _prospectBonuses()
	if not lAll:
		return
	rec = _records()
	if rec is None:
		return
	MAP = GC.getMap()
	st = rec.get("pr")
	if st is None:
		st = {"seen": [], "set": [], "t": {}, "last": -1, "done": 1, "g": [], "gr": {}, "gn": {}, "gx": {}, "gall": 1}
	for k, v in (("g", []), ("gr", {}), ("gn", {}), ("gx", {}), ("gall", 1)):
		if k not in st:
			st[k] = v
	seen = st["seen"]
	lNew = []
	for entry in lAll:
		if entry[1] not in seen:
			lNew.append(entry)
	if lNew:
		# the first look at a resource: missing now = the work; one that stands on the map is left alone for good
		# (on a new map the engine has placed them all, and nothing is ever done or asked)
		nMissing = 0
		for iBonus, sType, sRule in lNew:
			seen.append(sType)
			if MAP.getNumBonuses(iBonus) == 0:
				st["set"].append(sType)
				st["done"] = 0
				if sRule == "human":
					st["gall"] = 0
				nMissing += 1
		rec["pr"] = st
		_store(rec)
		_say("prospectors: %d of %d new map resources looked at have no copy on the map%s" % (nMissing, len(lNew),
			(not nMissing and " - nothing to do for them") or ""))
	if st.get("done") and st.get("gall"):
		return					# the usual answer once the work is done (or on a map that had them, or declined)
	GAME = GC.getGame()
	if GAME.GetWorldBuilderMode():
		return
	if st.get("last", -1) == iTurn:
		return					# a deposit was placed this turn already (a reload in the same turn)
	if st.get("ask") == 0:
		st["done"] = 1
		st["gall"] = 1
		_store(rec)
		return					# declined: nothing is ever placed (settled before any map reading - review LG)
	HzT = _tapestry()
	if HzT is None:
		_note("prospectors: round 7's HzTapestry cannot be imported - nothing is placed")
		return
	lWork = []
	for entry in lAll:
		if entry[1] in st["set"]:
			lWork.append(entry)
	scan = _prospectScan(lWork, HzT, st)
	if scan is None:
		return					# still reading the map (read-only: the question needs the reading too)
	if "ask" not in st:
		if not _noHumanSeat():
			return				# nothing is placed before the human player has answered the question
		st["ask"] = 2
		_store(rec)
		_say("prospectors: a game without a human seat - no question, the resources are placed")
	iWorldSize = int(MAP.getWorldSize())
	targets = st["t"]
	bChanged = False
	for iBonus, sType, sRule in lWork:
		if sType not in targets:
			# the engine's count, rolled once per game (getRandAppearance draws the map random numbers - here in doTurn,
			# on every machine alike) and kept in the record
			targets[sType] = HzT._target(iBonus, scan["elig"][iBonus], iWorldSize)
			bChanged = True
	# 1. a due guarantee of a human player, 2. the spread (one per area while below the count), 3. the resource
	# furthest below its count (the guarantee copies come on top of the count)
	got = None
	pCity = None
	sWhat = None
	entry = None
	if not st.get("gall"):
		hit = _guarantee(scan, st, lWork, iTurn, GAME)
		bChanged = True
		if hit is not None:
			entry, got, pCity, key = hit
			sWhat = "guarantee"
			st["g"].append(key)
			st["gx"][entry[1]] = st["gx"].get(entry[1], 0) + 1
	if got is None and not st.get("done"):
		pick = _spreadPick(scan, lWork, targets, st["gx"])
		if pick is not None:
			entry = pick[0]
			sWhat = "area"
			got = _takeFrom(scan, entry[0], pick[1], HzT._ranges(entry[0], iWorldSize), GAME)
		else:
			iBest = 0
			for e in lWork:
				iShort = targets[e[1]] - (MAP.getNumBonuses(e[0]) - st["gx"].get(e[1], 0))
				if iShort > iBest and scan["pool"][e[0]]:
					iBest = iShort
					entry = e
			if entry is None:
				st["done"] = 1
				_store(rec)
				counts = []
				for iBonus, sType, sRule in lWork:
					counts.append("%s %d/%d" % (sType, MAP.getNumBonuses(iBonus), targets[sType]))
				_say("prospectors: copies done - %s" % ", ".join(counts))
				return
			sWhat = "more"
			got = _takeFrom(scan, entry[0], scan["pool"][entry[0]], HzT._ranges(entry[0], iWorldSize), GAME)
	if got is None:
		if bChanged:
			_store(rec)
		return					# nothing passed this turn: the failed plots are dropped, another turn tries again
	iBonus, sType, sRule = entry
	iIndex, pPlot = got
	pPlot.setBonusType(iBonus)
	for lCands in list(scan["cands"].values()) + list(scan["pool"].values()):
		if iIndex in lCands:
			lCands.remove(iIndex)
	iArea = scan["areaOf"].get(iIndex)
	if iArea is not None:
		scan["has"][iBonus][iArea] = 1
	st["last"] = iTurn
	_store(rec)
	prospectLog.append((iTurn, sType, pPlot.getX(), pPlot.getY(), sWhat, pPlot.getOwner()))
	_say("prospectors: %s at (%d, %d), %s copy, %d on the map, %d wanted (turn %d)" % (sType, pPlot.getX(),
		pPlot.getY(), sWhat, MAP.getNumBonuses(iBonus), targets[sType] + st["gx"].get(sType, 0), iTurn))
	try:
		_report(iBonus, pPlot, pCity)
	except:
		_log("prospectors: report")

# ------------------------------------------------------------------------------------- 5. the surveyors' question
# EVENTTRIGGER_HZ_LG_SURVEYORS (bGlobal, not recurring, iWeight -1 - round 9's form): asked ONCE per game, to a human
# player, before anything of WM is placed on a running map. Choice 1 "Send the surveyors out" -> the record says yes
# and the pulse places, paced; choice 2 "Not now" -> declined, the question does not come again and nothing is placed
# (round 9's EVENT_HZ_LODES_SURVEY_2). An AI player is never asked; a game without a human seat places without a
# question.


def _gateOthers():
	"""True while round 7's or round 9's own question may come: its gate holds (two thirds of ITS set have no copy).
	Round 7's set no longer holds WM's resources (patch_hztapestry_LG.md)."""
	HzT = _tapestry()
	if HzT is not None:
		try:
			lNew = HzT._newMapBonuses()
			share = HzT.PROSPECT_SHARE
			if lNew and len(HzT._missing()) * share[1] >= len(lNew) * share[0]:
				return True
		except:
			pass
	HzF = _firmament()
	if HzF is not None:
		try:
			lLodes = HzF._lodes()
			share = HzF.SURVEY_SHARE
			if lLodes and len(HzF._missingLodes()) * share[1] >= len(lLodes) * share[0]:
				return True
		except:
			pass
	return False


def _othersFirst():
	"""WM 1 and round 9's rule: while another round's question may come in this very turn, LG waits - it says no in
	the first turn in which it sees such a gate hold and remembers that turn; in a LATER turn that question has been
	asked and answered (or found no ground), and LG asks. After a reload the one-turn wait can happen once more."""
	global _waitTurn
	if not _gateOthers():
		return False
	iTurn = GC.getGame().getGameTurn()
	if _waitTurn is None or iTurn <= _waitTurn:
		_waitTurn = iTurn
		return True
	return False


def _askView(st=None):
	"""[the missing resources of the work that have ground], from this session's finished reading; None while the map
	is still being read (or, given the game's record part st, when the reading was made in another game)."""
	if _scan is None or not _scan["done"]:
		return None
	if st is not None and _scan.get("owner") is not st:
		return None
	MAP = GC.getMap()
	out = []
	for iBonus, sType, sRule in _prospectBonuses():
		if iBonus in _scan["cands"] and _scan["cands"][iBonus] and MAP.getNumBonuses(iBonus) == 0:
			out.append(iBonus)
	return out


def _canAsk(argsList):
	ePlayer = int(argsList[0].ePlayer)
	if not D.PROSPECT or not _isAsked(ePlayer):
		return False				# AI players: a few calls
	if GC.getGame().GetWorldBuilderMode():
		return False
	rec = _records()
	if rec is None:
		return False
	st = rec.get("pr")
	if st is None or "ask" in st or not st.get("set"):
		return False				# not looked at yet, answered already, or a map that had them
	lAll = _prospectBonuses()
	MAP = GC.getMap()
	nMissing = 0
	for iBonus, sType, sRule in lAll:
		if MAP.getNumBonuses(iBonus) == 0:
			nMissing += 1
	if not lAll or nMissing * ASK_SHARE[1] < len(lAll) * ASK_SHARE[0]:
		return False				# most of them stand already (the engine's own discovery): no question
	lView = _askView(st)
	if not lView:
		return False				# still reading the map, or no ground for any of them
	if _othersFirst():
		return False				# round 7's or round 9's question may take this turn
	return True


def canAsk(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_LG_SURVEYORS, argsList = (EventTriggeredData,): True only for a human
	player, outside WorldBuilder, once the prospectors have read the map, while at least two thirds of WM's resources
	have no copy and one of them has ground, and no other round's question may take the turn. False on any failure."""
	try:
		return _canAsk(argsList)
	except:
		_log("canAsk")
		return False


def canSend(argsList):
	"""Event PythonCanDo of EVENT_HZ_LG_SURVEYORS_1, argsList = (eEvent, EventTriggeredData): True when a missing
	resource has ground (always so when the question came); False when a test forces choice 2. True on failure."""
	try:
		if TEST_FORCE_CHOICE == 2:
			return False
		lView = _askView()
		return lView is None or len(lView) > 0
	except:
		_log("canSend")
		return True


def _answer(argsList, iAnswer):
	rec = _records()
	if rec is None:
		return
	st = rec.get("pr")
	if st is None or "ask" in st:
		return
	st["ask"] = iAnswer
	rec["pr"] = st
	_store(rec)
	ePlayer = int(argsList[1].ePlayer)
	_say("prospectors: the question was answered %s by player %d (turn %d)" % ((iAnswer and "yes") or "no", ePlayer,
		GC.getGame().getGameTurn()))
	if iAnswer and _isAsked(ePlayer):
		lView = _askView() or []
		CyInterface().addMessage(ePlayer, False, MESSAGE_TIME, CyTranslator().getText("TXT_KEY_HZ_LG_SURVEYORS_SENT",
			(len(lView),)), None, InterfaceMessageTypes.MESSAGE_TYPE_INFO, None,
			GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT"), -1, -1, False, False)


def doSend(argsList):
	"""Event PythonCallback of EVENT_HZ_LG_SURVEYORS_1: the answer is yes - the pulse places from the next turn on."""
	try:
		_answer(argsList, 1)
	except:
		_log("doSend")


def doDecline(argsList):
	"""Event PythonCallback of EVENT_HZ_LG_SURVEYORS_2: declined - nothing of WM is ever placed by LG."""
	try:
		_answer(argsList, 0)
	except:
		_log("doDecline")


def getAskHelp(argsList):
	"""Event PythonHelp of both choices, argsList = (eEvent, EventTriggeredData). Empty on any failure."""
	try:
		TR = CyTranslator()
		eEvent = int(argsList[0])
		if eEvent >= 0 and GC.getEventInfo(eEvent).getType() == "EVENT_HZ_LG_SURVEYORS_2":
			return TR.getText("TXT_KEY_EVENT_HZ_LG_SURVEYORS_2_HELP", ())
		lView = _askView()
		if not lView:
			return TR.getText("TXT_KEY_EVENT_HZ_LG_SURVEYORS_1_HELP_NONE", ())
		return TR.getText("TXT_KEY_EVENT_HZ_LG_SURVEYORS_1_HELP", (len(lView),))
	except:
		_log("getAskHelp")
		return u""


def prospectReport():
	"""For tests and the bench: (record part or None, [(Type, copies on the map, copies wanted or None, candidates
	known this session or None)]). Changes nothing."""
	out = []
	st = None
	try:
		rec = _records()
		if rec is not None:
			st = rec.get("pr")
		MAP = GC.getMap()
		for iBonus, sType, sRule in _prospectBonuses():
			iWant = None
			if st is not None:
				iWant = st.get("t", {}).get(sType)
			iCands = None
			if _scan is not None and iBonus in _scan["cands"]:
				iCands = len(_scan["cands"][iBonus])
			out.append((sType, MAP.getNumBonuses(iBonus), iWant, iCands))
	except:
		_log("prospectReport")
	return st, out


def selfCheck():
	"""For the bench: [problem] - capstones, stories and prospect resources of the tables that this game lacks."""
	out = []
	try:
		table = _index("building")
		for sType, sKey, iRound in D.CAPSTONES:
			if sType not in table:
				out.append("capstone %s (round %d) not in the game" % (sType, iRound))
		triggers = _index("trigger")
		for sType in D.STORIES.keys():
			if sType not in triggers:
				out.append("story %s not in the game" % sType)
		have = {}
		for iBonus, sType, sRule in _prospectBonuses():
			have[sType] = 1
		for sType, sRule in D.PROSPECT:
			if sType not in have:
				out.append("prospect resource %s not a map resource of the game" % sType)
	except:
		_log("selfCheck")
		out.append("selfCheck failed")
	return out
