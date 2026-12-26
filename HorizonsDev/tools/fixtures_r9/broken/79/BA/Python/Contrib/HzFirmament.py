## HzFirmament.py - Horizons pack, round 9 "Firmament", batch BA: the Lodes survey (the map resources of open space of
## batch BR for a game that began before round 9) and the first-copy guarantee that round 7's Prospectors use as well.
##
## Installed as Assets\Python\Contrib\HzFirmament.py (a pack file of batch BA). Its callers are added by
## HorizonsDev\staging\BA\_work\apply_core_patch_ba.py (every inserted block is fenced by "# horizons-firmament begin"
## / "# horizons-firmament end"):
##   EntryPoints\CvRandomEventInterface.py  hzFirmamentCanSurvey / hzFirmamentCanSend / hzFirmamentDoSurvey /
##                                          hzFirmamentSurveyHelp -> canSurvey / canSend / doSurvey / getSurveyHelp
##                                          (EVENTTRIGGER_HZ_LODES_SURVEY and its two events, Horizons_BA_*.xml)
##   Contrib\HzTapestry.py                  round 7's _doProspect -> _firstCopy -> firstCopy(): when round 7's own
##                                          question places the resources of LODES, the first copy of each goes near
##                                          a habitat in the same way
## The specification is HorizonsDev\staging\BR\prospectors_BR.md (decisions 11, 17 and 20 of round 9).
##
## WHY A QUESTION OF ITS OWN. Round 7's Prospectors (HzTapestry section 8) place every map resource whose Type begins
## with BONUS_HZ_ - once per game. In a game where that question has been answered it never comes again, and in a game
## where round 7's resources stand the 14 of round 9 are too few of that set to make it ask. So round 9 asks with its
## own trigger and the EXPLICIT list LODES (generated from batch BR's XML).
##
## THE GATE (canSurvey): a human player (or the test switch), not WorldBuilder; at least two thirds of LODES have no
## copy on the map; at least one of the missing ones has ground (one scan, kept for the game turn; "no ground" kept for
## the session). While ROUND 7's gate holds (two thirds of its own set missing) round 7's question may be asked in this
## very turn - Python cannot see whether a trigger has fired - so round 9 waits: it says no in the first turn in which
## it sees round 7's gate hold and remembers that turn. If round 7's gate still holds in a LATER turn, round 7's question
## has been asked and declined (or it found no ground), and round 9 asks. If round 7's question placed the resources,
## round 9's own gate is false for ever. After a reload the one-turn wait can happen once more.
##
## WHAT CHOICE 1 DOES (doSurvey), all inside the event callback with the game's synchronised random numbers:
## one scan for LODES (round 7's _scanFor); then for each resource in list order: the engine's count (round 7's
## _target = CvMapGenerator::calculateNumBonusesToAdd); THE FIRST COPY (firstCopy, below) if the resource has no copy
## on the map; then the remaining copies uniformly by round 7's rules (_placeBonus: unimproved plots first, spacing as
## canPlaceBonusAt); then a report to the player who chose.
##
## THE FIRST COPY (firstCopy, decision 11): an orbital city is a city of any living player whose own plot is open space
## (ORBITAL_TERRAINS); it is eligible for a resource when its work radius holds a plot that the scan found for the
## resource and that is still free. One eligible city is drawn at random; inside its radius the plot is drawn from the
## first non-empty group of: unimproved and owned by the city's owner, other unimproved, improved and owned, other
## improved - inside each group plots without a feature first. A city plot is never taken (the scan leaves cities out).
## No orbital city eligible: the resource gets no such copy and is placed uniformly like any other.
##
## THE WORK RADIUS. CvCity::getNumCityPlots has no Python binding. A city's radius is taken as 21 plots (radius 2),
## 9 plots when the city has no culture level or the "larger cities" option is on (then the radius depends on things
## Python cannot read), and widened to 37 plots (the O'Neill radius 3) or 21 when the city works a plot of that ring
## (CvCity::canWork refuses plots beyond getNumCityPlots). So a chosen plot always lies inside the radius that
## CvCity::hasRawVicinityBonus reads. CyCity.isWorkingPlot takes a CyPlot (from getCityIndexPlot), not an index; if
## that test fails anyway, the smaller radius is kept and the city still counts (logged once as "work radius").
##
## Defensive by design: every entry point catches its own exceptions, writes the FIRST failure of each to PythonErr.log
## and returns the safe default (question not asked; choice 1 possible - the callback then decides; nothing placed;
## empty help). firstCopy returns None on any failure, and round 7's placement then goes on as before.
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
# ---- LODES: generated by HorizonsDev\staging\BA\_work\gen_ba.py from staging\BR (do not edit by hand) - begin
LODES = (
	"BONUS_HZ_GEOSTATIONARY_ARC",
	"BONUS_HZ_LAGRANGE_POINT",
	"BONUS_HZ_MINIMOON",
	"BONUS_HZ_GRAVEYARD_ORBIT",
	"BONUS_HZ_LOW_ENERGY_CORRIDOR",
	"BONUS_HZ_EXTINCT_COMET",
	"BONUS_HZ_CARBONACEOUS_ASTEROID",
	"BONUS_HZ_EARTH_TROJAN",
	"BONUS_HZ_TROJAN_SWARM",
	"BONUS_HZ_CENTAUR_PLANETOID",
	"BONUS_HZ_JUPITER_FAMILY_COMET",
	"BONUS_HZ_SCATTERED_DISC_OBJECT",
	"BONUS_HZ_GRAVITATIONAL_FOCUS",
	"BONUS_HZ_HELIOPAUSE",
)
# ---- LODES - end

