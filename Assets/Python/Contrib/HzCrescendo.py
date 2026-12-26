## HzCrescendo.py - Horizons pack, round 8 "Crescendo", batch DA: the standing logic of the Five Destinies (markers
## granted when their condition holds), the pacing of the Great Filters, the story pacer of the round-8 stories, and
## the Old Books, second volume (the round-8 technologies for a game begun before them).
##
## Installed as Assets\Python\Contrib\HzCrescendo.py together with its generated tables HzCrescendoData.py (never
## edited by hand: HorizonsDev\staging\DA\_work\gen_da_data.py). The only callers are the thin wrappers that the tools
## append to EntryPoints\CvRandomEventInterface.py (HorizonsDev\staging\DA\Python\wrappers_DA.py, fenced by
## "# horizons-crescendo begin" / "# horizons-crescendo end"):
##   hzCrescendoPulse        PythonCanDo of EVENTTRIGGER_HZ_DA_PULSE (iWeight -1): pulse() - always False
##   hzCrescendoStoryTurn    PythonCanDo of the round-8 stories EVENTTRIGGER_HZ_Z[DEFG]_E<nn>_<NAME>: storyTurn()
##   hzCrescendoCanOldBooks / hzCrescendoCanDefer / hzCrescendoDoOldBooks / hzCrescendoOldBooksHelp
##                           EVENTTRIGGER_HZ_DA_OLD_BOOKS_2 and its two events
##   hzFilterOffer / hzFilterCanDecline / hzFilterWarn / hzFilterTrial / hzFilterCanReady / hzFilterRecord
##                           the Great Filters (batch DF writes the triggers and events)
##   hzCrescendoPrepared     EventInfo PythonCanDo of the prepared-city story choices (batch ZF): prepared()
##   hzSwarmEpilogue         PythonCanDo of batch DS's EVENTTRIGGER_HZ_DS_EPILOGUE: swarmEpilogue()
##
## STAGE 2 RULES (coordinator, 2026-11-15): (a) what a player was granted (markers, the Filters' answers, lessons,
## the Epilogues' rewards - D.TRACKED) is recorded and given back to the current capital when it is lost; the Filters
## offer is asked again only if the record holds no answer; (b) every marker goes to each team member.
##
## THE PULSE. The DLL tests every iWeight -1 trigger once per turn for every player that is not an NPC
## (CvPlayer::doTurn -> doEvents -> trigger -> initTriggeredData -> PythonCanDo; CvPlayer.cpp 3844-3847,
## 22641-22647, 21337-21343), at the START of that player's turn, so a marker granted here is counted by
## CvGame::testVictory at the end of the same game turn. The trigger never fires: pulse() always answers False.
## doEvents does not run at all under GAMEOPTION_NO_EVENTS (22617): in such a game no marker is ever granted.
##
## Multiplayer: every answer that changes the game is a pure function of the game state and the XML. Caches hold
## only what every machine computes identically and are re-validated (see each). Nothing is written into the save
## except the record of the Great Filters (see section 5 for why it cannot be derived).
##
## Defensive by design: every entry point catches its own exceptions, writes the FIRST failure of each to
## PythonErr.log and returns the safe default (no marker granted, event not possible, nothing granted, empty help
## text). One default is True on purpose: a story whose pacer fails may fire on any turn.
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *
import HzCrescendoData as D

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
# PYTHON_SPEC_R8.md 2.1
FLEET_NEEDED = 4			# Departure Halls (different ships) for The Fleet Is Away
LANDFALL_TURNS = 40			# turns at Normal speed after The Fleet Is Away, scaled by the game speed
GREEN_MIN = 12				# The Greening of Mars: at least this many green plots ...
GREEN_SHARE = 4				# ... and at least a quarter (rounded up) of all Martian land plots
LIVING_NEEDED = 3			# Terraformed <body> World Wonders for Three Living Worlds
CHARTER_NEEDED = 4			# Charter resolutions in force for The Charter of Sol
CRAFTS_NEEDED = 20			# different thread capstones for The Crafts Remembered
WONDERS_NEEDED = 30			# World Wonders for The Wonders Kept ...
WONDER_ERAS = 9				# ... with at least WONDER_PER_ERA of them in each of this many eras
WONDER_PER_ERA = 2
HEAVY_PERIOD = 5			# the heavy checks: every fifth turn, staggered by player id; the map scan on turn % 5 == 0
# PYTHON_SPEC_R8.md 3 (not scaled by the game speed)
FILTER_GAP = 25				# turns between the previous trial (or the offer) and the next warning
TRIAL_DELAY = 10			# turns between a warning and its trial
# PYTHON_SPEC_R8.md 4: the round-8 stories of an era share round 7's cycle, four turns later in it
STORY_SPACING = 8
STORY_SHIFT = 4
# PYTHON_SPEC_R8.md 5 (round 7's rules)
MIN_GAPS = 3
HELP_NAMES = 12
MESSAGE_TIME = 16
MIN_INT = -2147483648
RECORD_MOD = "Horizons"			# SdToolKit mod id of the pack
RECORD_KEY = "crescendo"		# the one stored value of this module (section 5)

# ---------------------------------------------------------------------------------------------------------- state
# Session memory only:
_errors = []			# entry points / notes that were logged once
_types = {}				# kind -> {Type: index} (XML only, built once per session per kind)
_memo = {}				# player -> game turn of its last pulse (the "done this turn" memo)
_teamTurn = {}			# team -> game turn of its last NEW marker (one per team per turn, DA_STAGE2_NOTES 8)
_deferred = {}			# (team, marker Type) -> turn a due test was held back by that rule (tested next turn)
_lastTurn = None		# game turn last seen (a smaller one = another game was loaded: turn caches are dropped)
_marsCache = None		# ((numPlots, width, height), [plot indices of Martian terrain], Martian land plots)
_greenCache = None		# (game turn, {team: green Martian plots}, Martian land plots) - this turn only
_wonderCache = None		# (number of building infos, [(World Wonder, era of its technology or -1)]) - XML only
_storyTable = None		# trigger index -> (period, slot) of every round-8 story - XML only
_filterTable = None		# ({trigger: (row, "warn" / "trial")}, {event: (row, beat)}) - XML + table only
_booksGraph = None		# Old Books 2: (number of tech infos, new, need, order, prereq) - XML only
_booksGaps = {}			# player -> ((team, tech score, number of tech infos), [grantable technologies])
_booksEventIds = None
grantLog = []			# (game turn, player, team, marker Type) of every grant in this session - tests / bench
booksLog = []			# (game turn, player, team, technologies entered, of how many) - tests / bench


def resetCaches():
	"""Forget everything this module remembers (tests; harmless at any time)."""
	global _types, _memo, _lastTurn, _marsCache, _greenCache, _wonderCache, _storyTable, _filterTable
	global _booksGraph, _booksGaps, _booksEventIds, _teamTurn, _deferred
	_types = {}
	_memo = {}
	_teamTurn = {}
	_deferred = {}
	_lastTurn = None
	_marsCache = None
	_greenCache = None
	_wonderCache = None
	_storyTable = None
	_filterTable = None
	_booksGraph = None
	_booksGaps = {}
	_booksEventIds = None
	del grantLog[:]
	del booksLog[:]


