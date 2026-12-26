## HzAtlas.py - Horizons pack, round 6 "Atlas", batch AY: the Great Survey.
##
## Installed as Assets\Python\Contrib\HzAtlas.py by HorizonsDev\staging\AY\_work\apply_core_patch_ay.py, which also
## adds the only callers (every inserted block is fenced by "# horizons-atlas begin" / "# horizons-atlas end"):
##   Platyping\NaturalWonders.py      placeNaturalWonders()  -> earthPlan()
##   EntryPoints\CvRandomEventInterface.py  canDoNewVolcano  -> isNaturalWonderPlot()
##   EntryPoints\CvRandomEventInterface.py  hzAtlasCanDoSurvey / hzAtlasCanCommission / hzAtlasDoSurvey /
##                                          hzAtlasSurveyHelp -> canDoSurvey / canCommission / doSurvey / getSurveyHelp
##                                          (EVENTTRIGGER_HZ_GREAT_SURVEY and its two events, Horizons_AY_*.xml)
##   EntryPoints\CvRandomEventInterface.py  hzAtlasStoryTurn -> storyTurn (the story pacer of the round-6 stories:
##                                          EVENTTRIGGER_HZ_AV_* (batches AV, AW), _AO_*, _AX_*)
##   PrivateMaps\C2C_Sol.py (revision 3)    afterGeneration -> deferEarthWonders() / placeDeferredEarth()
##
## Multiplayer: every answer that can change the game (canDoSurvey, storyTurn, the placements) is a pure function of
## the game state and the XML; the random numbers are the game's synchronised ones. The module keeps only caches whose
## content every machine computes identically (feature / trigger tables) or re-verifies against the map (_present).
##
## Defensive by design: every entry point catches its own exceptions, writes the FIRST failure of each entry point to
## PythonErr.log and returns the safe default (no quota skips = the map script behaves as before the patch, nothing
## placed, survey not possible, empty help text, "not a natural wonder" = the volcano event's own list decides).
##
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
from CvPythonExtensions import *

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
PREFIX = "FEATURE_PLATY_HZ_NW_"
NW_MARK = "_PLATY_"		# every natural wonder of the mod has it in its Type (map script, reveal popup, pedia)

# ROUND6_GUIDE.md, table AN (28) and table AS (18): Type = PREFIX + name
EARTH_NAMES = (
	"GRAND_CANYON", "MONUMENT_VALLEY", "BEAR_LODGE", "GIANT_SEQUOIAS", "GREAT_GEYSIR", "TORRES_DEL_PAINE",
	"SALAR_DE_UYUNI", "IGUAZU_FALLS", "PERITO_MORENO", "GALAPAGOS", "MATTERHORN", "MAELSTROM", "CAPPADOCIA",
	"TSINGY", "RICHAT", "DALLOL", "SOSSUSVLEI", "BAOBABS", "ZHANGJIAJIE", "ZHANGYE_DANXIA", "KAILASH",
	"HA_LONG_BAY", "CHOCOLATE_HILLS", "HEAVEN_LAKE", "BUNGLE_BUNGLE", "TWELVE_APOSTLES", "EREBUS",
	"GREAT_BLUE_HOLE")
SPACE_NAMES = (
	"TYCHO", "SHACKLETON", "CALORIS", "MAXWELL_MONTES", "OLYMPUS_MONS", "VALLES_MARINERIS", "GREAT_RED_SPOT",
	"LOKI_PATERA", "CONAMARA_CHAOS", "VALHALLA", "SATURN_HEXAGON", "SHANGRI_LA", "TIGER_STRIPES", "WUNDA",
	"GREAT_DARK_SPOT", "TRITON_GEYSERS", "HALLEY", "ARROKOTH")

# How many of the Earth wonders a map gets (XML\GameInfo\CIV4WorldInfo.xml Types). Huge and larger: all of them.
# Space wonders are never limited. A world size not named here (none exists today) gets QUOTA_UNKNOWN_SIZE.
EARTH_QUOTA = {
	"WORLDSIZE_DUEL": 8,
	"WORLDSIZE_TINY": 12,
	"WORLDSIZE_SMALL": 16,
	"WORLDSIZE_STANDARD": 20,
	"WORLDSIZE_LARGE": 24,
}
EARTH_ALL_SIZES = ("WORLDSIZE_HUGE", "WORLDSIZE_GIANT", "WORLDSIZE_GIGANTIC")
QUOTA_UNKNOWN_SIZE = 20