SURVEY_SHARE = (2, 3)			# the question comes while at least two thirds of LODES have no copy
SURVEY_EVENTS = ("EVENT_HZ_LODES_SURVEY_1", "EVENT_HZ_LODES_SURVEY_2")
# a city standing on one of these terrains is an orbital city (free-flying habitat); Luna, Mars, Venus, Mercury, the
# asteroid surfaces, the moons and the giants are other terrains
ORBITAL_TERRAINS = ("TERRAIN_CISLUNAR_SPACE", "TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM",
	"TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_ORBIT")
MESSAGE_TIME = 12
# the city plots in the engine's order (CvGlobals.cpp, aiCityPlotX / aiCityPlotY): index 0 the city, 1-8 radius 1,
# 9-20 radius 2, 21-36 radius 3
CITY_PLOT_DX = (0,
	0, 1, 1, 1, 0, -1, -1, -1,
	0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1,
	0, 1, 2, 3, 3, 3, 2, 1, 0, -1, -2, -3, -3, -3, -2, -1)
CITY_PLOT_DY = (0,
	1, 1, 0, -1, -1, -1, 0, 1,
	2, 2, 1, 0, -1, -2, -2, -2, -1, 0, 1, 2,
	3, 3, 2, 1, 0, -1, -2, -3, -3, -3, -2, -1, 0, 1, 2, 3)
RING_1 = 9
RING_2 = 21
RING_3 = 37

# ------------------------------------------------------------------------------------------------ test switches
# OFF in normal play. A bench scenario turns them on with setTestMode():
#   TEST_ACTIVE_AS_HUMAN  canSurvey treats the ACTIVE player as human although the unattended harness runs it as AI
#                         (the AI then answers the popup itself: it takes the first possible choice)
#   TEST_FORCE_CHOICE     2 = choice 1 is not possible, so the AI takes choice 2; 0 = normal
TEST_ACTIVE_AS_HUMAN = False
TEST_FORCE_CHOICE = 0


def setTestMode(bActiveAsHuman=True, iForceChoice=0):
	global TEST_ACTIVE_AS_HUMAN, TEST_FORCE_CHOICE
	TEST_ACTIVE_AS_HUMAN = bActiveAsHuman
	TEST_FORCE_CHOICE = iForceChoice

