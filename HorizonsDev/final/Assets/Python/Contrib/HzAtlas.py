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

# The Great Survey's choices, told apart by the event id the DLL passes first in argsList. Choice 3 may also use
# worked or wooded land for a wonder that finds no open plot ("reserves").
EVENT_COMMISSION = "EVENT_HZ_GREAT_SURVEY_1"
EVENT_RESERVES = "EVENT_HZ_GREAT_SURVEY_3"
# vegetation a reserve may replace; every other feature (and every natural wonder) is never touched
RESERVE_VEGETATION = (
	"FEATURE_FOREST", "FEATURE_FOREST_YOUNG", "FEATURE_FOREST_BURNT", "FEATURE_JUNGLE", "FEATURE_BAMBOO",
	"FEATURE_CACTUS", "FEATURE_SAVANNA", "FEATURE_VERY_TALL_GRASS", "FEATURE_SWAMP", "FEATURE_PEAT_BOG")
# False: reserves only on plots with vegetation and / or a route, never an improvement. Never removed in any case:
# improvements that act as a city (forts, bunkers, palisades ...: 14 in the XML) and goody huts (2). "Permanent" is not
# tested: CvImprovementInfo::isPermanent has no Python binding in this DLL, and none of the 272 ImprovementInfos of the
# live XML (core + modules, read 2026-11-13) is bPermanent - verify_ay.py re-checks that.
RESERVE_IMPROVED = True
# True: a space wonder that finds no open plot may take a reserve too (on the player's save all 18 found open land;
# team-lead accepts either; the flag lists cover all 46). False: reserves for the 28 Earth wonders only.
RESERVE_SPACE = True
# The FeatureInfo flags CvPlot::canHaveFeature tests that the Python API cannot read (no binding), for all 46 Horizons
# wonders as staged by batches AN and AS (verify_ay.py checks these lists against the XML). bNoCity is bound.
HZ_NO_COAST = ("SHANGRI_LA",)
HZ_COASTAL_ONLY = ("MAELSTROM", "TWELVE_APOSTLES", "GREAT_BLUE_HOLE")
HZ_NO_ADJACENT = ()
HZ_BONUS_ALLOWED = ()		# wonders WITHOUT bNoBonus (none: all 46 refuse a resource plot)

# Map scripts that change Earth's terrain after the shared generator (C2C_Sol revision 3: fixEarthClimate) call
# deferEarthWonders() before MGU.placeC2CBonuses() and placeDeferredEarth() after their fix. A switch that is not used
# within DEFER_MAX_SECONDS of being set (or on a map of another size) is ignored and cleared.
DEFER_MAX_SECONDS = 600

# ------------------------------------------------------------------------------------------------ test switches
# OFF in normal play. A bench scenario (HorizonsDev\staging\AY\TESTPLAN.md) turns them on with setTestMode():
#   TEST_ACTIVE_AS_HUMAN  canDoSurvey treats the ACTIVE player as human although the unattended harness runs it as AI
#                         (the AI then answers the popup itself: it takes the first possible choice, "Commission")
#   TEST_FORCE_CHOICE     2 = choices 1 and 3 are not possible, so the AI takes choice 2 ("Leave the maps");
#                         3 = choice 1 is not possible, so the AI takes choice 3 (reserves); 0 = normal
#                         (the AI takes the first possible choice in the trigger's order 1, 3, 2)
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
_eventIdCache = None	# (id of EVENT_COMMISSION, id of EVENT_RESERVES) (XML only)
_vegCache = None		# {feature index: 1} of RESERVE_VEGETATION (XML only)
_impCache = {}			# improvement index -> may a reserve remove it (XML only)
_flagCache = {}			# feature index -> the canHaveFeature flags _modelAccepts needs (XML only)
_lastCount3 = None		# ((numPlots, game turn), wonders choice 3 could place) - help text / canDo only


def resetCaches():
	"""Forget everything this module remembers (tests; harmless at any time)."""
	global _featureCache, _terrainCache, _present, _lastCount, _storyTable, _hallCache, _departCache
	global _defer, _deferToken, _eventIdCache, _vegCache, _impCache, _lastCount3, _flagCache
	_eventIdCache = None
	_vegCache = None
	_impCache = {}
	_flagCache = {}
	_lastCount3 = None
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


# --------------------------------------------------------------------------------- 2b. reserves (choice 3 only)
def _ids():
	global _eventIdCache
	if _eventIdCache is None:
		_eventIdCache = (GC.getInfoTypeForString(EVENT_COMMISSION), GC.getInfoTypeForString(EVENT_RESERVES))
	return _eventIdCache