SPACING = 2					# no other natural wonder in the square of this radius (as NaturalWonders.py)
MESSAGE_TIME = 12
MESSAGE_COLOR = 44			# the colour NaturalWonders.checkReveal uses for its wonder messages

# The story pacer.
# Cyclic slots: (Type prefix, period, step). A trigger of that prefix may fire only on game turns where
# turn % period == (rank * step) % period, rank = its position in trigger-index order (= XML file order) among the
# triggers of the same prefix. AV and AW both use EVENTTRIGGER_HZ_AV_ (46 stories, at most four on one turn); outbound
# reports two turns apart.
STORY_PACE = (
	("EVENTTRIGGER_HZ_AV_", 12, 1),
	("EVENTTRIGGER_HZ_AO_", 30, 2),
)
# Worldship letters (batch AX), timed from the player's first departure: letter r may fire once the game turn is at
# least 12 * (r + 1) turns after the departure turn (lower bound only - no letter is ever lost). Rank = position in
# this list (the author's narrative order, hard-coded on purpose); the departure = the earliest of these buildings.
AX_LETTERS = (
	"EVENTTRIGGER_HZ_AX_SUN_A_STAR", "EVENTTRIGGER_HZ_AX_HELIOPAUSE", "EVENTTRIGGER_HZ_AX_THE_FOCUS",
	"EVENTTRIGGER_HZ_AX_FIRST_HARVEST", "EVENTTRIGGER_HZ_AX_FIRST_CHILD", "EVENTTRIGGER_HZ_AX_THE_VOTE",
	"EVENTTRIGGER_HZ_AX_SILENCE", "EVENTTRIGGER_HZ_AX_OLD_SONGS")
AX_HALLS = (
	"BUILDING_HZ_DEPARTURE_ALPHA_CENTAURI", "BUILDING_HZ_DEPARTURE_BARNARDS_STAR",
	"BUILDING_HZ_DEPARTURE_EPSILON_ERIDANI", "BUILDING_HZ_DEPARTURE_ROSS_128", "BUILDING_HZ_DEPARTURE_TAU_CETI",
	"BUILDING_HZ_DEPARTURE_TEEGARDENS_STAR")
AX_SPACING = 12

# Map scripts that change Earth's terrain after the shared generator (C2C_Sol revision 3: fixEarthClimate) call
# deferEarthWonders() before MGU.placeC2CBonuses() and placeDeferredEarth() after their fix. A switch that is not used
# within DEFER_MAX_SECONDS of being set (or on a map of another size) is ignored and cleared.
DEFER_MAX_SECONDS = 600

# ------------------------------------------------------------------------------------------------ test switches
# OFF in normal play. A bench scenario (HorizonsDev\staging\AY\TESTPLAN.md) turns them on with setTestMode():
#   TEST_ACTIVE_AS_HUMAN  canDoSurvey treats the ACTIVE player as human although the unattended harness runs it as AI
#                         (the AI then answers the popup itself: it takes the first possible choice, "Commission")
#   TEST_FORCE_CHOICE     2 = "Commission the survey" is not possible, so the AI takes choice 2; 0 = normal
TEST_ACTIVE_AS_HUMAN = False
TEST_FORCE_CHOICE = 0


def setTestMode(bActiveAsHuman=True, iForceChoice=0):
	global TEST_ACTIVE_AS_HUMAN, TEST_FORCE_CHOICE
	TEST_ACTIVE_AS_HUMAN = bActiveAsHuman
	TEST_FORCE_CHOICE = iForceChoice