# ---------------------------------------------------------------------------------------------------------- state
# Session memory only - nothing is written into the save:
_errors = []			# entry points that have failed once (each is logged only the first time)
_lodeCache = None		# [the resources of LODES that this game's map-resource list holds, in LODES order] - XML only
_lodeSetCache = None	# {bonus: 1} of the same
_terrainCache = None	# {terrain: 1} of ORBITAL_TERRAINS - XML only
_eventCache = None		# (id of EVENT_HZ_LODES_SURVEY_1, id of EVENT_HZ_LODES_SURVEY_2) - XML only
_viewCache = None		# ((plots of the map, game turn), [missing resources of LODES that have a plot]) - this turn only
_noGroundCache = None	# (plots of the map, (the missing resources)) of a map found to have no plot for any of them
_waitTurn = None		# the game turn in which round 7's gate was first seen holding (round 9 waits that turn)
surveyLog = []			# (game turn, player, finds placed, kinds found, {Type: copies}, seconds or None, {Type: copies
						# wanted}, {Type: (x, y) of the first copy near a habitat}) of every survey of this session -
						# for tests and the bench; never read by the game


def resetCaches():
	"""Forget everything this module remembers (tests; harmless at any time)."""
	global _lodeCache, _lodeSetCache, _terrainCache, _eventCache, _viewCache, _noGroundCache, _waitTurn
	_lodeCache = None
	_lodeSetCache = None
	_terrainCache = None
	_eventCache = None
	_viewCache = None
	_noGroundCache = None
	_waitTurn = None
	del surveyLog[:]


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzFirmament: %s failed (%s: %s) - safe default used; further failures of it are not "
			"logged\n" % (where, getattr(t, "__name__", t), v))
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
		f = getattr(time, "perf_counter", None)
		if f is None:
			f = time.clock
		return f()
	except:
		return None


def _tapestry():
	"""Round 7's module: its scan, count and placement functions are used here (an ImportError when it is missing)."""
	import HzTapestry
	return HzTapestry


def _tapestryOrNone():
	"""Round 7's module, or None when it cannot be imported (round 7 removed): then there is nothing to place with,
	the question is not asked and nothing is logged."""
	try:
		return _tapestry()
	except:
		return None

# ------------------------------------------------------------------------------------------------ 1. what is what
def _isAsked(ePlayer):
	"""A human player - or, with the test switch, the active player."""
	if TEST_ACTIVE_AS_HUMAN and ePlayer == GC.getGame().getActivePlayer():
		return True
	pPlayer = GC.getPlayer(ePlayer)
	return pPlayer is not None and bool(pPlayer.isHuman())


def _lodes():
	"""[the resources of LODES in this game], in LODES order: the entries of the engine's map-resource list
	(iPlacementOrder > -1) whose Type is in LODES. A Type the game does not have is left out. Read once per session."""
	global _lodeCache, _lodeSetCache
	if _lodeCache is None:
		byType = {}
		for i in range(GC.getNumMapBonuses()):
			iBonus = GC.getMapBonus(i)
			info = GC.getBonusInfo(iBonus)
			if info is not None:
				byType[info.getType()] = iBonus
		out = []
		for sType in LODES:
			if sType in byType:
				out.append(byType[sType])
		_lodeCache = out
		_lodeSetCache = dict.fromkeys(out, 1)
	return _lodeCache


def isLode(iBonus):
	_lodes()
	return iBonus in _lodeSetCache


def _missingLodes():
	"""The resources of LODES that have no copy on the map (CyMap.getNumBonuses: a stored count, one call each)."""
	MAP = GC.getMap()
	out = []
	for iBonus in _lodes():
		if MAP.getNumBonuses(iBonus) == 0:
			out.append(iBonus)
	return out


def _orbitalTerrains():
	global _terrainCache
	if _terrainCache is None:
		d = {}
		for i in range(GC.getNumTerrainInfos()):
			if GC.getTerrainInfo(i).getType() in ORBITAL_TERRAINS:
				d[i] = 1
		_terrainCache = d
	return _terrainCache


def _events():
	global _eventCache
	if _eventCache is None:
		ids = [-1, -1]
		for i in range(GC.getNumEventInfos()):
			sType = GC.getEventInfo(i).getType()
			if sType == SURVEY_EVENTS[0]:
				ids[0] = i
			elif sType == SURVEY_EVENTS[1]:
				ids[1] = i
		_eventCache = (ids[0], ids[1])
	return _eventCache