def _note(where):
	"""Log a condition (not an exception) once per session."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzCrescendo: %s - not logged again\n" % where)
	except:
		pass


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzCrescendo: %s failed - safe default used; further failures of it are not logged\n" % where)
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


# --------------------------------------------------------------------------------------------------- 1. Types
# Every Type of the tables is looked up in a name table built from the infos themselves (one pass per kind and
# session), never with getInfoTypeForString: an unknown name asked that way writes a line into
# Xml_MissingTypes.log, and a Type of a batch that was left out of an install must simply be skipped.
_KINDS = {
	"building": ("getNumBuildingInfos", "getBuildingInfo"),
	"tech": ("getNumTechInfos", "getTechInfo"),
	"terrain": ("getNumTerrainInfos", "getTerrainInfo"),
	"build": ("getNumBuildInfos", "getBuildInfo"),
	"vote": ("getNumVoteInfos", "getVoteInfo"),
	"votesource": ("getNumVoteSourceInfos", "getVoteSourceInfo"),
	"event": ("getNumEventInfos", "getEventInfo"),
	"trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
	"victory": ("getNumVictoryInfos", "getVictoryInfo"),
	"era": ("getNumEraInfos", "getEraInfo"),
	"property": ("getNumPropertyInfos", "getPropertyInfo"),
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
	"""Index of the Type, or -1 if the running game does not have it."""
	if not sType:
		return -1
	return _index(kind).get(sType, -1)


def _speedPercent():
	GAME = GC.getGame()
	return GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()


def _newTurn(iTurn):
	"""Drop the per-turn memory when the game turn runs backwards (another game, or an earlier save, was loaded)."""
	global _lastTurn, _memo, _greenCache, _booksGaps, _teamTurn, _deferred
	if _lastTurn is not None and iTurn < _lastTurn:
		_memo = {}
		_teamTurn = {}
		_deferred = {}
		_greenCache = None
		_booksGaps = {}
	_lastTurn = iTurn


def _major(iPlayer):
	"""(CyPlayer, team) of a living player that is no NPC (barbarians, animals ...) and no minor civilization,
	else (None, -1)."""
	if iPlayer < 0 or iPlayer >= GC.getMAX_PC_PLAYERS():
		return None, -1
	pPlayer = GC.getPlayer(iPlayer)
	if pPlayer is None or not pPlayer.isAlive() or pPlayer.isNPC() or pPlayer.isMinorCiv():
		return None, -1
	iTeam = pPlayer.getTeam()
	if iTeam < 0:
		return None, -1			# CyGlobalContext.getTeam does not guard a negative index
	return pPlayer, iTeam


# Note: CyPlayer.getCapitalCity returns None without a capital in this build (CyPlayer.cpp 1537-1541); CyCity has no
# isNone binding.
def _ownsAny(pTeam, lTypes):
	"""How many of the Types the team owns at least one copy of (each counted once; missing Types skipped)."""
	n = 0
	for sType in lTypes:
		i = _id("building", sType)
		if i >= 0 and pTeam.getBuildingCount(i) > 0:
			n += 1
	return n


# ------------------------------------------------------------------------------------------------ 2. the rules
def _ruleFleet(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""The Fleet Is Away: the team owns Departure Halls of at least FLEET_NEEDED different ships."""
	return _ownsAny(pTeam, D.DEPARTURE_HALLS) >= FLEET_NEEDED


def _earliestTime(iTeam, iBuilding):
	"""The earliest original build time (a game YEAR: CvCity::changeHasBuilding records getGameTurnYear, CvCity.cpp
	14251-14258) of the building in any city of the team; None if no city has it or the time is unknown."""
	iBest = None
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is None or not pPlayer.isAlive() or pPlayer.getTeam() != iTeam:
			continue
		if pPlayer.getBuildingCount(iBuilding) <= 0:
			continue
		lCities = []
		pCapital = pPlayer.getCapitalCity()
		if pCapital is not None and pCapital.hasBuilding(iBuilding):
			lCities.append(pCapital)			# where the pulse puts it: usually no loop over the cities needed
		else:
			for pCity in pPlayer.cities():
				if pCity.hasBuilding(iBuilding):
					lCities.append(pCity)
		for pCity in lCities:
			iTime = pCity.getBuildingOriginalTime(iBuilding)
			if iTime == MIN_INT:
				continue
			if iBest is None or iTime < iBest:
				iBest = iTime
	return iBest


def _turnsSince(iYear, iTurns):
	"""True when at least iTurns game turns have passed since the turn of game year iYear: with T0 the LATEST turn
	whose year is <= iYear (never early; a few turns late at most where several turns share a year), true iff
	turn >= T0 + iTurns, i.e. iff Tr = turn - iTurns + 1 >= 1 and year(Tr) > iYear (years never decrease with
	turns). The rule of batch AX's letters (HzAtlas._letterAllowed)."""
	GAME = GC.getGame()
	iTr = GAME.getGameTurn() - iTurns + 1
	return iTr >= 1 and GAME.getTurnYear(iTr) > iYear