# ---------------------------------------------------------------------------------------------------------- state
# Session memory only - nothing is written into the save (BUG owns the game script data, ENGINE_FACTS_R6 E):
_errors = []			# entry points that have failed once (each is logged only the first time)
_featureCache = None	# (dict index -> Type of every _PLATY_ feature, earth list, space list, other HZ list)
_terrainCache = {}		# feature index -> terrain indices of its TerrainBooleans
_present = None			# (x, y, feature) where an HZ wonder was last seen: re-verified by one plot read per use
_lastCount = None		# ((numPlots, game turn), number of wonders the survey could place) - help text only
_storyTable = None		# trigger index -> ("cycle", period, slot) or ("ax", rank) (XML only)
_hallCache = None		# building indices of AX_HALLS that exist (XML only)
_departCache = {}		# {(player, game turn): departure year or None} - this turn only, recomputed each turn
_defer = 0				# 0 off; 1 set by deferEarthWonders, not yet used; 2 the map script skipped the Earth wonders
_deferToken = None		# (numPlots, time) when the switch was set


def resetCaches():
	"""Forget everything this module remembers (tests; harmless at any time)."""
	global _featureCache, _terrainCache, _present, _lastCount, _storyTable, _hallCache, _departCache
	global _defer, _deferToken
	_featureCache = None
	_terrainCache = {}
	_present = None
	_lastCount = None
	_storyTable = None
	_hallCache = None
	_departCache = {}
	_defer = 0
	_deferToken = None