def _roundSevenFirst():
	"""True while round 9 must leave the turn to round 7's question: round 7's gate holds (at least two thirds of
	ITS set have no copy - HzTapestry._missing / _newMapBonuses) and this is the first turn in which round 9 sees it
	hold. False when round 7's module is missing, when its gate does not hold, or in any later turn."""
	global _waitTurn
	try:
		HzT = _tapestry()
		lNew = HzT._newMapBonuses()
		lMissing = HzT._missing()
		share = HzT.PROSPECT_SHARE
	except:
		return False
	if not lNew or len(lMissing) * share[1] < len(lNew) * share[0]:
		return False
	iTurn = GC.getGame().getGameTurn()
	if _waitTurn is None or iTurn <= _waitTurn:
		_waitTurn = iTurn			# a smaller turn: another game was loaded - wait in it as well
		return True
	return False

# ---------------------------------------------------------------------------------------------- 2. the trigger
def _view(bDisplayOnly):
	"""[the missing resources of LODES that have at least one plot to stand on], in LODES order. One map scan, no
	random number. Remembered for the game turn (the trigger's test asks first, then the popup when it opens, the help
	line on every hover, the engine again when the choice is made); in a network game only the help line uses it."""
	global _viewCache
	GAME = GC.getGame()
	key = (GC.getMap().numPlots(), GAME.getGameTurn())
	if _viewCache is not None and _viewCache[0] == key:
		if bDisplayOnly or not GAME.isNetworkMultiPlayer():
			return _viewCache[1]
	out = []
	lMissing = _missingLodes()
	HzT = _tapestryOrNone()
	if lMissing and HzT is not None:
		scan = HzT._scanFor(lMissing)
		for iBonus in lMissing:
			if scan["cands"][iBonus][0] or scan["cands"][iBonus][1]:
				out.append(iBonus)
	_viewCache = (key, out)
	return out


def _canSurvey(argsList):
	global _noGroundCache
	ePlayer = int(argsList[0].ePlayer)
	if not _isAsked(ePlayer):
		return False				# AI players: one or two engine calls
	GAME = GC.getGame()
	if GAME.GetWorldBuilderMode():
		return False
	lLodes = _lodes()
	if not lLodes:
		return False
	lMissing = _missingLodes()
	if len(lMissing) * SURVEY_SHARE[1] < len(lLodes) * SURVEY_SHARE[0]:
		return False				# the usual answer after the survey or on a new map: one stored count per resource
	if _tapestryOrNone() is None:
		return False				# round 7's module is missing: nothing to place with
	if _roundSevenFirst():
		return False				# round 7's question may come in this turn and places these resources too
	if GAME.isNetworkMultiPlayer():
		return True					# game state only, no scan on every machine: choice 1 may then show greyed
	key = (GC.getMap().numPlots(), tuple(lMissing))
	if _noGroundCache == key:
		return False
	if _view(False):
		return True
	_noGroundCache = key
	return False