def _vegetation():
	global _vegCache
	if _vegCache is None:
		veg = {}
		for sType in RESERVE_VEGETATION:
			iFeature = GC.getInfoTypeForString(sType)
			if iFeature >= 0:
				veg[iFeature] = 1
		_vegCache = veg
	return _vegCache


def _improvementAllowed(iImprovement):
	"""Never an improvement that acts as a city (forts, bunkers ...), a goody hut, or - where the API can tell - a
	permanent one (no binding in this DLL, and no improvement of the installed XML is bPermanent). Anything the API
	cannot answer counts as not allowed."""
	ok = _impCache.get(iImprovement)
	if ok is None:
		ok = False
		try:
			info = GC.getImprovementInfo(iImprovement)
			ok = not info.isActsAsCity() and not info.isGoody()
			fPermanent = getattr(info, "isPermanent", None)
			if ok and fPermanent is not None and fPermanent():
				ok = False
		except:
			ok = False
		_impCache[iImprovement] = ok
	return ok


def _flags(iFeature):
	"""(bRequiresFlatlands, bNoCoast, bCoastalOnly, bNoRiver, bRequiresRiver, bNoAdjacent, bNoCity, bNoBonus) - the
	FeatureInfo flags CvPlot::canHaveFeature reads; the unbound ones from the HZ_* lists (checked against AN / AS)."""
	flags = _flagCache.get(iFeature)
	if flags is None:
		info = GC.getFeatureInfo(iFeature)
		sName = _features()[0][iFeature][len(PREFIX):]
		flags = (info.isRequiresFlatlands(), sName in HZ_NO_COAST, sName in HZ_COASTAL_ONLY, info.isNoRiver(),
			info.isRequiresRiver(), sName in HZ_NO_ADJACENT, info.isNoCity(), sName not in HZ_BONUS_ALLOWED)
		_flagCache[iFeature] = flags
	return flags


def _modelFull(iFeature, pPlot, ctx, iIndex):
	"""The whole of CvPlot::canHaveFeature (CvPlot.cpp 5355-5387) for a plot WITHOUT feature and improvement - used by
	selfCheck() against the engine; _reserveScan applies the first four tests as candidate rules."""
	if pPlot.isPeak():
		return False
	bNoCity = _flags(iFeature)[6]
	if bNoCity and pPlot.isCity():
		return False
	if pPlot.getTerrainType() not in _terrains(iFeature):
		return False
	if _flags(iFeature)[7] and pPlot.getBonusType(-1) >= 0:
		return False
	return _modelAccepts(iFeature, pPlot, ctx, iIndex)


def _neighbours(ctx, iIndex):
	"""Plot indices of the 8 plots around a plot, wrapping as the map does and skipping plots off the map (as
	CvPlot::adjacent() does). ctx: the scan dict, or selfCheck's (keys plots, w, h, wrapX, wrapY)."""
	iW = ctx["w"]
	iH = ctx["h"]
	x = iIndex % iW
	y = iIndex // iW
	out = []
	for dy in (-1, 0, 1):
		yy = y + dy
		if yy < 0 or yy >= iH:
			if not ctx["wrapY"]:
				continue
			yy = yy % iH
		for dx in (-1, 0, 1):
			if dx == 0 and dy == 0:
				continue
			xx = x + dx
			if xx < 0 or xx >= iW:
				if not ctx["wrapX"]:
					continue
				xx = xx % iW
			out.append(yy * iW + xx)
	return out


def _isWaterAt(ctx, iIndex):
	cache = ctx.setdefault("water", {})
	b = cache.get(iIndex)
	if b is None:
		b = ctx["plots"][iIndex].isWater()
		cache[iIndex] = b
	return b


def _coastalAt(ctx, iIndex):
	"""CvPlot::isCoastal() with its DEFAULT iMinWaterSize -1, as canHaveFeature calls it (CvPlot.cpp 1722-1741, CvPlot.h
	221): a water plot with any land neighbour, a land plot with any water neighbour, whatever the size of that water.
	NOT the Python binding CyPlot.isCoastal(), which passes the world's OceanMinAreaSize (CyPlot.cpp) and so differs next
	to small lakes and inside small seas."""
	cache = ctx.setdefault("coastal", {})
	b = cache.get(iIndex)
	if b is None:
		bWater = _isWaterAt(ctx, iIndex)
		b = False
		for j in _neighbours(ctx, iIndex):
			if _isWaterAt(ctx, j) != bWater:
				b = True
				break
		cache[iIndex] = b
	return b