def _ruleLandfall(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""Word of Landfall: LANDFALL_TURNS x speed percent / 100 turns after The Fleet Is Away (the gate) arrived."""
	iYear = _earliestTime(iTeam, iGate)
	if iYear is None:
		_note("landfall: no build time for The Fleet Is Away of team %d" % iTeam)
		return False
	iTurns = LANDFALL_TURNS * _speedPercent() // 100
	if iTurns < 1:
		iTurns = 1
	return _turnsSince(iYear, iTurns)


def _marsPlots():
	"""([plot indices of every Martian terrain, Green Mars included], Martian land plots). One pass over the map
	the first time it is needed in a session (or after the map changed size); see _greenCounts for the check that
	catches another map of the same size."""
	global _marsCache
	MAP = GC.getMap()
	key = (MAP.numPlots(), MAP.getGridWidth(), MAP.getGridHeight())
	if _marsCache is not None and _marsCache[0] == key:
		return _marsCache[1], _marsCache[2]
	mars = _marsSet()
	lIdx = []
	iLand = 0
	if mars:
		i = -1
		for pPlot in MAP.plots():
			i += 1
			if pPlot.getTerrainType() in mars:
				lIdx.append(i)
				if not pPlot.isWater():
					iLand += 1
	_marsCache = (key, lIdx, iLand)
	return lIdx, iLand


def _marsSet():
	mars = {}
	for sType in D.MARS_TERRAINS:
		i = _id("terrain", sType)
		if i >= 0:
			mars[i] = 1
	return mars


def _greenCounts():
	"""({team: Green Mars plots it owns}, Martian land plots), counted at most once per game turn over the cached
	Martian plots only. If a cached plot is no longer Martian (another map of the same size was loaded, or a
	terrain changed to a non-Martian one), the list is rebuilt from the map and the count done again."""
	global _greenCache, _marsCache
	iTurn = GC.getGame().getGameTurn()
	if _greenCache is not None and _greenCache[0] == iTurn:
		return _greenCache[1], _greenCache[2]
	iGreen = _id("terrain", D.GREEN_MARS)
	mars = _marsSet()
	MAP = GC.getMap()
	counts = {}
	iLand = 0
	for iPass in (0, 1):
		lIdx, iLand = _marsPlots()
		counts = {}
		bStale = False
		for i in lIdx:
			pPlot = MAP.plotByIndex(i)
			t = pPlot.getTerrainType()
			if t == iGreen:
				iTeamX = pPlot.getTeam()
				if iTeamX >= 0:
					counts[iTeamX] = counts.get(iTeamX, 0) + 1
			elif t not in mars:
				bStale = True
		if not bStale:
			break
		_marsCache = None			# rebuild once and count again
	_greenCache = (iTurn, counts, iLand)
	return counts, iLand


def _ruleGreen(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""The Greening of Mars: the team knows the technology of the Mars terraforming build, and owns Green Mars
	plots >= the larger of GREEN_MIN and a quarter (rounded up) of all Martian land plots of the map."""
	iBuild = _id("build", D.TERRAFORM_MARS_BUILD)
	if iBuild < 0 or _id("terrain", D.GREEN_MARS) < 0:
		return False
	iTech = GC.getBuildInfo(iBuild).getTechPrereq()
	if iTech >= 0 and not pTeam.isHasTech(iTech):
		return False
	counts, iLand = _greenCounts()
	iNeed = (iLand + GREEN_SHARE - 1) // GREEN_SHARE
	if iNeed < GREEN_MIN:
		iNeed = GREEN_MIN
	return counts.get(iTeam, 0) >= iNeed


def _ruleLiving(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""Three Living Worlds: the team owns at least LIVING_NEEDED of the Terraformed <body> World Wonders."""
	return _ownsAny(pTeam, D.TERRAFORMED_WONDERS) >= LIVING_NEEDED


def _assembly():
	"""Index of the Sol Assembly's vote source if it is active and has a secretary vote, else -1. Without a
	secretary vote CvGame::getSecretaryGeneral answers with the owner of the source's building (CvGame.cpp
	2871-2894): the builder would be "elected" by default, so no Speaker is recognised then."""
	iSource = _id("votesource", D.ASSEMBLY_SOURCE)
	if iSource < 0:
		return -1
	GAME = GC.getGame()
	if not GAME.isDiploVote(iSource) or not GAME.canHaveSecretaryGeneral(iSource):
		return -1
	return iSource


def _ruleSpeaker(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""First Speaker of Sol: the Assembly is active and its elected head is this team."""
	iSource = _assembly()
	return iSource >= 0 and GC.getGame().getSecretaryGeneral(iSource) == iTeam


def _ruleCharter(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""The Charter of Sol: the team is the Assembly's elected head and at least CHARTER_NEEDED of the Charter
	resolutions are in force (CvGame::isVotePassed: a passed yes / no resolution stays passed)."""
	if not _ruleSpeaker(iPlayer, pPlayer, iTeam, pTeam, iGate):
		return False
	GAME = GC.getGame()
	n = 0
	for sVote in D.CHARTER_VOTES:
		iVote = _id("vote", sVote)
		if iVote >= 0 and GAME.isVotePassed(iVote):
			n += 1
	return n >= CHARTER_NEEDED


def _ruleSkies(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""Open Skies: at war with no living major team, and open borders with at least half (and at least one) of the
	living major teams it has met."""
	iMet = 0
	iOpen = 0
	for iTeamX in range(GC.getMAX_PC_TEAMS()):
		if iTeamX == iTeam:
			continue
		pTeamX = GC.getTeam(iTeamX)
		if pTeamX is None or not pTeamX.isAlive() or pTeamX.isNPC() or pTeamX.isMinorCiv():
			continue
		if pTeam.isAtWarWith(iTeamX):
			return False
		if not pTeam.isHasMet(iTeamX):
			continue
		iMet += 1
		if pTeam.isOpenBorders(iTeamX):
			iOpen += 1
	return iOpen >= 1 and iOpen * 2 >= iMet


def _ruleCrafts(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""The Crafts Remembered: the team owns at least CRAFTS_NEEDED different thread capstones (rounds 7 and 8)."""
	n = _ownsAny(pTeam, D.CAPSTONES_R8)
	for sBatch, sType in D.CAPSTONES_R7:
		i = _id("building", sType)
		if i >= 0 and pTeam.getBuildingCount(i) > 0:
			n += 1
	return n >= CRAFTS_NEEDED


def _wonders():
	"""[(World Wonder, era of its technology or -1)] - the buildings the engine counts as a city's World Wonders:
	a world limit (isWorldWonder: getMaxGlobalInstances != -1, CvGameCoreUtils.cpp 339-342) and not bNoLimit
	(CvCity::setupBuilding -> handleBuildingCounts, CvCity.cpp 14361-14391). XML only: built once per session."""
	global _wonderCache
	n = GC.getNumBuildingInfos()
	if _wonderCache is not None and _wonderCache[0] == n:
		return _wonderCache[1]
	out = []
	for i in range(n):
		info = GC.getBuildingInfo(i)
		if info is None or info.getMaxGlobalInstances() == -1 or info.isNoLimit():
			continue
		iEra = -1
		iTech = info.getPrereqAndTech()
		if iTech >= 0:
			iEra = GC.getTechInfo(iTech).getEra()
		out.append((i, iEra))
	_wonderCache = (n, out)
	return out


def _ruleWonders(iPlayer, pPlayer, iTeam, pTeam, iGate):
	"""The Wonders Kept: the team owns at least WONDERS_NEEDED World Wonders, among them at least WONDER_PER_ERA
	from each of at least WONDER_ERAS eras (era of the wonder's technology; one without a technology counts for the
	total only).
	Pre-filter: the engine keeps each city's number of World Wonders (CyCity.getNumWorldWonders, the same
	definition as _wonders); a team whose cities hold fewer than WONDERS_NEEDED in all is answered with one call per
	city instead of one per World Wonder of the game (about 1,300)."""
	iHeld = 0
	for iPlayerX in range(GC.getMAX_PC_PLAYERS()):
		pPlayerX = GC.getPlayer(iPlayerX)
		if pPlayerX is None or not pPlayerX.isAlive() or pPlayerX.getTeam() != iTeam:
			continue
		for pCity in pPlayerX.cities():
			iHeld += pCity.getNumWorldWonders()
	if iHeld < WONDERS_NEEDED:
		return False
	iTotal = 0
	perEra = {}
	for i, iEra in _wonders():
		if pTeam.getBuildingCount(i) > 0:
			iTotal += 1
			if iEra >= 0:
				perEra[iEra] = perEra.get(iEra, 0) + 1
	if iTotal < WONDERS_NEEDED:
		return False
	iEras = 0
	for iEra in perEra.keys():
		if perEra[iEra] >= WONDER_PER_ERA:
			iEras += 1
	return iEras >= WONDER_ERAS


_RULES = {
	"fleet": _ruleFleet,
	"landfall": _ruleLandfall,
	"green": _ruleGreen,
	"living": _ruleLiving,
	"speaker": _ruleSpeaker,
	"charter": _ruleCharter,
	"skies": _ruleSkies,
	"crafts": _ruleCrafts,
	"wonders": _ruleWonders,
}


# ------------------------------------------------------------------------------------------------ 3. the pulse
def _announce(iMarker, iTeam, pCity):
	"""A short message to the players of the team (local display only, CyInterface.addMessage). No world news: each
	marker's own chronicle event (batches DV DG DC DK) sends its WorldNewsTexts line to every civilization
	(DA_STAGE2_NOTES 9)."""
	szOwn = CyTranslator().getText("TXT_KEY_HZ_CRESCENDO_MARKER_OWN", (GC.getBuildingInfo(iMarker).getDescription(),))
	iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	for iPlayer in range(GC.getMAX_PC_PLAYERS()):
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is not None and pPlayer.isAlive() and pPlayer.getTeam() == iTeam:
			CyInterface().addMessage(iPlayer, False, MESSAGE_TIME, szOwn, None, 0, None, iColor, pCity.getX(),
				pCity.getY(), False, False)


def _giveTo(pPlayer, iPlayer, iBuilding, rec, sWhy):
	"""Put the building into the player's capital and record it. True if the player owns it now."""
	pCity = pPlayer.getCapitalCity()
	if pCity is None:
		return False
	pCity.changeHasBuilding(iBuilding, True)
	if pPlayer.getBuildingCount(iBuilding) <= 0:
		_note("grant: %s did not take for player %d" % (GC.getBuildingInfo(iBuilding).getType(), iPlayer))
		return False
	sType = GC.getBuildingInfo(iBuilding).getType()
	iTurn = GC.getGame().getGameTurn()
	grantLog.append((iTurn, iPlayer, pPlayer.getTeam(), sType))
	if rec is not None:
		pr = _prec(rec, iPlayer, True)
		if sType not in pr["g"]:
			pr["g"][sType] = iTurn
	try:
		sys.stdout.write("HzCrescendo: %s %s to player %d (turn %d)\n" % (sType, sWhy, iPlayer, iTurn))
	except:
		pass
	return True


def _grantTeam(iMarker, iTeam, rec):
	"""PYTHON_SPEC stage 2, rule b: the marker goes into the capital of EVERY living member of the team that has a
	capital and does not own it yet (a finale's PrereqAmountBuildings counts the builder's own buildings; the victory
	thresholds count the team's total, so more copies do no harm). One message to the team, one line of world news."""
	pFirst = None
	for iPlayerX in range(GC.getMAX_PC_PLAYERS()):
		pPlayerX = GC.getPlayer(iPlayerX)
		if pPlayerX is None or not pPlayerX.isAlive() or pPlayerX.getTeam() != iTeam:
			continue
		if pPlayerX.getBuildingCount(iMarker) > 0:
			continue
		if _giveTo(pPlayerX, iPlayerX, iMarker, rec, "granted") and pFirst is None:
			pFirst = pPlayerX.getCapitalCity()
	if pFirst is None:
		_note("grant: team %d has no capital - %s waits" % (iTeam, GC.getBuildingInfo(iMarker).getType()))
		return False
	try:
		_announce(iMarker, iTeam, pFirst)
	except:
		_log("announce")
	return True


def _keep(iPlayer, pPlayer, pr, iTurn):
	"""PYTHON_SPEC stage 2, rule a: record what the player owns of D.TRACKED (markers, the Filters' answers, lessons,
	the Epilogues' rewards - all bNeverCapture, so they are destroyed with a captured city), and give back to the
	current capital every recorded one the player no longer owns. Also notes the turn the player is first seen with
	the Dyson Swarm Coordinator (the Swarm's Epilogue counts from it). True if the record changed."""
	bChanged = False
	g = pr["g"]
	pCity = None
	bNoCapital = False
	for sType in D.TRACKED:
		i = _id("building", sType)
		if i < 0:
			continue
		if pPlayer.getBuildingCount(i) > 0:
			if sType not in g:
				g[sType] = iTurn
				bChanged = True
		elif sType in g and not bNoCapital:
			if pCity is None:
				pCity = pPlayer.getCapitalCity()
				if pCity is None:
					bNoCapital = True			# no capital this turn: try again next turn
					continue
			_giveTo(pPlayer, iPlayer, i, None, "given back")
	iSwarm = _id("building", D.SWARM_COORDINATOR)
	if iSwarm >= 0 and pr.get("swarm") is None and pPlayer.getBuildingCount(iSwarm) > 0:
		pr["swarm"] = iTurn
		bChanged = True
	return bChanged


def _pulse(iPlayer):
	GAME = GC.getGame()
	iTurn = GAME.getGameTurn()
	_newTurn(iTurn)
	if _memo.get(iPlayer) == iTurn:
		return				# done this game turn already (a second call: debug tools, WorldBuilder)
	_memo[iPlayer] = iTurn
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return
	pTeam = GC.getTeam(iTeam)
	rec = _records()
	if rec is not None:
		pr = _prec(rec, iPlayer, True)
		if _keep(iPlayer, pPlayer, pr, iTurn):
			_store(rec)
	bFifth = (iTurn + iPlayer) % HEAVY_PERIOD == 0
	bScan = iTurn % HEAVY_PERIOD == 0
	# DA_STAGE2_NOTES 8: every marker has its own chronicle popup, so a team gets at most ONE new marker per game turn.
	# A marker that is due but held back is remembered (_deferred) and tested again on the team's next pulse, whatever
	# its cadence - a delay of one turn. Session memory only: after a reload it simply waits for its own cadence.
	bBlocked = _teamTurn.get(iTeam) == iTurn
	for sMarker, sRule, sGate, sOften in D.MARKERS:
		iMarker = _id("building", sMarker)
		if iMarker < 0 or pPlayer.getBuildingCount(iMarker) > 0:
			continue			# not in this game, or this player has it: it is never taken away
		if pTeam.getBuildingCount(iMarker) > 0:
			# the team reached it before (another member, or before this player joined): a copy for this player
			if bBlocked:
				continue
			if _giveTo(pPlayer, iPlayer, iMarker, rec, "granted (team copy)"):
				_teamTurn[iTeam] = iTurn
				bBlocked = True
				if rec is not None:
					_store(rec)
			continue
		key = (iTeam, sMarker)
		if key not in _deferred and ((sOften == "fifth" and not bFifth) or (sOften == "scan" and not bScan)):
			continue
		if _deferred.get(key, iTurn) != iTurn:
			del _deferred[key]			# a held-back test is made now (and held back again if still blocked)
		iGate = -1
		if sGate:
			iGate = _id("building", sGate)
			if iGate < 0 or pTeam.getBuildingCount(iGate) <= 0:
				continue
		if bBlocked:
			_deferred[key] = iTurn		# due, but the team had its marker this turn: test it on the next turn
			continue
		rule = _RULES.get(sRule)
		if rule is None:
			_note("no rule %s" % sRule)
			continue
		try:
			bMet = rule(iPlayer, pPlayer, iTeam, pTeam, iGate)
		except:
			_log("rule " + sRule)
			bMet = False
		if bMet and _grantTeam(iMarker, iTeam, rec):
			_teamTurn[iTeam] = iTurn
			bBlocked = True
			if rec is not None:
				_store(rec)


def pulse(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_DA_PULSE, argsList = (EventTriggeredData,): the round's standing
	logic for the trigger's player, at most once per game turn. Always False - the trigger never fires."""
	try:
		_pulse(int(argsList[0].ePlayer))
	except:
		_log("pulse")
	return False


def destinyReportTeam(iTeam):
	"""[(destiny key, victory Type, victory valid, fulfilled, [(station number, Type, kind, copies the team owns or
	-1 if the Type is not in the game)])] for the four destinies and the Dyson Swarm (D.EXTRA_DESTINIES); a destiny
	whose victory is not in the game is left out. "Fulfilled" = CyTeam.getVictoryCountdown(victory) >= 0: the
	engine sets it to 0 when the team meets a delay-0 victory and keeps it - also in a Mastery game, where the win
	itself is cleared (ENGINE_FACTS_R8_ENDGAME 10a; CvGame.cpp 7457-7461, saved per team by Type). Changes nothing."""
	out = []
	try:
		pTeam = GC.getTeam(iTeam)
		GAME = GC.getGame()
		for sKey, sVictory, stations in tuple(D.DESTINIES) + tuple(D.EXTRA_DESTINIES):
			iVictory = _id("victory", sVictory)
			if iVictory < 0:
				continue
			bValid = bool(GAME.isVictoryValid(iVictory))
			bDone = pTeam.getVictoryCountdown(iVictory) >= 0
			rows = []
			for iNum, sType, sKind in stations:
				i = _id("building", sType)
				iCount = -1
				if i >= 0:
					iCount = pTeam.getBuildingCount(i)
				rows.append((iNum, sType, sKind, iCount))
			out.append((sKey, sVictory, bValid, bDone, rows))
	except:
		_log("destinyReport")
		return []
	return out


def destinyReport(iPlayer):
	"""destinyReportTeam for the player's team (the bench, the victory screen). [] on any failure."""
	try:
		return destinyReportTeam(GC.getPlayer(iPlayer).getTeam())
	except:
		_log("destinyReport")
		return []


def _destinyStatus(TR, bDone, rows):
	if bDone:
		return TR.getText("TXT_KEY_HZ_CRESCENDO_FULFILLED", ())
	nHave = 0
	nAll = 0
	for iNum, sType, sKind, iCount in rows:
		if iCount >= 0:
			nAll += 1
			if iCount > 0:
				nHave += 1
	return TR.getText("TXT_KEY_HZ_CRESCENDO_STATIONS", (nHave, nAll))


def destinyRows(iTeam, iRivalTeam):
	"""The rows of the "Destinies" block of the victory screen's Mastery table (patch_victory_screen_DA.md):
	[(level, name, own status, rival status)] - level 0 = a destiny (its victory's name; "Fulfilled" or "n of m
	stations"), level 1 = one of its stations (the building's name; "Reached" or empty). The rival column is empty when
	iRivalTeam is -1 (no rival known). Stations whose Type is not in the game are left out. [] on any failure, so
	that the screen stays as it was."""
	out = []
	try:
		TR = CyTranslator()
		own = destinyReportTeam(iTeam)
		rival = []
		if iRivalTeam >= 0:
			rival = destinyReportTeam(iRivalTeam)
		szReached = TR.getText("TXT_KEY_HZ_CRESCENDO_REACHED", ())
		for k in range(len(own)):
			sKey, sVictory, bValid, bDone, rows = own[k]
			rowsR = None
			szRival = u""
			if k < len(rival) and rival[k][0] == sKey:
				rowsR = rival[k][4]
				szRival = _destinyStatus(TR, rival[k][3], rowsR)
			out.append((0, GC.getVictoryInfo(_id("victory", sVictory)).getDescription(),
				_destinyStatus(TR, bDone, rows), szRival))
			for j in range(len(rows)):
				iNum, sType, sKind, iCount = rows[j]
				if iCount < 0:
					continue
				szOwn = u""
				if iCount > 0:
					szOwn = szReached
				szR = u""
				if rowsR is not None and rowsR[j][3] > 0:
					szR = szReached
				out.append((1, GC.getBuildingInfo(_id("building", sType)).getDescription(), szOwn, szR))
	except:
		_log("destinyRows")
		return []
	return out


# ------------------------------------------------------------------------------------------------ 4. stories
def _storyEra(sType):
	"""The era number <nn> of a story Type EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>, or -1. Round 7's parser
	(HzTapestry._storyEra) when it can be imported, else the same rule here."""
	try:
		import HzTapestry
		return HzTapestry._storyEra(sType)
	except:
		pass
	sPrefix = "EVENTTRIGGER_HZ_Z"
	n = len(sPrefix)
	if not sType or not sType.startswith(sPrefix) or len(sType) < n + 7:
		return -1
	if sType[n] < "A" or sType[n] > "Z" or sType[n + 1:n + 3] != "_E" or sType[n + 5] != "_":
		return -1
	sNum = sType[n + 3:n + 5]
	if not sNum.isdigit():
		return -1
	return int(sNum)


def _stories():
	"""{trigger index: (period, slot)} of every round-8 story (batches of D.STORY_BATCHES). With n round-8 stories in
	an era and r the rank of one among them in trigger-index order: period = 8 n, slot = 8 r + 4 - so they never
	share a turn with round 7's stories (whose slots are multiples of 8, HzTapestry.storyTurn). XML only."""
	global _storyTable
	if _storyTable is None:
		byEra = {}
		iPrefix = len("EVENTTRIGGER_HZ_")
		for iTrigger in range(GC.getNumEventTriggerInfos()):
			info = GC.getEventTriggerInfo(iTrigger)
			if info is None:
				continue
			sType = info.getType()
			if sType[iPrefix:iPrefix + 2] not in D.STORY_BATCHES:
				continue
			iEra = _storyEra(sType)
			if iEra < 0:
				continue
			if iEra in byEra:
				byEra[iEra].append(iTrigger)
			else:
				byEra[iEra] = [iTrigger]
		table = {}
		for iEra in byEra.keys():
			iPeriod = STORY_SPACING * len(byEra[iEra])
			iRank = 0
			for iTrigger in byEra[iEra]:
				table[iTrigger] = (iPeriod, (STORY_SPACING * iRank + STORY_SHIFT) % iPeriod)
				iRank += 1
		_storyTable = table
	return _storyTable


def storyTurn(argsList):
	"""Trigger PythonCanDo of the round-8 stories (hzCrescendoStoryTurn), argsList = (EventTriggeredData,).
	True only on the story's own slot (game turn % period == slot). Any other trigger: True. On any error: True
	(an unpaced story is better than one that never comes), logged once."""
	try:
		pace = _stories().get(int(argsList[0].eTrigger))
		if pace is None:
			return True
		return GC.getGame().getGameTurn() % pace[0] == pace[1]
	except:
		_log("storyTurn")
		return True


# ------------------------------------------------------------------------------------------- 5. Great Filters
# WHY ONE VALUE IS STORED. The pacing needs the turn of each warning and of each trial. The engine keeps an event a
# player chose in CvPlayer::m_mapEventsOccured, but Python sees it only until it expires - for a non-quest event
# three game turns after its trigger (CvPlayer::checkExpireEvent, CvPlayer.cpp 22762-22767; the binding
# CyPlayer.getEventOccured passes no "include expired", CyPlayer.cpp 1510-1513) - and isTriggerFired has no Python
# binding at all. A warning has no effect that could be read later. So every warning and every choice of a trial
# calls hzFilterRecord (its event's PythonCallback), which writes the game turn into the module's one SdToolKit
# value (BugData pickles it into the save; never CyGame.setScriptData):
#   SdToolKit.sdGetGlobal("Horizons", "crescendo") = {player: {"civ": civilization Type,
#       "g": {granted Type: turn first seen}, "f": {k: [warning turn, trial turn]}, "swarm": turn}}
# "g" also serves rule a of stage 2 (the pulse gives back what a player lost with its capital, _keep); "swarm" is the
# turn the pulse first saw the player's Dyson Swarm Coordinator. Pulse and event callbacks run on every machine of a
# network game in the same order, so the record is the same everywhere. A player's part carries its civilization's
# Type: a slot taken over by another civilization (Revolution, a colony) starts with an empty part.
def _records():
	"""The stored record (a dict), or None if SdToolKit cannot be used."""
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


def _civType(iPlayer):
	iCiv = GC.getPlayer(iPlayer).getCivilizationType()
	if iCiv < 0:
		return ""
	return GC.getCivilizationInfo(iCiv).getType()


def _prec(rec, iPlayer, bCreate):
	"""The player's part of the record (see above). A part written for another civilization is dropped. Without a
	part: a new empty one if bCreate, else None. Stores the record when it changed it."""
	pr = rec.get(iPlayer)
	sCiv = _civType(iPlayer)
	bChanged = False
	if pr is not None and pr.get("civ") != sCiv:
		del rec[iPlayer]
		pr = None
		bChanged = True
	if pr is None and bCreate:
		pr = {"civ": sCiv, "g": {}, "f": {}}
		rec[iPlayer] = pr
		bChanged = True
	if bChanged:
		_store(rec)
	return pr


def _filters():
	"""({trigger index: (row, "warn" / "trial")}, {event index: (row, beat)}) for the rows of D.FILTERS whose
	Types exist; beat = "warn", "ready", "price" or "endure". XML + table only: built once per session."""
	global _filterTable
	if _filterTable is None:
		trig = {}
		ev = {}
		for row in D.FILTERS:
			k, sEra, sWarn, sTrial, lWarnEv, sReady, sPrice, sEndure, alts = row
			i = _id("trigger", sWarn)
			if i >= 0:
				trig[i] = (row, "warn")
			i = _id("trigger", sTrial)
			if i >= 0:
				trig[i] = (row, "trial")
			for sEv in lWarnEv:
				i = _id("event", sEv)
				if i >= 0:
					ev[i] = (row, "warn")
			for sEv, sBeat in ((sReady, "ready"), (sPrice, "price"), (sEndure, "endure")):
				i = _id("event", sEv)
				if i >= 0:
					ev[i] = (row, sBeat)
		_filterTable = (trig, ev)
	return _filterTable


def _gatewayIndex(sEra):
	"""Position of the era in D.ERA_GATEWAYS, or -1."""
	i = 0
	for sE, sTech in D.ERA_GATEWAYS:
		if sE == sEra:
			return i
		i += 1
	return -1


def _knowsGateway(pTeam, iPos):
	"""Does the team know the gateway technology of era position iPos of D.ERA_GATEWAYS? An era beyond the table or
	a gateway the game does not have: False (nobody is ever past it)."""
	if iPos < 0 or iPos >= len(D.ERA_GATEWAYS):
		return False
	iTech = _id("tech", D.ERA_GATEWAYS[iPos][1])
	return iTech >= 0 and bool(pTeam.isHasTech(iTech))


def _rowRec(rec, iPlayer, k):
	"""[warning turn or None, trial turn or None] of filter k of the player."""
	pr = _prec(rec, iPlayer, False)
	if pr is None:
		return [None, None]
	r = pr["f"].get(k)
	if r is None:
		return [None, None]
	return r


def _filterOffer(argsList):
	iPlayer = int(argsList[0].ePlayer)
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return False
	iAcc = _id("building", D.FILTER_ACCEPTED)
	iDec = _id("building", D.FILTER_DECLINED)
	if iAcc < 0 or iDec < 0:
		return False
	if pPlayer.getBuildingCount(iAcc) > 0 or pPlayer.getBuildingCount(iDec) > 0:
		return False
	rec = _records()
	if rec is None:
		return False				# without the record the answer could not be kept: no Filters at all
	pr = _prec(rec, iPlayer, False)
	if pr is not None and (D.FILTER_ACCEPTED in pr["g"] or D.FILTER_DECLINED in pr["g"]):
		return False				# answered before; the lost marker comes back through the pulse (_keep)
	return _knowsGateway(GC.getTeam(iTeam), _gatewayIndex(D.FILTER_OFFER_ERA))


def filterOffer(argsList):
	"""Trigger PythonCanDo of the Filters' offer: a living major player whose team knows the Atomic era's gateway
	technology and who has neither the ACCEPTED nor the DECLINED marker. False on any failure."""
	try:
		return _filterOffer(argsList)
	except:
		_log("filterOffer")
		return False


def filterCanDecline(argsList):
	"""Event PythonCanDo of the offer's "decline" choice: human players only, so that the AI always accepts (the AI
	takes the possible choice of the highest value, CvPlayerAI::AI_chooseEvent 21157-21195). False on failure."""
	try:
		pPlayer = GC.getPlayer(int(argsList[1].ePlayer))
		return pPlayer is not None and bool(pPlayer.isHuman())
	except:
		_log("filterCanDecline")
		return False


def _filterWarn(argsList):
	data = argsList[0]
	hit = _filters()[0].get(int(data.eTrigger))
	if hit is None or hit[1] != "warn":
		return False
	row = hit[0]
	k = row[0]
	iPlayer = int(data.ePlayer)
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return False
	iAcc = _id("building", D.FILTER_ACCEPTED)
	if iAcc < 0 or pPlayer.getBuildingCount(iAcc) <= 0:
		return False
	pTeam = GC.getTeam(iTeam)
	iPos = _gatewayIndex(row[1])
	if iPos < 0 or not _knowsGateway(pTeam, iPos) or _knowsGateway(pTeam, iPos + 2):
		return False
	rec = _records()
	if rec is None:
		return False
	if _rowRec(rec, iPlayer, k)[0] is not None:
		return False				# warned already
	iRef = None						# turn of the latest trial among the earlier filters
	for rowJ in D.FILTERS:
		if rowJ[0] >= k:
			continue
		r = _rowRec(rec, iPlayer, rowJ[0])
		if r[1] is not None:
			if iRef is None or r[1] > iRef:
				iRef = r[1]
			continue				# resolved
		if not _knowsGateway(pTeam, _gatewayIndex(rowJ[1]) + 2):
			return False			# neither resolved nor left behind: it comes first
	GAME = GC.getGame()
	if iRef is not None:
		return GAME.getGameTurn() - iRef >= FILTER_GAP
	# no earlier trial: count from the offer - the turn the pulse first recorded the ACCEPTED marker (at most one turn
	# after the answer), else the marker's build year
	pr = _prec(rec, iPlayer, False)
	if pr is not None and pr["g"].get(D.FILTER_ACCEPTED) is not None:
		return GAME.getGameTurn() - pr["g"][D.FILTER_ACCEPTED] >= FILTER_GAP
	iYear = _earliestTime(iTeam, iAcc)
	if iYear is None:
		return False
	return _turnsSince(iYear, FILTER_GAP)


def filterWarn(argsList):
	"""Trigger PythonCanDo of every warning (one wrapper; the filter is found from the trigger). True when the player
	accepted the Filters; its team knows the gateway technology of the filter's era but not that of the era two
	later; this warning has not come yet; every earlier filter is resolved (its trial occurred) or left behind (the
	gateway two eras after its own is known); and FILTER_GAP turns have passed since the latest earlier trial (or
	since the offer). False on any failure."""
	try:
		return _filterWarn(argsList)
	except:
		_log("filterWarn")
		return False


def _filterTrial(argsList):
	data = argsList[0]
	hit = _filters()[0].get(int(data.eTrigger))
	if hit is None or hit[1] != "trial":
		return False
	iPlayer = int(data.ePlayer)
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return False
	rec = _records()
	if rec is None:
		return False
	r = _rowRec(rec, iPlayer, hit[0][0])
	if r[0] is None or r[1] is not None:
		return False
	return GC.getGame().getGameTurn() - r[0] >= TRIAL_DELAY


def filterTrial(argsList):
	"""Trigger PythonCanDo of every trial: its warning occurred at least TRIAL_DELAY turns ago and the trial has not
	occurred. False on any failure."""
	try:
		return _filterTrial(argsList)
	except:
		_log("filterTrial")
		return False


def _preparedness(pCity):
	"""The city's Preparedness (batch YP's property: CyCity.getProperties -> CvProperties.getValueByProperty, both
	bound; 0 when the city has no value of it, CvProperties.cpp 101-106), or None if the game has no such property."""
	iProp = _id("property", D.PREPAREDNESS_PROPERTY)
	if iProp < 0:
		return None
	return pCity.getProperties().getValueByProperty(iProp)


def _meanPreparedness(pPlayer, n):
	"""Mean Preparedness of the player's n most populous cities (all of them if it has fewer), or None."""
	deco = []
	for pCity in pPlayer.cities():
		deco.append((-pCity.getPopulation(), pCity.getID(), pCity))
	deco.sort()
	values = []
	for iPop, iId, pCity in deco[:n]:
		v = _preparedness(pCity)
		if v is None:
			return None
		values.append(v)
	if not values:
		return None
	return sum(values) // len(values)


def filterPrepared(iPlayer, k):
	"""Is the player ready for filter k? Any one alternative of the row suffices: ("tech", Type) the team knows it;
	("building", Type, n) the team owns n copies; ("prep", n) the mean Preparedness of the player's five most
	populous cities is at least n (skipped when the game has no Preparedness property)."""
	pPlayer, iTeam = _major(iPlayer)
	if pPlayer is None:
		return False
	pTeam = GC.getTeam(iTeam)
	for row in D.FILTERS:
		if row[0] != k:
			continue
		for alt in row[8]:
			if alt[0] == "tech":
				i = _id("tech", alt[1])
				if i >= 0 and pTeam.isHasTech(i):
					return True
			elif alt[0] == "building":
				i = _id("building", alt[1])
				if i >= 0 and pTeam.getBuildingCount(i) >= alt[2]:
					return True
			elif alt[0] == "prep":
				v = _meanPreparedness(pPlayer, 5)
				if v is not None and v >= alt[1]:
					return True
	return False


def prepared(argsList):
	"""Event PythonCanDo of a story choice offered to a prepared city only (batch ZF, hzCrescendoPrepared),
	argsList = (eEvent, EventTriggeredData): the trigger's city has Preparedness >= D.PREPARED_LEVEL. False when the
	game has no Preparedness property, when batch YP has not fixed the level yet, without a city, and on failure."""
	try:
		if D.PREPARED_LEVEL is None:
			return False
		data = argsList[1]
		pPlayer = GC.getPlayer(int(data.ePlayer))
		if pPlayer is None or int(data.iCityId) < 0:
			return False
		pCity = pPlayer.getCity(int(data.iCityId))
		if pCity is None:
			return False
		v = _preparedness(pCity)
		return v is not None and v >= D.PREPARED_LEVEL
	except:
		_log("prepared")
		return False


def filterCanReady(argsList):
	"""Event PythonCanDo of a trial's "we were ready" choice, argsList = (eEvent, EventTriggeredData). False on
	failure."""
	try:
		hit = _filters()[1].get(int(argsList[0]))
		if hit is None:
			return False
		return filterPrepared(int(argsList[1].ePlayer), hit[0][0])
	except:
		_log("filterCanReady")
		return False


def filterRecord(argsList):
	"""Event PythonCallback of every warning and every trial choice, argsList = (eEvent, EventTriggeredData): write
	the game turn into the record (see the top of this section)."""
	try:
		hit = _filters()[1].get(int(argsList[0]))
		if hit is None:
			_note("filterRecord: event %d is not in the Filters table" % int(argsList[0]))
			return
		iPlayer = int(argsList[1].ePlayer)
		k = hit[0][0]
		rec = _records()
		if rec is None:
			return
		pr = _prec(rec, iPlayer, True)
		r = pr["f"].get(k)
		if r is None:
			r = [None, None]
		iTurn = GC.getGame().getGameTurn()
		if hit[1] == "warn":
			if r[0] is None:
				r[0] = iTurn
		elif r[1] is None:
			r[1] = iTurn
			if r[0] is None:
				r[0] = iTurn
		pr["f"][k] = r
		# the lesson the choice granted is already in the capital (CvPlayer::applyEvent grants the building before the
		# callback, CvPlayer.cpp 22034 / 22043): record it now, not only at the next pulse
		pPlayer = GC.getPlayer(iPlayer)
		if pPlayer is not None and pPlayer.isAlive():
			_keep(iPlayer, pPlayer, pr, iTurn)
		_store(rec)
	except:
		_log("filterRecord")


def swarmEpilogue(argsList):
	"""Trigger PythonCanDo of batch DS's Epilogue (EVENTTRIGGER_HZ_DS_EPILOGUE, hzSwarmEpilogue): True from
	SWARM_EPILOGUE_TURNS x speed percent / 100 turns after the pulse first saw the player own the Dyson Swarm
	Coordinator (DECISIONS_R8 09:10: round 1's own event owns the completion turn). The pulse runs earlier in the same
	CvPlayer::doEvents pass (DA's trigger file sorts before DS's), so it has recorded the turn. Without the record
	store: from the Coordinator's build year. False on any failure."""
	try:
		iPlayer = int(argsList[0].ePlayer)
		pPlayer, iTeam = _major(iPlayer)
		if pPlayer is None:
			return False
		iSwarm = _id("building", D.SWARM_COORDINATOR)
		if iSwarm < 0:
			return False
		iTurns = D.SWARM_EPILOGUE_TURNS * _speedPercent() // 100
		if iTurns < 1:
			iTurns = 1
		rec = _records()
		if rec is not None:
			pr = _prec(rec, iPlayer, False)
			if pr is None or pr.get("swarm") is None:
				return False
			return GC.getGame().getGameTurn() - pr["swarm"] >= iTurns
		if pPlayer.getBuildingCount(iSwarm) <= 0:
			return False
		iYear = _earliestTime(iTeam, iSwarm)
		return iYear is not None and _turnsSince(iYear, iTurns)
	except:
		_log("swarmEpilogue")
		return False


# ------------------------------------------------------------------------------- 6. the Old Books, second volume
# Round 7's rule (HzTapestry, file header) for the round-8 technologies: a "gap" is a technology of D.R8_TECHS
# that the team lacks, that the player could research, and that an owned technology requires (AND list, or an OR
# list of which the team owns no entry), followed backwards through gaps. HzTapestry's own functions cannot be
# reused: its graph is keyed to every TECH_HZ_ technology (rounds 7 AND 8). Added for round 8 (PYTHON_SPEC 5): a
# destiny Stellar technology only for a player in the Stellar era, and only technologies whose prerequisites the
# team would then hold, in dependency order.
def _graph():
	global _booksGraph
	n = GC.getNumTechInfos()
	if _booksGraph is not None and _booksGraph[0] == n:
		return _booksGraph
	new = {}
	for sType, sThread, sEra, bStellar in D.R8_TECHS:
		i = _id("tech", sType)
		if i >= 0:
			info = GC.getTechInfo(i)
			new[i] = (info.getGridX(), info.getGridY(), bStellar)
	need = {}
	order = []
	prereq = {}
	if new:
		for i in range(n):
			info = GC.getTechInfo(i)
			if info is None:
				continue
			lOrAll = []
			bNew = False
			for j in info.getPrereqOrTechs():
				j = int(j)
				if j >= 0 and j < n and j != i:
					lOrAll.append(j)
					if j in new:
						bNew = True
			lAndAll = []
			lAnd = []
			for j in info.getPrereqAndTechs():
				j = int(j)
				if j >= 0 and j < n and j != i:
					lAndAll.append(j)
					if j in new:
						lAnd.append(j)
			if i in new:
				prereq[i] = (tuple(lOrAll), tuple(lAndAll))
			lOr = []
			if bNew:
				lOr = lOrAll
			if lOr or lAnd:
				need[i] = (tuple(lOr), tuple(lAnd))
				order.append(i)
	_booksGraph = (n, new, need, order, prereq)
	return _booksGraph


def _gaps(pPlayer, pTeam):
	"""{gap: 1} - HzTapestry._gaps with the round-8 table."""
	n, new, need, order, prereq = _graph()
	gaps = {}
	if not new:
		return gaps
	known = {}
	refused = {}
	stack = []
	for iTech in order:
		b = pTeam.isHasTech(iTech)
		known[iTech] = b
		if b:
			stack.append(iTech)
	while stack:
		iTech = stack.pop()
		lOr, lAnd = need[iTech]
		cands = list(lAnd)
		if lOr:
			bOpen = True
			for j in lOr:
				b = known.get(j)
				if b is None:
					b = pTeam.isHasTech(j)
					known[j] = b
				if b:
					bOpen = False
					break
			if bOpen:
				for j in lOr:
					if j in new:
						cands.append(j)
		for j in cands:
			if j in gaps or j in refused:
				continue
			if pPlayer.canResearch(j, False, False):
				gaps[j] = 1
				if j in need:
					stack.append(j)
			else:
				refused[j] = 1
	return gaps


def _grantable(pPlayer, pTeam):
	"""[technologies to enter, in grant order]: the gaps, without destiny Stellar technologies for a player before
	the Stellar era, in dependency order (tree order otherwise), keeping only those whose AND prerequisites are all
	held and whose OR list (if any) has one held entry - counting the technologies entered before it."""
	n, new, need, order, prereq = _graph()
	gaps = _gaps(pPlayer, pTeam)
	if not gaps:
		return []
	iStellar = _id("era", D.STELLAR_ERA)
	bStellarOk = iStellar >= 0 and pPlayer.getCurrentEra() >= iStellar
	deco = []
	for i in gaps.keys():
		x, y, bStellar = new[i]
		if bStellar and not bStellarOk:
			continue
		deco.append((x, y, i))
	deco.sort()
	pending = []
	for x, y, i in deco:
		pending.append(i)
	out = []
	held = {}
	while pending:
		iPick = -1
		for kk in range(len(pending)):
			pre = prereq.get(pending[kk], ((), ()))
			bReady = True
			for j in pre[0] + pre[1]:
				if j in gaps and j in pending and j != pending[kk]:
					bReady = False
					break
			if bReady:
				iPick = kk
				break
		if iPick < 0:
			iPick = 0				# a cycle (the tree validator forbids one): tree order
		i = pending.pop(iPick)
		lOr, lAnd = prereq.get(i, ((), ()))
		bOk = True
		for j in lAnd:
			if not (j in held or pTeam.isHasTech(j)):
				bOk = False
				break
		if bOk and lOr:
			bOk = False
			for j in lOr:
				if j in held or pTeam.isHasTech(j):
					bOk = True
					break
		if bOk:
			out.append(i)
			held[i] = 1
	return out


def _teamGrantable(iPlayer, pPlayer, iTeam, bFresh):
	"""_grantable, remembered per player while (team, tech score, number of tech infos, era) stays the same - never
	in a network game, and never for the grant itself (bFresh)."""
	GAME = GC.getGame()
	key = (iTeam, pPlayer.getTechScore(), GC.getNumTechInfos(), pPlayer.getCurrentEra())
	if not bFresh:
		_newTurn(GAME.getGameTurn())
		hit = _booksGaps.get(iPlayer)
		if hit is not None and hit[0] == key and not GAME.isNetworkMultiPlayer():
			return hit[1]
	lOut = _grantable(pPlayer, GC.getTeam(iTeam))
	_booksGaps[iPlayer] = (key, lOut)
	return lOut


def _bookEvents():
	global _booksEventIds
	if _booksEventIds is None:
		_booksEventIds = (_id("event", D.BOOKS_EVENTS[0]), _id("event", D.BOOKS_EVENTS[1]))
	return _booksEventIds


def _asker(iPlayer):
	"""(player, team) of a living player that is no NPC (round 7's rule: minor civilizations are asked too)."""
	if iPlayer < 0 or iPlayer >= GC.getMAX_PC_PLAYERS():
		return None, -1
	pPlayer = GC.getPlayer(iPlayer)
	if pPlayer is None or not pPlayer.isAlive() or pPlayer.isNPC():
		return None, -1
	iTeam = pPlayer.getTeam()
	if iTeam < 0:
		return None, -1
	return pPlayer, iTeam


def _humanToBeAsked(iAsker):
	"""Round 7's order of the offers (HzTapestry._humanToBeAsked): no AI player enters its books while a living
	human player other than iAsker has MIN_GAPS grantable technologies and has not chosen (the record of a choice
	is visible for three game turns, CvPlayer::checkExpireEvent)."""
	for iPlayerX in range(GC.getMAX_PC_PLAYERS()):
		if iPlayerX == iAsker:
			continue
		pPlayerX = GC.getPlayer(iPlayerX)
		if pPlayerX is None or not pPlayerX.isAlive() or not pPlayerX.isHuman():
			continue
		bAnswered = False
		for iEvent in _bookEvents():
			if iEvent >= 0 and pPlayerX.getEventOccured(iEvent) is not None:
				bAnswered = True
		if bAnswered:
			continue
		iTeamX = pPlayerX.getTeam()
		if iTeamX >= 0 and len(_teamGrantable(iPlayerX, pPlayerX, iTeamX, False)) >= MIN_GAPS:
			return True
	return False


def _canOldBooks(argsList):
	iPlayer = int(argsList[0].ePlayer)
	pPlayer, iTeam = _asker(iPlayer)
	if pPlayer is None:
		return False
	if pPlayer.isHuman():
		return len(_teamGrantable(iPlayer, pPlayer, iTeam, False)) >= MIN_GAPS
	if GC.getTeam(iTeam).isHuman():
		return False			# the human member decides for the team
	if len(_teamGrantable(iPlayer, pPlayer, iTeam, False)) < MIN_GAPS:
		return False
	return not _humanToBeAsked(iPlayer)


def canOldBooks(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_DA_OLD_BOOKS_2. False on any failure."""
	try:
		return _canOldBooks(argsList)
	except:
		_log("canOldBooks")
		return False


def canDefer(argsList):
	"""Event PythonCanDo of the second choice: human players only, so that an AI always enters its books."""
	try:
		pPlayer = GC.getPlayer(int(argsList[1].ePlayer))
		return pPlayer is not None and bool(pPlayer.isHuman())
	except:
		_log("canDefer")
		return False


def doOldBooks(argsList):
	"""Event PythonCallback of the first choice: enter every grantable technology, computed anew, prerequisites
	first, silently (CvTeam::setHasTech with bFirst False, bAnnounce False); one line to the team's human players."""
	try:
		iPlayer = int(argsList[1].ePlayer)
		pPlayer, iTeam = _asker(iPlayer)
		if pPlayer is None:
			return
		pTeam = GC.getTeam(iTeam)
		lTechs = _teamGrantable(iPlayer, pPlayer, iTeam, True)
		nDone = 0
		for iTech in lTechs:
			try:
				if not pTeam.isHasTech(iTech):
					pTeam.setHasTech(iTech, True, iPlayer, False, False)
					nDone += 1
			except:
				_log("doOldBooks: setHasTech")
		_booksGaps.clear()
		booksLog.append((GC.getGame().getGameTurn(), iPlayer, iTeam, nDone, len(lTechs)))
		szText = CyTranslator().getText("TXT_KEY_HZ_CRESCENDO_OLD_BOOKS_DONE", (nDone,))
		iColor = GC.getInfoTypeForString("COLOR_TECH_TEXT")
		for iPlayerX in range(GC.getMAX_PC_PLAYERS()):
			pPlayerX = GC.getPlayer(iPlayerX)
			if pPlayerX is not None and pPlayerX.isAlive() and pPlayerX.getTeam() == iTeam and pPlayerX.isHuman():
				CyInterface().addMessage(iPlayerX, False, MESSAGE_TIME, szText, None, 0, None, iColor, -1, -1, False,
					False)
	except:
		_log("doOldBooks")


def getOldBooksHelp(argsList):
	"""Event PythonHelp of both choices: choice 1 - how many, the first HELP_NAMES by name, the time warning;
	choice 2 - what declining means. Empty on failure."""
	try:
		TR = CyTranslator()
		iEvent = int(argsList[0])
		if iEvent >= 0 and iEvent == _bookEvents()[1]:
			return TR.getText("TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_2_HELP", ())
		iPlayer = int(argsList[1].ePlayer)
		pPlayer, iTeam = _asker(iPlayer)
		if pPlayer is None:
			return u""
		lTechs = _teamGrantable(iPlayer, pPlayer, iTeam, False)
		szText = TR.getText("TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_1_HELP", (len(lTechs),))
		names = []
		for iTech in lTechs[:HELP_NAMES]:
			names.append(GC.getTechInfo(iTech).getDescription())
		if names:
			szText = szText + u"\n" + u", ".join(names)
			if len(lTechs) > HELP_NAMES:
				szText = szText + u" " + TR.getText("TXT_KEY_HZ_CRESCENDO_AND_MORE", (len(lTechs) - HELP_NAMES,))
			szText = szText + u".\n" + TR.getText("TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_1_HELP_TIME", ())
		return szText
	except:
		_log("getOldBooksHelp")
		return u""


def booksReport():
	"""For tests and the bench: [(player, team, is human, [Types it would be granted])]. Changes nothing."""
	out = []
	try:
		for iPlayer in range(GC.getMAX_PC_PLAYERS()):
			pPlayer, iTeam = _asker(iPlayer)
			if pPlayer is None:
				continue
			lTypes = []
			for iTech in _grantable(pPlayer, GC.getTeam(iTeam)):
				lTypes.append(GC.getTechInfo(iTech).getType())
			out.append((iPlayer, iTeam, bool(pPlayer.isHuman()), lTypes))
	except:
		_log("booksReport")
	return out


# ------------------------------------------------------------------------------------------------ 7. self-check
WRAPPERS = ("hzCrescendoPulse", "hzCrescendoStoryTurn", "hzCrescendoCanOldBooks", "hzCrescendoCanDefer",
	"hzCrescendoDoOldBooks", "hzCrescendoOldBooksHelp", "hzFilterOffer", "hzFilterCanDecline", "hzFilterWarn",
	"hzFilterTrial", "hzFilterCanReady", "hzFilterRecord", "hzCrescendoPrepared", "hzSwarmEpilogue")


def selfCheck():
	"""For the bench (PYTHON_SPEC 6): every Type of every table resolves or is reported; each victory exists and at
	least one loaded building carries a threshold for it (a victory without any condition is won by every team at
	once, ENGINE_FACTS_R8_ENDGAME 1b); each marker exists and cannot be built (iCost -1); the Assembly has a
	secretary vote; the triggers and the wrappers exist. Returns the number of problems; every problem and a summary
	go to PythonDbg.log (stdout), the victory problems also to PythonErr.log."""
	problems = []
	try:
		def need(kind, lTypes, sWhat):
			for sType in lTypes:
				if sType and _id(kind, sType) < 0:
					problems.append("%s: %s is not in the game" % (sWhat, sType))
		need("victory", D.VICTORIES, "victory")
		lStations = []
		for sKey, sVictory, stations in D.DESTINIES:
			for iNum, sType, sKind in stations:
				lStations.append(sType)
		need("building", lStations, "station")
		need("building", D.CAPSTONES_R8, "capstone (round 8)")
		lCap7 = []
		for sBatch, sType in D.CAPSTONES_R7:
			lCap7.append(sType)
		need("building", lCap7, "capstone (round 7)")
		need("building", D.DEPARTURE_HALLS, "departure hall")
		need("building", D.TERRAFORMED_WONDERS, "terraformed wonder")
		need("terrain", D.MARS_TERRAINS, "Martian terrain")
		need("build", (D.TERRAFORM_MARS_BUILD,), "terraforming build")
		need("votesource", (D.ASSEMBLY_SOURCE,), "vote source")
		need("building", (D.ASSEMBLY_BUILDING, D.FILTER_ACCEPTED, D.FILTER_DECLINED, D.SWARM_COORDINATOR), "building")
		need("building", D.TRACKED, "granted building")
		need("trigger", (D.SWARM_EPILOGUE_TRIGGER,), "trigger")
		for sType in D.TRACKED:
			i = _id("building", sType)
			if i >= 0 and GC.getBuildingInfo(i).getProductionCost() != -1:
				problems.append("granted building %s can be built (iCost %d)" % (sType,
					GC.getBuildingInfo(i).getProductionCost()))
		need("vote", (D.SECRETARY_VOTE,) + tuple(D.CHARTER_VOTES), "Assembly vote")
		if not D.SECRETARY_VOTE:
			problems.append("Assembly: no secretary vote in the table (batch DC) - First Speaker can never be granted")
		lGate = []
		for sEra, sTech in D.ERA_GATEWAYS:
			lGate.append(sTech)
		need("tech", lGate, "era gateway")
		lEra = []
		for sEra, sTech in D.ERA_GATEWAYS:
			lEra.append(sEra)
		need("era", lEra + [D.STELLAR_ERA], "era")
		need("trigger", (D.PULSE_TRIGGER, D.BOOKS_TRIGGER, D.FILTER_OFFER_TRIGGER), "trigger")
		need("event", D.BOOKS_EVENTS, "event")
		for row in D.FILTERS:
			need("trigger", (row[2], row[3]), "filter %d trigger" % row[0])
			need("event", tuple(row[4]) + (row[5], row[6], row[7]), "filter %d event" % row[0])
			for alt in row[8]:
				if alt[0] == "tech":
					need("tech", (alt[1],), "filter %d alternative" % row[0])
				elif alt[0] == "building":
					need("building", (alt[1],), "filter %d alternative" % row[0])
		nTech = 0
		for sType, sThread, sEra, bStellar in D.R8_TECHS:
			if _id("tech", sType) < 0:
				nTech += 1
		if nTech:
			problems.append("Old Books 2: %d of %d round-8 technologies are not in the game" % (nTech, len(D.R8_TECHS)))
		# each victory: at least one building with a threshold for it
		nB = GC.getNumBuildingInfos()
		for sVictory in D.VICTORIES:
			iV = _id("victory", sVictory)
			if iV < 0:
				continue
			nCarriers = 0
			for i in range(nB):
				if GC.getBuildingInfo(i).getVictoryThreshold(iV) > 0:
					nCarriers += 1
			if nCarriers == 0:
				szLoud = ("%s HAS NO BUILDING THRESHOLD: every team would win it at once - the destiny batches are "
					"missing" % sVictory)
				problems.append(szLoud)
				try:
					sys.stderr.write("HzCrescendo selfCheck: " + szLoud + "\n")
				except:
					pass
		# each marker: unbuildable
		for sMarker, sRule, sGate, sOften in D.MARKERS:
			i = _id("building", sMarker)
			if i >= 0 and GC.getBuildingInfo(i).getProductionCost() != -1:
				problems.append("marker %s has iCost %d, not -1" % (sMarker, GC.getBuildingInfo(i).getProductionCost()))
			if sRule not in _RULES:
				problems.append("marker %s: no rule %s" % (sMarker, sRule))
		iSource = _id("votesource", D.ASSEMBLY_SOURCE)
		if iSource >= 0 and not GC.getGame().canHaveSecretaryGeneral(iSource):
			problems.append("Assembly: the vote source has no secretary vote - First Speaker can never be granted")
		# the wrappers the XML names
		try:
			import CvRandomEventInterface
			for sName in WRAPPERS:
				if not hasattr(CvRandomEventInterface, sName):
					problems.append("wrapper %s is missing from CvRandomEventInterface.py" % sName)
		except:
			problems.append("CvRandomEventInterface could not be imported")
		if _records() is None:
			problems.append("SdToolKit cannot be used: the Great Filters cannot be paced")
		if _id("property", D.PREPAREDNESS_PROPERTY) < 0:
			problems.append("Preparedness: %s is not in the game - prepared-city story choices never offered"
				% D.PREPAREDNESS_PROPERTY)
		if D.PREPARED_LEVEL is None:
			problems.append("Preparedness: no PREPARED_LEVEL in the table (batch YP) - prepared-city choices never offered")
	except:
		_log("selfCheck")
		problems.append("selfCheck itself failed (see PythonErr.log)")
	try:
		for s in problems:
			sys.stdout.write("HzCrescendo selfCheck: %s\n" % s)
		sys.stdout.write("HzCrescendo selfCheck: %d problems\n" % len(problems))
	except:
		pass
	return len(problems)