def canSurvey(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_LODES_SURVEY, argsList = (EventTriggeredData,). True only for a human
	player, outside WorldBuilder, while at least two thirds of LODES have no copy on the map, at least one of those has
	a plot to stand on, and round 7's question does not take this turn. False on any failure."""
	try:
		return _canSurvey(argsList)
	except:
		_log("canSurvey")
		return False


def canSend(argsList):
	"""Event PythonCanDo of EVENT_HZ_LODES_SURVEY_1, argsList = (eEvent, EventTriggeredData): True if at least one
	missing resource has a plot to stand on; False when a test forces choice 2. True on any failure (the callback then
	decides)."""
	try:
		if TEST_FORCE_CHOICE == 2:
			return False
		return len(_view(False)) > 0
	except:
		_log("canSend")
		return True


def _help(argsList):
	TR = CyTranslator()
	eEvent = int(argsList[0])
	if eEvent >= 0 and eEvent == _events()[1]:
		return TR.getText("TXT_KEY_EVENT_HZ_LODES_SURVEY_2_HELP", ())
	lView = _view(True)
	if not lView:
		return TR.getText("TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP_NONE", ())
	names = []
	for iBonus in lView:
		names.append(GC.getBonusInfo(iBonus).getDescription())
	return TR.getText("TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP", (len(lView),)) + u"\n" + u", ".join(names) + u"."


def getSurveyHelp(argsList):
	"""Event PythonHelp of both choices, argsList = (eEvent, EventTriggeredData): choice 1 - how many of the missing
	resources have a place on this map, and their names; choice 2 - that the question does not come again. Draws no
	random number. An empty text on any failure."""
	try:
		return _help(argsList)
	except:
		_log("getSurveyHelp")
		return u""

# ------------------------------------------------------------------------------------- 3. the first copy near a habitat
def _worksRing(city, iFirst, iLast):
	"""True when the city works a plot of city-plot index iFirst ... iLast - 1. The Python binding of
	CyCity.isWorkingPlot takes a CyPlot, NOT an index (CyCity.h 391: isWorkingPlot(const CyPlot&); the loader's help
	text "bool (iIndex)" is wrong), so the plot is fetched with CyCity.getCityIndexPlot(int) first (CyCity.cpp 100-107:
	None where the index falls off the map)."""
	for i in range(iFirst, iLast):
		pPlot = city.getCityIndexPlot(i)
		if pPlot is not None and city.isWorkingPlot(pPlot):
			return True
	return False


def _cityPlots(city, scan):
	"""[plot indices of the city's work radius, the city plot left out], in the engine's order - see "THE WORK RADIUS"
	at the top. The plot indices are those of the scan (y * width + x), wrapped as CvMap::plot wraps."""
	n = RING_1
	try:
		bLarger = GC.getGame().isOption(GameOptionTypes.GAMEOPTION_EXP_LARGER_CITIES)
	except:
		bLarger = True
	if not bLarger and city.getCultureLevel() != -1:
		n = RING_2
	try:
		if _worksRing(city, RING_2, RING_3):
			n = RING_3
		elif n == RING_1 and _worksRing(city, RING_1, RING_2):
			n = RING_2
	except:
		_log("work radius")			# the radius stays the smaller, certain one; the city still counts
	iW = scan["w"]
	iH = scan["h"]
	x = city.getX()
	y = city.getY()
	out = []
	seen = {y * iW + x: 1}
	for i in range(1, n):
		xx = x + CITY_PLOT_DX[i]
		yy = y + CITY_PLOT_DY[i]
		if xx < 0 or xx >= iW:
			if not scan["wrapX"]:
				continue
			xx = xx % iW
		if yy < 0 or yy >= iH:
			if not scan["wrapY"]:
				continue
			yy = yy % iH
		j = yy * iW + xx
		if j not in seen:
			seen[j] = 1
			out.append(j)
	return out


def _orbitalCities(scan):
	"""[(owner, CyCity, [radius plot indices])] of every orbital city of every living player (barbarians and other
	non-civilization players included when they hold one). Built once per scan and kept in it; a city whose engine
	calls fail is left out (logged once), the others count."""
	lCities = scan.get("hzOrbital")
	if lCities is not None:
		return lCities
	lCities = []
	scan["hzOrbital"] = lCities		# kept even if this pass fails part-way: never rebuilt for the same scan
	terrains = _orbitalTerrains()
	if terrains:
		plots = scan["plots"]
		iW = scan["w"]
		for iPlayer in range(GC.getMAX_PLAYERS()):
			pPlayer = GC.getPlayer(iPlayer)
			if pPlayer is None or not pPlayer.isAlive():
				continue
			for city in pPlayer.cities():
				try:
					if plots[city.getY() * iW + city.getX()].getTerrainType() in terrains:
						lCities.append((iPlayer, city, _cityPlots(city, scan)))
				except:
					_log("orbital city")
	return lCities


def _firstCopy(scan, iBonus, lPlaced):
	if not isLode(iBonus):
		return None
	if GC.getMap().getNumBonuses(iBonus) != 0:
		return None					# a copy stands already (round 7's question or the engine's own discovery)
	lUnimproved, lImproved = scan["cands"][iBonus]
	group = {}						# candidate plot -> 0 without an improvement, 4 improved
	for j in lImproved:
		group[j] = 4
	for j in lUnimproved:
		group[j] = 0
	if not group:
		return None
	bonusAt = scan["bonusAt"]
	lEligible = []
	for entry in _orbitalCities(scan):
		for j in entry[2]:
			if j in group and j not in bonusAt:
				lEligible.append(entry)
				break
	if not lEligible:
		return None					# no habitat reaches this resource's ground: uniform placement only
	GAME = GC.getGame()
	iOwner, city, lRadius = lEligible[GAME.getSorenRandNum(len(lEligible), "HzFirmament city")]
	# 0 unimproved owned, 1 the same with a feature, 2 unimproved other, 3 with a feature, 4-7 the same improved
	tiers = [[], [], [], [], [], [], [], []]
	plots = scan["plots"]
	for j in lRadius:
		if j in group and j not in bonusAt:
			pPlot = plots[j]
			k = group[j]
			if pPlot.getOwner() != iOwner:
				k += 2
			if pPlot.getFeatureType() >= 0:
				k += 1
			tiers[k].append(j)
	bNoLatitude = iBonus in scan["nolat"]
	HzT = _tapestry()
	for lTier in tiers:
		while lTier:
			j = lTier.pop(GAME.getSorenRandNum(len(lTier), "HzFirmament plot"))
			if not plots[j].canHaveBonus(iBonus, bNoLatitude):
				continue			# cannot happen within one callback; costs one engine call
			# placed, recorded in the scan (bonusAt, eligibility) and in lPlaced; the uniform copies that follow keep
			# their spacing range from it (round 7's _placeBonus closes the range around every copy in bonusAt)
			HzT._setBonus(scan, iBonus, j, lPlaced, {}, 0)
			return (iOwner, city, j)
	return None


def firstCopy(scan, iBonus, lPlaced):
	"""THE FIRST COPY (decision 11; see the top of the module). scan = round 7's scan dict (HzTapestry._scanFor),
	lPlaced = the list of (x, y) of this resource's new copies (the copy is appended). For a resource of LODES that has
	no copy on the map: place one copy in the work radius of a random eligible orbital city and return (owner, CyCity,
	plot index); None when the resource is not one of LODES, has a copy, no orbital city is eligible, or anything fails.
	Draws getSorenRandNum twice ("HzFirmament city", "HzFirmament plot") when it places - callback only."""
	try:
		return _firstCopy(scan, iBonus, lPlaced)
	except:
		_log("firstCopy")
		return None

# ----------------------------------------------------------------------------------------------- 4. the choice
def _report(ePlayer, lLodes, placed, near):
	"""Tell the player who chose: one summary line, then one line for every resource found that its team can see
	(reveal technology known): "<resource> found near <city>" pointing at the first copy when the team has revealed
	its plot and the city's, else "<resource>: <n> found" pointing at a revealed copy if there is one."""
	if not _isAsked(ePlayer):
		return
	import CvUtil
	TR = CyTranslator()
	MAP = GC.getMap()
	iW = MAP.getGridWidth()
	lFound = []
	nFinds = 0
	for iBonus in lLodes:
		if placed.get(iBonus):
			lFound.append(iBonus)
			nFinds += len(placed[iBonus])
	iColor = GC.getInfoTypeForString("COLOR_HIGHLIGHT_TEXT")
	if nFinds:
		szText = TR.getText("TXT_KEY_HZ_LODES_DONE", (nFinds, len(lFound)))
	else:
		szText = TR.getText("TXT_KEY_HZ_LODES_NONE", ())
	CvUtil.sendMessage(szText, ePlayer, MESSAGE_TIME, eColor=iColor, bForce=False)
	iTeam = GC.getPlayer(ePlayer).getTeam()
	if iTeam < 0:
		return
	pTeam = GC.getTeam(iTeam)
	for iBonus in lFound:
		info = GC.getBonusInfo(iBonus)
		iTech = info.getTechReveal()
		if iTech >= 0 and not pTeam.isHasTech(iTech):
			continue
		szLine = None
		at = None
		got = near.get(iBonus)
		if got is not None:
			iOwner, city, j = got
			x = j % iW
			y = j // iW
			if MAP.plot(x, y).isRevealed(iTeam, False) and MAP.plot(city.getX(), city.getY()).isRevealed(iTeam, False):
				szLine = TR.getText("TXT_KEY_HZ_LODES_NEAR", (info.getDescription(), city.getName()))
				at = (x, y)
		if szLine is None:
			szLine = TR.getText("TXT_KEY_HZ_LODES_FOUND", (info.getDescription(), len(placed[iBonus])))
			for x, y in placed[iBonus]:
				if MAP.plot(x, y).isRevealed(iTeam, False):
					at = (x, y)
					break
		if at is None:
			CvUtil.sendMessage(szLine, ePlayer, MESSAGE_TIME, info.getButton(), iColor, bForce=False)
		else:
			CvUtil.sendMessage(szLine, ePlayer, MESSAGE_TIME, info.getButton(), iColor, at[0], at[1], True, True,
				bForce=False)


def _doSurvey(argsList):
	global _viewCache
	ePlayer = int(argsList[1].ePlayer)
	t0 = _clock()
	placed = {}
	wanted = {}
	near = {}
	lLodes = _lodes()
	nMissing = len(_missingLodes())
	HzT = _tapestryOrNone()
	if lLodes and HzT is not None:
		MAP = GC.getMap()
		scan = HzT._scanFor(lLodes)
		iWorldSize = int(MAP.getWorldSize())
		for iBonus in lLodes:					# LODES order = the engine's order (placement order 9, index order)
			placed[iBonus] = []
			if not scan["cands"][iBonus][0] and not scan["cands"][iBonus][1]:
				continue						# nowhere to stand: nothing is rolled for it
			try:
				iCount = HzT._target(iBonus, scan["elig"][iBonus], iWorldSize)
				wanted[iBonus] = iCount
				got = firstCopy(scan, iBonus, placed[iBonus])
				if got is not None:
					near[iBonus] = got
				iCount -= MAP.getNumBonuses(iBonus)		# the first copy, and any the engine's discovery put there
				if iCount > 0:
					HzT._placeBonus(scan, iBonus, iCount, iWorldSize, placed[iBonus])
			except:
				_log("doSurvey: placing")
		try:
			HzT._viewCache = None				# round 7's view of this turn is out of date now
		except:
			pass
	_viewCache = None
	fSeconds = None
	t1 = _clock()
	if t0 is not None and t1 is not None:
		fSeconds = t1 - t0
	try:
		counts = {}
		targets = {}
		firsts = {}
		nFinds = 0
		nKinds = 0
		for iBonus in placed.keys():
			n = len(placed[iBonus])
			sType = GC.getBonusInfo(iBonus).getType()
			counts[sType] = n
			targets[sType] = wanted.get(iBonus, 0)
			if iBonus in near:
				firsts[sType] = placed[iBonus][0]
			nFinds += n
			if n:
				nKinds += 1
		surveyLog.append((GC.getGame().getGameTurn(), ePlayer, nFinds, nKinds, counts, fSeconds, targets, firsts))
		szTime = ""
		if fSeconds is not None:
			szTime = " in %.2f s" % fSeconds
		sys.stdout.write("HzFirmament: the Lodes survey - %d finds of %d resources placed, %d of them near a habitat "
			"(%d of the %d resources of open space had no copy on the map)%s\n" % (nFinds, nKinds, len(firsts),
			nMissing, len(lLodes), szTime))
	except:
		pass
	try:
		_report(ePlayer, lLodes, placed, near)
	except:
		_log("doSurvey: report")


def doSurvey(argsList):
	"""Event PythonCallback of EVENT_HZ_LODES_SURVEY_1, argsList = (eEvent, EventTriggeredData): bring every resource
	of LODES up to the number of copies the engine's own formula gives, the first copy of each that has none near an
	orbital city, and tell the player. The map is scanned anew here."""
	try:
		_doSurvey(argsList)
	except:
		_log("doSurvey")


def surveyReport():
	"""For tests and the bench: [(Type, copies on the map, plots that can have it, of those without / with an
	improvement and no city, orbital cities whose radius holds such a plot)] for every resource of LODES. One scan;
	nothing is changed, no random number drawn, nothing remembered."""
	out = []
	try:
		lLodes = _lodes()
		if lLodes:
			MAP = GC.getMap()
			scan = _tapestry()._scanFor(lLodes)
			lCities = _orbitalCities(scan)
			for iBonus in lLodes:
				group = dict.fromkeys(scan["cands"][iBonus][0] + scan["cands"][iBonus][1], 1)
				nCities = 0
				for entry in lCities:
					for j in entry[2]:
						if j in group:
							nCities += 1
							break
				out.append((GC.getBonusInfo(iBonus).getType(), MAP.getNumBonuses(iBonus), scan["elig"][iBonus],
					len(scan["cands"][iBonus][0]), len(scan["cands"][iBonus][1]), nCities))
	except:
		_log("surveyReport")
	return out