def _modelAccepts(iFeature, pPlot, ctx, iIndex):
	"""CvPlot::canHaveFeature (CvPlot.cpp 5355-5387) for this plot as it would be WITHOUT its feature and improvement,
	computed before anything is touched. Peak, city, terrain and resource are excluded by the candidate rules; the
	flags the API cannot read come from HZ_NO_COAST / HZ_COASTAL_ONLY / HZ_NO_ADJACENT (checked against AN / AS).
	ctx / iIndex: the plot list and wrap flags the neighbour tests use (no CyMap.plot per neighbour)."""
	bFlat, bNoCoast, bCoastalOnly, bNoRiver, bRequiresRiver, bNoAdjacent = _flags(iFeature)[:6]
	if bFlat and pPlot.isHills():
		return False
	if bNoCoast or bCoastalOnly:
		bCoastal = _coastalAt(ctx, iIndex)
		if bNoCoast and bCoastal:
			return False
		if bCoastalOnly and not bCoastal:
			return False
	if bNoRiver or bRequiresRiver:
		bRiver = pPlot.isRiver()
		if bNoRiver and bRiver:
			return False
		if bRequiresRiver and not bRiver:
			return False
	if bNoAdjacent:
		# CvPlot.cpp 5381-5382: a neighbour (on the map) already carries this feature
		for j in _neighbours(ctx, iIndex):
			if ctx["plots"][j].getFeatureType() == iFeature:
				return False
	return True


def _personalised():
	"""GAMEOPTION_MAP_PERSONALIZED: a feature change on a forest / jungle landmark plot deletes the landmark
	(CvPlot.cpp 6980-6984) and Python cannot see landmarks - so no vegetation plot is used as a reserve then."""
	try:
		return GC.getGame().isOption(GameOptionTypes.GAMEOPTION_MAP_PERSONALIZED)
	except:
		return True		# cannot tell: the safe answer


def _reservable(scan):
	"""The missing wonders the second pass may serve: those of the two tables (their unbound flags are known)."""
	platy = _features()[0]
	out = []
	for iFeature in scan["earthMissing"] + scan["othersMissing"]:
		sName = platy[iFeature][len(PREFIX):]
		if sName in EARTH_NAMES or (RESERVE_SPACE and sName in SPACE_NAMES):
			out.append(iFeature)
	return out


def _reserveScan(scan):
	"""For the missing wonders: {feature: ([plots without an improvement: vegetation and / or a route], [improved
	plots])}. A second pass over the map, made only when choice 3, its help line or a survey with no open land needs it.
	A plot qualifies if: one of the wonder's terrains; no resource, city, unit, peak; its feature (if any) is plain
	vegetation - and none at all with the personalised-map option; its improvement (if any) may be removed; and
	_modelAccepts. Plots that are entirely open belong to the first pass and are left out. Nothing is changed."""
	res = scan.get("reserve")
	if res is not None:
		return res
	res = {}
	veg = _vegetation()
	if _personalised():
		veg = {}
	byTerrain = {}
	for iFeature in _reservable(scan):
		for iTerrain in _terrains(iFeature):
			if iTerrain in byTerrain:
				byTerrain[iTerrain].append(iFeature)
			else:
				byTerrain[iTerrain] = [iFeature]
	if byTerrain:
		plots = scan["plots"]
		for iIndex in range(len(plots)):
			pPlot = plots[iIndex]
			iFeat = pPlot.getFeatureType()
			if iFeat >= 0 and iFeat not in veg:
				continue
			lFeatures = byTerrain.get(pPlot.getTerrainType())
			if not lFeatures:
				continue
			iImp = pPlot.getImprovementType()
			if iFeat < 0 and iImp < 0 and pPlot.getRouteType() < 0:
				continue
			if pPlot.getBonusType(-1) >= 0 or pPlot.isCity() or pPlot.getNumUnits() > 0 or pPlot.isPeak():
				continue
			iGroup = 0
			if iImp >= 0:
				if not RESERVE_IMPROVED or not _improvementAllowed(iImp):
					continue
				iGroup = 1
			for iFeature in lFeatures:
				if _modelAccepts(iFeature, pPlot, scan, iIndex):
					if iFeature not in res:
						res[iFeature] = ([], [])
					res[iFeature][iGroup].append(iIndex)
	scan["reserve"] = res
	return res


def _hasReserveRoom(scan, iFeature):
	blocked = scan["blocked"]
	lists = _reserveScan(scan).get(iFeature)
	if lists:
		for lIndices in lists:
			for iIndex in lIndices:
				if iIndex not in blocked:
					return True
	return False