def _note(where):
	"""Log a non-exception condition once per session."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzAtlas: %s - safe default used; not logged again\n" % where)
	except:
		pass


def _log(where):
	if where in _errors:
		return
	_errors.append(where)
	try:
		sys.stderr.write("HzAtlas: %s failed - safe default used; further failures of it are not logged\n" % where)
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


# ------------------------------------------------------------------------------------------------- feature tables
def _features():
	global _featureCache
	if _featureCache is None:
		platy = {}
		earth = []
		space = []
		other = []
		for i in range(GC.getNumFeatureInfos()):
			info = GC.getFeatureInfo(i)
			if info is None:
				continue
			sType = info.getType()
			if sType.find(NW_MARK) < 0:
				continue
			platy[i] = sType
			if sType.startswith(PREFIX):
				sName = sType[len(PREFIX):]
				if sName in EARTH_NAMES:
					earth.append(i)
				elif sName in SPACE_NAMES:
					space.append(i)
				else:
					other.append(i)		# a later HZ wonder not in the tables: placed like a space wonder (no quota)
		_featureCache = (platy, earth, space, other)
	return _featureCache


def _terrains(iFeature):
	lTerrains = _terrainCache.get(iFeature)
	if lTerrains is None:
		info = GC.getFeatureInfo(iFeature)
		lTerrains = []
		for iTerrain in range(GC.getNumTerrainInfos()):
			if info.isTerrain(iTerrain):
				lTerrains.append(iTerrain)
		_terrainCache[iFeature] = lTerrains
	return lTerrains


def _earthQuota(nEarth):
	sType = None
	iSize = int(GC.getMap().getWorldSize())
	if iSize >= 0 and iSize < GC.getNumWorldInfos():
		sType = GC.getWorldInfo(iSize).getType()
	if sType in EARTH_ALL_SIZES:
		return nEarth
	iQuota = EARTH_QUOTA.get(sType, QUOTA_UNKNOWN_SIZE)
	if iQuota > nEarth:
		return nEarth
	return iQuota


# ----------------------------------------------------------------------------------------- 1. map generation quota
def _now():
	try:
		import time
		return time.time()
	except:
		return None


def deferEarthWonders():
	"""Called by a map script BEFORE MGU.placeC2CBonuses(): this map generation places no Horizons Earth wonder (old and
	space wonders as usual); the script calls placeDeferredEarth() once its own terrain fix is done."""
	global _defer, _deferToken
	try:
		_defer = 1
		_deferToken = (GC.getMap().numPlots(), _now())
	except:
		_defer = 0
		_deferToken = None
		_log("deferEarthWonders")


def _takeDefer():
	"""At the start of each generation plan: True if this generation must skip the Earth wonders. Only a switch set for
	this map (same number of plots, set within DEFER_MAX_SECONDS) counts; anything older is cleared."""
	global _defer, _deferToken
	state = _defer
	token = _deferToken
	_defer = 0
	_deferToken = None
	if state != 1 or token is None:
		return False
	try:
		if token[0] != GC.getMap().numPlots():
			return False
		now = _now()
		if token[1] is not None and now is not None and not (0 <= now - token[1] <= DEFER_MAX_SECONDS):
			return False
	except:
		return False
	_defer = 2
	return True


def placeDeferredEarth():
	"""Called by the map script after its terrain fix: if this generation skipped the Earth wonders, place them now -
	the survey's placement (quota counted in successes, random choice, feature index order) on the final terrains.
	Clears the switch in every case. Returns [(feature, x, y), ...]."""
	global _defer
	placed = []
	try:
		state = _defer
		_defer = 0
		if state == 2:
			_placeMissing(placed)
	except:
		_log("placeDeferredEarth")
	return placed


class _EarthOrder:
	"""The order in which the patched NaturalWonders.placeNaturalWonders visits the features: index order, except that
	the Horizons Earth wonders - taken out of their places - are visited as one block, in a random order, where the
	first of them stands. Everything else (the 22 old wonders first, the space wonders in their file order) keeps its
	index order. The shuffle is drawn LAZILY when the loop first reaches the block, so everything placed before it sees
	exactly the random sequence of the original script. Indexing never raises: if the shuffle fails, the block keeps
	index order (the quota count in the loop still holds)."""

	def __init__(self, n, earth):
		self.n = n
		self.earth = earth			# Horizons Earth wonders, index order (not empty)
		self.start = earth[0]		# position of the block: every index before it is not an Earth wonder
		self.order = None

	def __len__(self):
		return self.n

	def __getitem__(self, i):
		if i < self.start:
			return i
		if self.order is None:
			try:
				isEarth = {}
				for iFeature in self.earth:
					isEarth[iFeature] = 1
				rest = []
				for iFeature in range(self.start, self.n):
					if iFeature not in isEarth:
						rest.append(iFeature)
				pool = list(self.earth)
				shuffled = []
				GAME = GC.getGame()
				while pool:
					shuffled.append(pool.pop(GAME.getSorenRandNum(len(pool), "HzAtlas order")))
				self.order = list(range(self.start)) + shuffled + rest
			except:
				_log("earthPlan order")
				self.order = list(range(self.n))
		return self.order[i]


def earthPlan():
	"""For the patched map script: (order, earth, quota). order: the visiting order (len = number of features);
	earth: dict of the Horizons Earth wonders the quota applies to; quota: how many of them may be PLACED - the loop
	counts its successes and skips the rest once the quota is reached, so a wonder that finds no plot leaves its slot
	to the next one. Huge and larger maps (quota = all): plain index order, no quota, no random number drawn at all.
	On any failure: (None, {}, 0) - the patched script then falls back to plain index order and no quota (= the
	original script)."""
	try:
		n = GC.getNumFeatureInfos()
		platy, earth, space, other = _features()
		isEarth = {}
		for iFeature in earth:
			isEarth[iFeature] = 1
		if _takeDefer():
			return list(range(n)), isEarth, 0		# deferred: every Earth wonder skipped, no random number
		nQuota = _earthQuota(len(earth))
		if not earth or nQuota >= len(earth):
			return list(range(n)), {}, 0
		return _EarthOrder(n, list(earth)), isEarth, nQuota
	except:
		_log("earthPlan")
		return None, {}, 0


def earthQuotaSkips():
	"""Round-6 first version of the map-script interface, kept so that a game whose NaturalWonders.py still carries
	the first patch keeps working until apply_core_patch_ay.py replaces it. Feature indices of the Horizons Earth
	wonders the map script must NOT place on this map (a random choice with the game's synchronised random, drawn once
	per map). Space wonders are never skipped. Empty set on any failure."""
	try:
		platy, earth, space, other = _features()
		pool = list(earth)
		if _takeDefer():
			return set(pool)
		nKeep = _earthQuota(len(pool))
		if nKeep >= len(pool):
			return set()		# Huge and larger maps: all of them, and no random number is drawn
		GAME = GC.getGame()
		for i in range(nKeep):
			pool.pop(GAME.getSorenRandNum(len(pool), "HzAtlas quota"))
		return set(pool)
	except:
		_log("earthQuotaSkips")
		return set()


# ------------------------------------------------------------------------------------------------------ map scan
def _square(iIndex, iW, iH, bWrapX, bWrapY):
	"""Plot indices of the (2 * SPACING + 1) square around a plot, wrapping like CyMap.plot does."""
	x = iIndex % iW
	y = iIndex // iW
	lOut = []
	for dy in range(-SPACING, SPACING + 1):
		yy = y + dy
		if yy < 0 or yy >= iH:
			if not bWrapY:
				continue
			yy = yy % iH
		for dx in range(-SPACING, SPACING + 1):
			xx = x + dx
			if xx < 0 or xx >= iW:
				if not bWrapX:
					continue
				xx = xx % iW
			lOut.append(yy * iW + xx)
	return lOut


def _scan(bStopAtHz):
	"""One pass over the map. With bStopAtHz it stops at the first Horizons wonder met (remembered in _present) and
	returns None. Otherwise it returns what the survey needs: which wonders are missing, their candidate plots, and
	the plots no new wonder may take because a natural wonder is within SPACING."""
	global _present
	platy, earth, space, other = _features()
	hz = {}
	for iFeature in earth + space + other:
		hz[iFeature] = 1
	MAP = GC.getMap()
	iW = MAP.getGridWidth()
	iH = MAP.getGridHeight()
	plots = MAP.plots()			# one engine call; index order (x = i % width, y = i // width)

	present = {}				# HZ feature -> plot index
	wonders = []				# plot indices of every _PLATY_ feature (old or new)
	free = []					# plot indices without any feature
	iIndex = 0
	for pPlot in plots:
		iFeature = pPlot.getFeatureType()
		if iFeature < 0:
			free.append(iIndex)
		elif iFeature in platy:
			wonders.append(iIndex)
			if iFeature in hz:
				present[iFeature] = iIndex
				if bStopAtHz:
					_present = (iIndex % iW, iIndex // iW, iFeature)
					return None
		iIndex += 1

	nEarthPresent = 0
	for iFeature in earth:
		if iFeature in present:
			nEarthPresent += 1
	iQuota = _earthQuota(len(earth)) - nEarthPresent
	if iQuota < 0:
		iQuota = 0
	earthMissing = []
	if iQuota > 0:
		for iFeature in earth:
			if iFeature not in present:
				earthMissing.append(iFeature)
	othersMissing = []
	for iFeature in space + other:
		if iFeature not in present:
			othersMissing.append(iFeature)

	# terrain first: a featureless plot is looked at further only if one of the missing wonders may stand on it
	byTerrain = {}
	for iFeature in earthMissing + othersMissing:
		for iTerrain in _terrains(iFeature):
			if iTerrain in byTerrain:
				byTerrain[iTerrain].append(iFeature)
			else:
				byTerrain[iTerrain] = [iFeature]
	cands = {}
	if byTerrain:
		for iIndex in free:
			pPlot = plots[iIndex]
			lFeatures = byTerrain.get(pPlot.getTerrainType())
			if not lFeatures:
				continue
			if pPlot.getBonusType(-1) >= 0:		# the real resource, whoever can see it
				continue
			if pPlot.getRouteType() >= 0:
				continue
			if pPlot.isCity():
				continue
			if pPlot.getNumUnits() > 0:		# a peak wonder would strand them, a hazard wonder would hurt them
				continue
			for iFeature in lFeatures:
				# refuses peaks, improvements, wrong terrain, hills for flatland wonders, coast / river rules
				if pPlot.canHaveFeature(iFeature):
					if iFeature in cands:
						cands[iFeature].append(iIndex)
					else:
						cands[iFeature] = [iIndex]

	bWrapX = MAP.isWrapX()
	bWrapY = MAP.isWrapY()
	blocked = {}
	for iIndex in wonders:
		for j in _square(iIndex, iW, iH, bWrapX, bWrapY):
			blocked[j] = 1

	return {"plots": plots, "w": iW, "h": iH, "wrapX": bWrapX, "wrapY": bWrapY, "present": present,
		"earthMissing": earthMissing, "othersMissing": othersMissing, "quota": iQuota, "cands": cands,
		"blocked": blocked}


def _hasRoom(scan, iFeature):
	blocked = scan["blocked"]
	for iIndex in scan["cands"].get(iFeature, ()):
		if iIndex not in blocked:
			return True
	return False


def _countPlaceable(scan):
	"""How many wonders a survey run now would place at most (no random number used: wonders placed during the run
	can only block each other, so the true number is between 1 and this whenever this is not 0)."""
	nEarth = 0
	for iFeature in scan["earthMissing"]:
		if _hasRoom(scan, iFeature):
			nEarth += 1
	if nEarth > scan["quota"]:
		nEarth = scan["quota"]
	nOther = 0
	for iFeature in scan["othersMissing"]:
		if _hasRoom(scan, iFeature):
			nOther += 1
	return nEarth + nOther


# ------------------------------------------------------------------------------------------------ 2. the survey
def _placeOne(scan, iFeature, placed, GAME):
	global _present
	blocked = scan["blocked"]
	lFree = []
	for iIndex in scan["cands"].get(iFeature, ()):
		if iIndex not in blocked:
			lFree.append(iIndex)
	while lFree:
		iIndex = lFree.pop(GAME.getSorenRandNum(len(lFree), "HzAtlas plot"))
		pPlot = scan["plots"][iIndex]
		if not pPlot.canHaveFeature(iFeature):		# cannot happen within one call; costs one engine call
			continue
		pPlot.setFeatureType(iFeature, 0)
		for j in _square(iIndex, scan["w"], scan["h"], scan["wrapX"], scan["wrapY"]):
			blocked[j] = 1
		x = iIndex % scan["w"]
		y = iIndex // scan["w"]
		placed.append((iFeature, x, y))
		_present = (x, y, iFeature)
		return True
	return False


def _placeMissing(placed):
	"""Wonders are placed in FEATURE INDEX ORDER, as the map script does: the FeatureInfos files are ordered on purpose
	(batch AS: small moons first, a giant after its moons, on a shared body the wonder with fewer plots first), so
	that the spacing rule does not starve a wonder with few candidate plots. Only the choices are random: WHICH Earth
	wonders fill the quota, and the plot of each."""
	global _defer
	_defer = 0								# the defer switch never outlives a placement
	scan = _scan(False)
	GAME = GC.getGame()
	pool = list(scan["earthMissing"])		# index order
	isEarth = {}
	for iFeature in pool:
		isEarth[iFeature] = 1
	iQuota = scan["quota"]
	batch = []
	while pool and len(batch) < iQuota:
		batch.append(pool.pop(GAME.getSorenRandNum(len(pool), "HzAtlas quota")))
	batch = batch + scan["othersMissing"]	# space (and any later Horizons wonder): every missing one
	nEarth = 0
	while batch:
		batch.sort()
		for iFeature in batch:
			if _placeOne(scan, iFeature, placed, GAME) and iFeature in isEarth:
				nEarth += 1
		# an Earth wonder that found no room lets another one try, until the quota is reached or none is left
		batch = []
		while pool and nEarth + len(batch) < iQuota:
			batch.append(pool.pop(GAME.getSorenRandNum(len(pool), "HzAtlas quota")))


def placeMissing():
	"""Put every Horizons natural wonder that is not on the map yet (Earth ones up to the map's quota) on a random
	plot by the map script's rules: canHaveFeature, no resource, no other natural wonder within SPACING plots
	(including the ones placed by this call); never on a city, route, improvement or a plot where units stand.
	One copy each; existing
	features are never touched. Returns [(feature, x, y), ...] of what was placed (on a failure: what was placed
	before it)."""
	placed = []
	try:
		_placeMissing(placed)
	except:
		_log("placeMissing")
	return placed


# ---------------------------------------------------------------------------------------------- 3. the trigger
def _isSurveyPlayer(ePlayer):
	if TEST_ACTIVE_AS_HUMAN and ePlayer == GC.getGame().getActivePlayer():
		return True
	return GC.getPlayer(ePlayer).isHuman()


def _stillPresent():
	"""True if the Horizons wonder seen earlier is still on its plot (wonders never disappear in play; loading another
	game in the same session simply fails this test, so a remembered answer is never stale)."""
	global _present
	if _present is None:
		return False
	x, y, iFeature = _present
	MAP = GC.getMap()
	if x < MAP.getGridWidth() and y < MAP.getGridHeight():
		if MAP.plot(x, y).getFeatureType() == iFeature:
			return True
	_present = None
	return False


def _canDoSurvey(argsList):
	# Multiplayer: every machine runs this in the synchronised turn and must give the same answer, so nothing here
	# depends on per-machine memory: _present is only a shortcut whose answer is re-verified against the map, and a
	# map without Horizons wonders is scanned every time it is asked (it fires at once if anything can be placed).
	global _lastCount
	ePlayer = argsList[0].ePlayer
	if not _isSurveyPlayer(ePlayer):
		return False					# AI players: two engine calls, no scan
	GAME = GC.getGame()
	if GAME.GetWorldBuilderMode():
		return False
	if _stillPresent():
		return False					# the map has Horizons wonders: the survey is not needed
	scan = _scan(True)
	if scan is None:
		return False					# met a Horizons wonder (now remembered in _present)
	n = _countPlaceable(scan)
	_lastCount = ((GC.getMap().numPlots(), GAME.getGameTurn()), n)
	return n > 0


def canDoSurvey(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_GREAT_SURVEY, argsList = (EventTriggeredData,). True only for a human
	player, outside WorldBuilder, when no Horizons natural wonder is on the map and at least one can be placed."""
	try:
		return _canDoSurvey(argsList)
	except:
		_log("canDoSurvey")
		return False


def canCommission(argsList):
	"""Event PythonCanDo of EVENT_HZ_GREAT_SURVEY_1, argsList = (eEvent, EventTriggeredData). Always True in play;
	False only when a test scenario forces the other choice (TEST_FORCE_CHOICE = 2)."""
	return TEST_FORCE_CHOICE != 2


# -------------------------------------------------------------------------------------------- 4. the choice
def _report(argsList, placed):
	ePlayer = argsList[1].ePlayer
	if not _isSurveyPlayer(ePlayer):
		return
	import CvUtil
	TRNSLTR = CyTranslator()
	MAP = GC.getMap()
	iTeam = GC.getPlayer(ePlayer).getTeam()
	seen = []
	for iFeature, x, y in placed:
		if MAP.plot(x, y).isRevealed(iTeam, False):
			seen.append((iFeature, x, y))
	if placed:
		szText = TRNSLTR.getText("TXT_KEY_HZ_ATLAS_SURVEY_DONE", (len(placed), len(seen)))
	else:
		szText = TRNSLTR.getText("TXT_KEY_HZ_ATLAS_SURVEY_NONE", ())
	CvUtil.sendMessage(szText, ePlayer, MESSAGE_TIME, None, ColorTypes(MESSAGE_COLOR), bForce=False)
	# plots the player has already seen get a message that points at them; the others are left to be discovered
	# (NaturalWonder_EM.onPlotRevealed shows the usual discovery popup when they are revealed)
	for iFeature, x, y in seen:
		info = GC.getFeatureInfo(iFeature)
		CvUtil.sendMessage(TRNSLTR.getText("TXT_KEY_HZ_ATLAS_CHARTED", (info.getDescription(),)), ePlayer,
			MESSAGE_TIME, info.getButton(), ColorTypes(MESSAGE_COLOR), x, y, True, True, bForce=False)


def doSurvey(argsList):
	"""Event PythonCallback of EVENT_HZ_GREAT_SURVEY_1, argsList = (eEvent, EventTriggeredData): place the missing
	wonders and tell the player. No gold."""
	placed = []
	try:
		_placeMissing(placed)
	except:
		_log("doSurvey")
	try:
		_report(argsList, placed)
	except:
		_log("doSurvey report")


def _helpCount():
	global _lastCount
	GAME = GC.getGame()
	key = (GC.getMap().numPlots(), GAME.getGameTurn())
	if _lastCount is not None and _lastCount[0] == key:
		return _lastCount[1]
	n = _countPlaceable(_scan(False))
	_lastCount = (key, n)
	return n


def getSurveyHelp(argsList):
	"""Event PythonHelp of EVENT_HZ_GREAT_SURVEY_1, argsList = (eEvent, EventTriggeredData): one line."""
	try:
		return CyTranslator().getText("TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP", (_helpCount(),))
	except:
		_log("getSurveyHelp")
		return u""


# ------------------------------------------------------------------------------------------- 5. the volcano guard
def isNaturalWonderPlot(pPlot):
	"""True if the plot's feature is a natural wonder (Type contains _PLATY_). False on any failure."""
	try:
		iFeature = pPlot.getFeatureType()
		if iFeature < 0:
			return False
		return iFeature in _features()[0]
	except:
		_log("isNaturalWonderPlot")
		return False


# ------------------------------------------------------------------------------------------------ 6. story pacer
def _stories():
	"""trigger index -> ("cycle", period, slot) for every trigger whose Type has a STORY_PACE prefix, ("ax", rank) for
	the AX_LETTERS. Built once per session from the XML alone (trigger index order = file order), so every machine of a
	multiplayer game builds the same."""
	global _storyTable
	if _storyTable is None:
		table = {}
		rank = {}
		for iTrigger in range(GC.getNumEventTriggerInfos()):
			sType = GC.getEventTriggerInfo(iTrigger).getType()
			if sType in AX_LETTERS:
				table[iTrigger] = ("ax", list(AX_LETTERS).index(sType))
				continue
			for sPrefix, iPeriod, iStep in STORY_PACE:
				if sType.startswith(sPrefix):
					iRank = rank.get(sPrefix, 0)
					rank[sPrefix] = iRank + 1
					table[iTrigger] = ("cycle", iPeriod, (iRank * iStep) % iPeriod)
					break
		_storyTable = table
	return _storyTable


def _halls():
	global _hallCache
	if _hallCache is None:
		halls = []
		for sType in AX_HALLS:
			iBuilding = GC.getInfoTypeForString(sType)
			if iBuilding >= 0:
				halls.append(iBuilding)
		_hallCache = halls
	return _hallCache


def _departureYear(ePlayer, iTurn):
	"""The game year of the player's first departure: the earliest original build time of a Departure Hall in any of
	its cities (CvCity::changeHasBuilding records getGameTurnYear()). None if it has none. Kept for this turn only
	(the eight letter triggers of one player ask in the same doEvents pass); recomputed every turn."""
	global _departCache
	key = (ePlayer, iTurn)
	if key in _departCache:
		return _departCache[key]
	pPlayer = GC.getPlayer(ePlayer)
	have = []
	for iHall in _halls():
		if pPlayer.hasBuilding(iHall):			# any city has it
			have.append(iHall)
	iYear = None
	if have:
		for pCity in pPlayer.cities():
			for iHall in have:
				if pCity.hasBuilding(iHall):
					iTime = pCity.getBuildingOriginalTime(iHall)
					if iYear is None or iTime < iYear:
						iYear = iTime
	for k in list(_departCache.keys()):
		if k[1] != iTurn:
			del _departCache[k]
	_departCache[key] = iYear
	return iYear


def _letterAllowed(ePlayer, iRank):
	"""Letter iRank is allowed once the game turn is >= departure turn + AX_SPACING * (iRank + 1), the departure turn
	T0 being the LATEST turn whose year is <= the departure year t0 (never early; a few turns late at most when several
	turns share a year). Constant time: with Tr = turn - AX_SPACING * (iRank + 1) + 1, allowed iff Tr >= 1 and
	year(Tr) > t0 (years never decrease with turns). No hall: True, noted once."""
	GAME = GC.getGame()
	iTurn = GAME.getGameTurn()
	iYear = _departureYear(ePlayer, iTurn)
	if iYear is None:
		_note("storyTurn: a worldship letter asked by a player without a Departure Hall")
		return True
	iTr = iTurn - AX_SPACING * (iRank + 1) + 1
	return iTr >= 1 and GAME.getTurnYear(iTr) > iYear


def storyTurn(argsList):
	"""Trigger PythonCanDo of the paced stories (hzAtlasStoryTurn), argsList = (EventTriggeredData,).
	AV / AW / AO: True only on the trigger's own turn slot, game turn % period == slot - stateless, deterministic.
	AX letters: timed from the player's first departure (_letterAllowed) - deterministic from the game state.
	Any other trigger: True. On any error: True (an unpaced story is better than one that never comes), logged once."""
	try:
		data = argsList[0]
		pace = _stories().get(int(data.eTrigger))
		if pace is None:
			return True
		if pace[0] == "ax":
			return _letterAllowed(data.ePlayer, pace[1])
		return GC.getGame().getGameTurn() % pace[1] == pace[2]
	except:
		_log("storyTurn")
		return True