def _countWithReserves(scan):
	"""Like _countPlaceable, with a wonder counting if it has an open plot OR a reserve (upper bound)."""
	nEarth = 0
	for iFeature in scan["earthMissing"]:
		if _hasRoom(scan, iFeature) or _hasReserveRoom(scan, iFeature):
			nEarth += 1
	if nEarth > scan["quota"]:
		nEarth = scan["quota"]
	nOther = 0
	for iFeature in scan["othersMissing"]:
		if _hasRoom(scan, iFeature) or _hasReserveRoom(scan, iFeature):
			nOther += 1
	return nEarth + nOther


def _placeReserve(scan, iFeature, placed, GAME, stats):
	"""Second pass for one wonder that found no open plot: plots without an improvement first, improved plots last,
	random within each group (synchronised random). There is no put-back path (re-adding an improvement fires
	improvementBuilt - a farm under Conscription creates a militia unit - resets its upgrade progress and pushes its
	culture again; notes_AY.md "Version 4"):
	- a plot with neither feature nor improvement (route only): the engine's canHaveFeature decides, as in the first
	  pass - asking touches nothing;
	- a plot with an improvement and / or vegetation: _modelAccepts (the exact copy of canHaveFeature, proven by
	  selfCheck()) has already decided in _reserveScan; the improvement is removed (as a pillage would) and the wonder
	  set over the vegetation in ONE setFeatureType call (clean: CvPlot.cpp 6942-7087 replaces the old feature's yield
	  by the new one and touches the improvement only when the new feature is none; never a vegetation plot on
	  personalised maps, where a landmark could go)."""
	global _present
	lists = _reserveScan(scan).get(iFeature)
	if not lists:
		return False
	blocked = scan["blocked"]
	for lIndices in lists:
		lFree = []
		for iIndex in lIndices:
			if iIndex not in blocked:
				lFree.append(iIndex)
		while lFree:
			iIndex = lFree.pop(GAME.getSorenRandNum(len(lFree), "HzAtlas reserve"))
			pPlot = scan["plots"][iIndex]
			iImp = pPlot.getImprovementType()
			iFeat = pPlot.getFeatureType()
			if iImp < 0 and iFeat < 0:
				if not pPlot.canHaveFeature(iFeature):
					continue
			elif iImp >= 0:
				getattr(pPlot, "clearImprovements", lambda: pPlot.setImprovementType(-1))()  # Horizons r10 Strata (was: pPlot.setImprovementType(-1))
			pPlot.setFeatureType(iFeature, 0)
			for j in _square(iIndex, scan["w"], scan["h"], scan["wrapX"], scan["wrapY"]):
				blocked[j] = 1
			x = iIndex % scan["w"]
			y = iIndex // scan["w"]
			placed.append((iFeature, x, y))
			_present = (x, y, iFeature)
			stats["reserves"] += 1
			if iImp >= 0:
				stats["worked"] += 1		# an improvement was removed (its plot may also have carried vegetation)
			elif iFeat >= 0:
				stats["wooded"] += 1		# vegetation replaced, no improvement
			else:
				stats["roads"] += 1			# a road-only plot: nothing removed, the road stays
			return True
	return False


SELF_CHECK_MAX = 50		# mismatches selfCheck() lists at most (it still counts them all)


def selfCheck():
	"""Read-only proof of the copy: for every plot WITHOUT feature and improvement (there the engine may be asked freely)
	and each of the 46 Horizons wonders (Earth and space), _modelFull against the engine's canHaveFeature.
	Returns (mismatches, nComparisons, nMismatches): mismatches = [(Type, x, y, copy says, engine says), ...], at most
	SELF_CHECK_MAX of them; ([], n, 0) means the copy is exact on this map. Changes nothing. Bench: run it on the Sol
	map, a Continents map and the player's save copy."""
	out = []
	nComparisons = 0
	nMismatches = 0
	try:
		platy, earth, space, other = _features()
		lFeatures = list(earth) + list(space)
		MAP = GC.getMap()
		iW = MAP.getGridWidth()
		plots = MAP.plots()
		ctx = {"plots": plots, "w": iW, "h": MAP.getGridHeight(), "wrapX": MAP.isWrapX(), "wrapY": MAP.isWrapY()}
		iIndex = 0
		for pPlot in plots:
			if pPlot.getFeatureType() < 0 and pPlot.getImprovementType() < 0:
				for iFeature in lFeatures:
					bModel = _modelFull(iFeature, pPlot, ctx, iIndex)
					bEngine = pPlot.canHaveFeature(iFeature)
					nComparisons += 1
					if bool(bModel) != bool(bEngine):
						nMismatches += 1
						if len(out) < SELF_CHECK_MAX:
							out.append((platy[iFeature], iIndex % iW, iIndex // iW, bool(bModel), bool(bEngine)))
			iIndex += 1
	except:
		_log("selfCheck")
		out.append(("selfCheck failed - see PythonErr.log", -1, -1, None, None))
		nMismatches += 1
	return out, nComparisons, nMismatches


def _placeMissing(placed, stats=None):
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
	reservable = {}
	if stats is not None:					# choice 3 only
		for iFeature in _reservable(scan):
			reservable[iFeature] = 1
	nEarth = 0
	while batch:
		batch.sort()
		for iFeature in batch:
			bPlaced = _placeOne(scan, iFeature, placed, GAME)
			if not bPlaced and iFeature in reservable:
				bPlaced = _placeReserve(scan, iFeature, placed, GAME, stats)
			if bPlaced and iFeature in isEarth:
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
	global _lastCount, _lastCount3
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
	key = (GC.getMap().numPlots(), GAME.getGameTurn())
	_lastCount = (key, n)
	if n > 0:
		return True						# the normal case: no second pass
	# no open land at all: the survey still comes if choice 3 could make room (choice 1 is then not possible)
	n3 = _countWithReserves(scan)
	_lastCount3 = (key, n3)
	return n3 > 0


def canDoSurvey(argsList):
	"""Trigger PythonCanDo of EVENTTRIGGER_HZ_GREAT_SURVEY, argsList = (EventTriggeredData,). True only for a human
	player, outside WorldBuilder, when no Horizons natural wonder is on the map and at least one can be placed."""
	try:
		return _canDoSurvey(argsList)
	except:
		_log("canDoSurvey")
		return False


def canCommission(argsList):
	"""Event PythonCanDo of EVENT_HZ_GREAT_SURVEY_1 and _3, argsList = (eEvent, EventTriggeredData).
	Choice 3: True (False only when a test forces choice 2). Choice 1: True if open land can take a wonder (False when
	only reserves could - the popup then shows it greyed), or when a test forces choice 2 or 3: False."""
	try:
		if TEST_FORCE_CHOICE == 2:
			return False
		if argsList[0] == _ids()[1]:
			return True
		if TEST_FORCE_CHOICE == 3:
			return False
		return _helpCount() > 0
	except:
		_log("canCommission")
		return True


# -------------------------------------------------------------------------------------------- 4. the choice
def _report(argsList, placed, stats=None):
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
	if placed and stats is not None:
		szText = TRNSLTR.getText("TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES",
			(len(placed), len(seen), stats["worked"], stats["wooded"]))
	elif placed:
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


lastStats = None	# the reserve counts of the last choice-3 survey in this session (for tests and the bench log)


def doSurvey(argsList):
	"""Event PythonCallback of EVENT_HZ_GREAT_SURVEY_1 and _3, argsList = (eEvent, EventTriggeredData): place the
	missing wonders (choice 3: an Earth wonder without an open plot may take a reserve) and tell the player. No gold."""
	global lastStats
	placed = []
	stats = None
	try:
		if argsList[0] == _ids()[1]:
			stats = {"reserves": 0, "worked": 0, "wooded": 0, "roads": 0, "personalised": _personalised()}
			lastStats = stats
	except:
		_log("doSurvey choice")
	try:
		_placeMissing(placed, stats)
	except:
		_log("doSurvey")
	if stats is not None:
		try:
			sys.stdout.write("HzAtlas: Great Survey, choice 3 (reserves): %d wonders placed, %d on reserves - worked %d, "
				"wooded %d, road only %d; personalised-map option %s\n" % (len(placed), stats["reserves"], stats["worked"],
				stats["wooded"], stats["roads"], stats["personalised"] and "ON (no vegetation plots used)" or "off"))
		except:
			pass
	try:
		_report(argsList, placed, stats)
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


def _helpCount3():
	global _lastCount3
	GAME = GC.getGame()
	key = (GC.getMap().numPlots(), GAME.getGameTurn())
	if _lastCount3 is not None and _lastCount3[0] == key:
		return _lastCount3[1]
	n = _countWithReserves(_scan(False))
	_lastCount3 = (key, n)
	return n


def getSurveyHelp(argsList):
	"""Event PythonHelp of EVENT_HZ_GREAT_SURVEY_1 and _3, argsList = (eEvent, EventTriggeredData): one line."""
	try:
		if argsList[0] == _ids()[1]:
			return CyTranslator().getText("TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP", (_helpCount3(),))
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
