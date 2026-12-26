## CityGovernor (v3, 2026-11-30) -- growth-first production ADVICE for human cities.
##
## v3 (MODE_AUTO = False, the default): the governor never touches a production queue. When a city finishes its last
## order the engine marks it idle and selects it, and the main interface opens the city management panel ("Previous
## output | Recommendations"). The governor adds its growth recommendation as the FIRST rows of that Recommendations
## list (CvMainInterface.updateCityAdmin calls drawAdminRows): one click queues the building, exactly like the unit
## rows below it. Up to MAX_ROWS rows: the governor's pick, then the best other first steps.
## EXIT_ON_CHOICE: the first order given to an idle city (any row, any tab) closes the panel and deselects the city,
## so the game moves on to the next idle city; holding Shift keeps the panel open to queue more.
## v2 behaviour (MODE_AUTO = True): idle cities are filled automatically at the end of the turn, with an on-screen
## message; see _governCity.
##
## What a building is worth (v3.1, 2026-11-30): what it adds in THIS city TODAY, from the engine's per-city figures
## (tech yield / commerce changes included, per-citizen parts, percent modifiers on the city's base), not the bare
## XML numbers. Hammers weigh more in a city that makes few (PROD_SMALL_CITY / PROD_MAX_BOOST).
## How a pick is made (both modes):
##   - every building with a positive value is a candidate TARGET; its PATH is the list of buildings to construct
##     first (missing in-city prerequisites = ALL, OR prerequisites = ONE, recursively) and then the target itself;
##     the path's score is (sum of the values of its buildings) * 10 / (sum of their build turns + 4).
##   - never advised (2026-12-04): the Palace (bCapital, moves the capital) and buildings that spawn barbarian
##     units (BARB_SPAWNERS, the crime buildings such as the Thieves Hideout).
##   - a target whose techs are not known (CyPlayer.canConstruct with bTestVisible: PrereqTech, the TechTypes list,
##     special-building tech, obsolete, national limits) is skipped, so nothing is built toward a far future target.
##   - only the FIRST building of a path can be queued: the engine drops queued orders that cannot be built yet
##     every turn (CvCity::doCheckProduction). The city remembers the plan (target + advised step, stored with
##     SdToolKit in the city, saved with the game) and the next recommendation continues it.
##   - v3: the plan is kept while the player follows it (the advised step is queued or built). Building something
##     else instead drops the plan (checked at the turn events), and the next recommendation starts fresh.
## Called from CvEventManager at onBeginPlayerTurn and onEndPlayerTurn (the engine runs city production between the
## two, so a city that just finished its queue is idle at the second one).
## Log: <mod>/Autolog/CityGovernor.log (errors with tracebacks too).

from CvPythonExtensions import *

GC = CyGlobalContext()

ENABLED = True
MODE_AUTO = False     # False: recommend in the city's build list, never queue. True: fill idle cities (v2).
MAX_ROWS = 3          # recommendation rows in the city management panel (the pick + alternatives)
EXIT_ON_CHOICE = True # the first order given to an idle city closes its build panel (hold Shift to keep it open)
EXIT_WAIT_FRAMES = 200  # frames to wait for the order to arrive before forgetting the click
ANNOUNCE = True       # MODE_AUTO only: on-screen message for every choice
MOD_ID = "CityGovernor"

# growth first: food is worth the most
W_FOOD = 4.0          # food per turn, per-citizen food included
W_FOODKEPT = 0.2      # food kept when the city grows
W_HAPPY = 1.0         # happiness points
W_HEALTH = 1.0        # health points
W_PRODUCTION = 1.0    # production per turn, per-citizen production included
PROD_SMALL_CITY = 20.0  # a city making fewer hammers than this values hammers more: x (this / its hammers) ...
PROD_MAX_BOOST = 3.0    # ... up to this factor (a city at 5 hammers counts each new hammer 3 times)
W_COMMERCE = 1.0      # every commerce except culture
W_CULTURE = 1.5       # culture per turn

CHAIN_DISCOUNT = 0.85 # a path of more than one building is worth this much (later payoff)
MAX_CHAIN_DEPTH = 5
TURN_OFFSET = 4.0     # score = value * 10 / (turns + TURN_OFFSET)
RECHECK_TURNS = 5     # MODE_AUTO only: automated cities are looked at every this many turns

_logPath = [None]
_rankCache = {}       # (owner, city id) -> (stamp, rows)


def resetCaches():
	_rankCache.clear()
	_neverCache.clear()


def _logFile():
	if _logPath[0] is None:
		p = ""
		try:
			import SystemPaths
			p = SystemPaths.modDir + "\\Autolog\\CityGovernor.log"
		except:
			try:
				import sys
				p = sys.executable.replace("/", "\\")
				p = p[:p.rfind("\\")] + "\\Mods\\Caveman2Cosmos\\Autolog\\CityGovernor.log"
			except:
				p = ""
		_logPath[0] = p
	return _logPath[0]


def _log(text):
	p = _logFile()
	if not p:
		return
	try:
		text = "[turn %d] %s\n" % (GC.getGame().getGameTurn(), text)
		try:
			if isinstance(text, unicode):
				text = text.encode("ascii", "replace")
		except:
			pass
		f = open(p, "a")
		f.write(text)
		f.close()
	except:
		pass


def _logError(where):
	try:
		import traceback
		_log("ERROR in %s:\n%s" % (where, traceback.format_exc()))
	except:
		pass


def _opt(fn, *args):
	"""Call a building-info getter; 0 when this build does not expose it to Python."""
	try:
		return fn(*args)
	except:
		return 0


def _name(iBuilding):
	try:
		return GC.getBuildingInfo(iBuilding).getDescription()
	except:
		return "building %d" % iBuilding


# ---------------------------------------------------------------- scoring

def _numbers(ctx, iB):
	"""What one copy of the building adds in THIS city for THIS player right now:
	(food, production, commerce, culture, food kept %, happiness, health).
	The yields come from the engine's own per-city figure (CvCity::getBaseYieldRateFromBuilding100: the XML yield,
	the per-citizen yield, the TECH yield changes the team has, city-specific changes), so a building that grows
	with techs counts for what it gives today - a Stone Tool Maker is +1 hammer in XML and +5 with four early techs.
	Percent modifiers are counted on what they multiply (plot + trade yield; the city's base commerce)."""
	city = ctx.city
	info = GC.getBuildingInfo(iB)
	y = []
	for iY in (YieldTypes.YIELD_FOOD, YieldTypes.YIELD_PRODUCTION, YieldTypes.YIELD_COMMERCE):
		v = city.getBaseYieldRateFromBuilding100(iY, iB) / 100.0
		m = info.getYieldModifier(iY)
		if m:
			v += m * ctx.baseYield(iY) / 100.0
		y.append(v)
	comm = y[2]
	cult = 0.0
	for iC in xrange(CommerceTypes.NUM_COMMERCE_TYPES):
		c = info.getCommerceChange(iC) + (info.getCommercePerPopChange(iC) * ctx.pop
			+ ctx.team.getBuildingCommerceTechChange(iC, iB)) / 100.0
		m = info.getCommerceModifier(iC)
		if m:
			c += m * ctx.baseCommerce(iC) / 100.0
		if iC == CommerceTypes.COMMERCE_CULTURE:
			cult += c
		else:
			comm += c
	return (y[0], y[1], comm, cult, _opt(info.getFoodKept), city.getBuildingHappiness(iB), city.getBuildingHealth(iB))


def _value(ctx, iB):
	"""Raw worth of one copy of a building per turn (before the time it takes to build)."""
	food, prod, comm, cult, kept, happy, health = ctx.numbers(iB)
	return W_FOOD * food + W_FOODKEPT * kept + W_HAPPY * happy + W_HEALTH * health \
		+ W_PRODUCTION * ctx.prodBoost * prod + W_COMMERCE * comm + W_CULTURE * cult


def _why(ctx, iB):
	"""Short text: what the building gives here (the largest three of the things the governor counts)."""
	food, prod, comm, cult, kept, happy, health = ctx.numbers(iB)
	parts = [
		(W_FOOD * food, "%+g food" % round(food, 1)),
		(W_FOODKEPT * kept, "%+d%% food kept" % kept),
		(W_PRODUCTION * ctx.prodBoost * prod, "%+g production" % round(prod, 1)),
		(W_HAPPY * happy, "%+d happiness" % happy),
		(W_HEALTH * health, "%+d health" % health),
		(W_CULTURE * cult, "%+g culture" % round(cult, 1)),
		(W_COMMERCE * comm, "%+g commerce" % round(comm, 1)),
	]
	lst = []
	for i in xrange(len(parts)):
		if parts[i][0] > 0:
			lst.append((-parts[i][0], i, parts[i][1]))
	lst.sort()
	return ", ".join([x[2] for x in lst[:3]])


_neverCache = {}

# Buildings that spawn BARBARIAN units: PropertySpawnUnit with a property whose iAIWeight is negative (all are
# PROPERTY_CRIME today) - the engine gives the spawned unit to the barbarian player (CvCity::doPropertyUnitSpawn).
# PropertySpawnUnit is not exposed to Python, so the list is generated from the XML: scan_barb_spawners.py prints it,
# and `scan_barb_spawners.py --check` says whether this copy still matches the XML.
BARB_SPAWNERS = (
	"BUILDING_ASSASSINS_DEN", "BUILDING_ASSASSINS_DEN_UNSANCTIONED",
	"BUILDING_BLACK_HAT_HIDEOUT", "BUILDING_BLACK_HAT_HIDEOUT_UNSANCTIONED",
	"BUILDING_BURGLARS_HIDEOUT_UNSANCTIONED",
	"BUILDING_CONSPIRATORS_HIDEOUT", "BUILDING_CONSPIRATORS_HIDEOUT_UNSANCTIONED",
	"BUILDING_CRIME_ASIMOV_TAMPERING", "BUILDING_CRIME_BANK_ROBBERY", "BUILDING_CRIME_GANGS",
	"BUILDING_CRIME_GANG_WARFARE", "BUILDING_CRIME_GUN_RAMPAGE", "BUILDING_CRIME_TIMELINE_TAMPERING",
	"BUILDING_EXILE_PRACTICES",
	"BUILDING_LOAN_SHARK", "BUILDING_LOAN_SHARK_UNSANCTIONED",
	"BUILDING_METH_LAB",
	"BUILDING_MOB_STOREFRONT", "BUILDING_MOB_STOREFRONT_UNSANCTIONED",
	"BUILDING_MOTORCYCLE_CLUB", "BUILDING_MOTORCYCLE_CLUB_UNSANCTIONED",
	"BUILDING_PAWN_SHOP",
	"BUILDING_ROGUES_HIDEOUT_UNSANCTIONED",
	"BUILDING_SALOON",
	"BUILDING_THIEVES_HIDEOUT", "BUILDING_THIEVES_HIDEOUT_UNSANCTIONED",
)
_barbSpawners = {}
for _t in BARB_SPAWNERS:
	_barbSpawners[_t] = 1


def _neverAdvise(iB):
	"""Buildings a per-city growth score must not advise; never a target nor a step on the way to one (user requests
	2026-12-04): the Palace (bCapital - building it MOVES the capital, empire-wide), and buildings that spawn
	barbarian units (BARB_SPAWNERS, e.g. the Thieves Hideout)."""
	v = _neverCache.get(iB)
	if v is None:
		try:
			info = GC.getBuildingInfo(iB)
			v = bool(info.isCapital()) or (info.getType() in _barbSpawners)
		except:
			v = False
		_neverCache[iB] = v
	return v


def _turns(city, iBuilding):
	try:
		t = city.getBuildingProductionTurnsLeft(iBuilding, 0)
	except:
		t = 1
	if t < 1:
		t = 1
	return t


# ---------------------------------------------------------------- planning

class _Ctx:
	def __init__(self, city):
		self.city = city
		self.player = GC.getPlayer(city.getOwner())
		self.team = GC.getTeam(self.player.getTeam())
		self.pop = city.getPopulation()
		self.allowed = {}   # building -> techs / limits allow it for this player
		self.vals = {}      # building -> _numbers
		self.bases = {}
		# hammers count for more in a city that makes few of them (they speed up everything it builds next)
		p = city.getYieldRate(YieldTypes.YIELD_PRODUCTION)
		if p < 1:
			p = 1
		self.prodBoost = min(PROD_MAX_BOOST, max(1.0, PROD_SMALL_CITY / float(p)))

	def numbers(self, iB):
		t = self.vals.get(iB)
		if t is None:
			t = _numbers(self, iB)
			self.vals[iB] = t
		return t

	def baseYield(self, iY):
		"""What the city's percent yield modifiers multiply (CvCity::getBaseYieldRate, without its small extras)."""
		k = ("y", iY)
		v = self.bases.get(k)
		if v is None:
			v = self.city.getPlotYield(iY) + self.city.getTradeYield(iY)
			self.bases[k] = v
		return v

	def baseCommerce(self, iC):
		k = ("c", iC)
		v = self.bases.get(k)
		if v is None:
			v = self.city.getBaseCommerceRate(iC)
			self.bases[k] = v
		return v

	def techOk(self, iB):
		"""May iB be advised at all: techs known, and not a building with empire-wide effects (see _neverAdvise)."""
		v = self.allowed.get(iB)
		if v is None:
			if _neverAdvise(iB):
				v = False
			else:
				try:
					v = self.player.canConstruct(iB, False, True, False)
				except:
					v = True
			self.allowed[iB] = v
		return v

	def satisfied(self, iB):
		"""A prerequisite counts as present when it is active here or obsolete (as in CvCity::canConstruct)."""
		if self.city.isActiveBuilding(iB):
			return True
		try:
			return self.team.isObsoleteBuilding(iB)
		except:
			return False


def _path(ctx, iB, iDepth, inPath):
	"""Ordered buildings to construct, ending with iB, or None if buildings alone cannot get there."""
	city = ctx.city
	if iDepth > MAX_CHAIN_DEPTH or iB in inPath:
		return None
	if city.hasBuilding(iB):
		return None
	if not ctx.techOk(iB):
		return None
	if city.canConstruct(iB, False, False, False):
		return [iB]
	info = GC.getBuildingInfo(iB)
	inPath = inPath + [iB]
	steps = []
	bMissing = False
	# in-city prerequisites: ALL must be present
	for i in xrange(info.getNumPrereqInCityBuildings()):
		iP = info.getPrereqInCityBuilding(i)
		if iP < 0 or ctx.satisfied(iP) or iP in steps:
			continue
		sub = _path(ctx, iP, iDepth + 1, inPath)
		if sub is None:
			return None
		bMissing = True
		for s in sub:
			if s not in steps:
				steps.append(s)
	# OR prerequisites: ONE must be present; take the shortest way to one of them
	nOr = info.getNumPrereqOrBuilding()
	if nOr > 0:
		bOk = False
		for i in xrange(nOr):
			iP = info.getPrereqOrBuilding(i)
			if ctx.satisfied(iP) or iP in steps:
				bOk = True
				break
		if not bOk:
			best = None
			for i in xrange(nOr):
				sub = _path(ctx, info.getPrereqOrBuilding(i), iDepth + 1, inPath)
				if sub is not None and (best is None or len(sub) < len(best)):
					best = sub
			if best is None:
				return None
			bMissing = True
			for s in best:
				if s not in steps:
					steps.append(s)
	if not bMissing:
		return None   # blocked by something buildings cannot fix (resource, power, population, already queued, ...)
	return steps + [iB]


def _scorePath(ctx, path):
	v = 0.0
	t = 0
	for iB in path:
		v += _value(ctx, iB)
		t += _turns(ctx.city, iB)
	score = v * 10.0 / (t + TURN_OFFSET)
	if len(path) > 1:
		score *= CHAIN_DISCOUNT
	return score


def _candidates(ctx):
	"""[(path, score)], best first, at most one path per first step (ties: the lower building number first)."""
	city = ctx.city
	byFirst = {}
	for iB in xrange(GC.getNumBuildingInfos()):
		if city.hasBuilding(iB):
			continue
		# the cheap test first: most of the list is future buildings whose techs are not known
		if not ctx.techOk(iB):
			continue
		if _value(ctx, iB) <= 0:
			continue
		path = _path(ctx, iB, 0, [])
		if path is None:
			continue
		score = _scorePath(ctx, path)
		if score <= 0:
			continue
		old = byFirst.get(path[0])
		if old is None or score > -old[0]:
			byFirst[path[0]] = (-score, iB, path)
	lst = list(byFirst.values())
	lst.sort()
	return [(x[2], -x[0]) for x in lst]


def pickForCity(city):
	"""MODE_AUTO. (path, score): path[0] is what to construct now, path[-1] the target."""
	ctx = _Ctx(city)
	# keep going toward a committed target
	iT, iS = _getRecord(city)
	if iT >= 0:
		path = _path(ctx, iT, 0, [])
		if path is not None:
			return path, _scorePath(ctx, path)
		_setRecord(city, -1, -1)
	lst = _candidates(ctx)
	if lst:
		return lst[0]
	return None, 0.0


def rankForCity(city, nMax):
	"""Recommend mode. [(path, score)]: the governor's pick first, then the best other first steps (nMax in all).
	Remembers the pick as the city's plan; a plan the player is following is continued."""
	ctx = _Ctx(city)
	iT, iS = _getRecord(city)
	main = None
	bStore = True
	if iT >= 0 and iS >= 0 and not city.hasBuilding(iS) and city.getFirstBuildingOrder(iS) >= 0:
		# the advised step is waiting in the queue: keep the plan, show other ideas
		bStore = False
	elif iT >= 0 or iS >= 0:
		path = None
		if iT >= 0 and iS >= 0:
			path = _path(ctx, iT, 0, [])
		if path is not None and (path[0] == iS or city.hasBuilding(iS)):
			main = (path, _scorePath(ctx, path))
		else:
			_setRecord(city, -1, -1)
			iT = iS = -1
	rows = []
	if main is not None:
		rows.append(main)
	for path, score in _candidates(ctx):
		if len(rows) >= nMax:
			break
		if main is not None and path[0] == main[0][0]:
			continue
		rows.append((path, score))
	if bStore and rows:
		path = rows[0][0]
		if path[-1] != iT or path[0] != iS:
			_setRecord(city, path[-1], path[0])
	return rows


def recommend(city):
	"""rankForCity with a cache, so redrawing the city panel does not walk every building again."""
	key = (city.getOwner(), city.getID())
	stamp = (GC.getGame().getGameTurn(), city.getOrderQueueLength(), city.getProductionBuilding(), city.getPopulation(),
		city.getNumBuildings())
	hit = _rankCache.get(key)
	if hit is not None and hit[0] == stamp:
		return hit[1]
	rows = rankForCity(city, MAX_ROWS)
	_rankCache[key] = (stamp, rows)
	if rows:
		lst = []
		for path, score in rows:
			if len(path) > 1:
				lst.append("%s [path %s] (score %.1f)" % (_name(path[0]), " -> ".join([_name(i) for i in path]), score))
			else:
				lst.append("%s (score %.1f)" % (_name(path[0]), score))
		_log("%s: recommends %s" % (city.getName(), "; or ".join(lst)))
	else:
		_log("%s: no growth building to recommend" % city.getName())
	return rows


# ---------------------------------------------------------------- per-city memory (SdToolKit, saved with the game)

def _getRecord(city):
	"""(target building, advised step) or (-1, -1). A v2 record has a target only."""
	try:
		import SdToolKit
		d = SdToolKit.sdObjectGetDict(MOD_ID, city)
		if not d:
			return -1, -1
		iT = -1
		iS = -1
		s = d.get("target")
		if s:
			iT = GC.getInfoTypeForString(s)
		s = d.get("step")
		if s:
			iS = GC.getInfoTypeForString(s)
		return iT, iS
	except:
		return -1, -1


def _setRecord(city, iT, iS):
	try:
		import SdToolKit
		if iT < 0:
			if SdToolKit.sdObjectExists(MOD_ID, city):
				SdToolKit.sdObjectWipe(MOD_ID, city)
			return
		d = {"target": GC.getBuildingInfo(iT).getType(), "step": ""}
		if iS >= 0:
			d["step"] = GC.getBuildingInfo(iS).getType()
		SdToolKit.sdObjectSetDict(MOD_ID, city, d)
	except:
		_logError("setRecord")


# ---------------------------------------------------------------- the city management panel (recommend mode)

def drawAdminRows(screen, city, sPanel, n, y, w, iSize, dy, sFont, sFontSmall):
	"""Called by CvMainInterface.updateCityAdmin before its own recommendation rows. Returns the new (n, y).
	Row widgets are named like the interface's own build buttons (WID|BUILDING|CityWork<type>|...), so its input
	handler queues the building on a click and shows the building help on hover."""
	if not ENABLED or MAX_ROWS < 1:
		return n, y
	game = GC.getGame()
	if game.isNetworkMultiPlayer() or city.getOwner() != game.getActivePlayer():
		return n, y
	if not GC.getPlayer(city.getOwner()).isHuman():
		return n, y
	rows = recommend(city)
	eWid = WidgetTypes.WIDGET_GENERAL
	eFont = FontTypes.GAME_FONT
	ctx = _Ctx(city)
	bFirst = True
	for path, score in rows:
		iB = path[0]
		if city.getFirstBuildingOrder(iB) >= 0:
			continue   # queued since the list was made
		info = GC.getBuildingInfo(iB)
		iTurns = _turns(city, iB)
		if bFirst:
			sHead = "<color=144,255,72>Governor:</color> "
		else:
			sHead = "<color=160,160,160>or:</color> "
		if iTurns == 1:
			sLine1 = "%s%s (1 turn)" % (sHead, info.getDescription())
		else:
			sLine1 = "%s%s (%d turns)" % (sHead, info.getDescription(), iTurns)
		if len(path) > 1:
			sLine2 = "step 1 of %d toward %s" % (len(path), _name(path[-1]))
		else:
			sLine2 = _why(ctx, iB)
			if bFirst and sLine2:
				sLine2 = "growth pick: " + sLine2
		sRow = "CT|GovRow%d" % iB
		PF = "WID|BUILDING|CityWork%d|" % iB
		szRow = str(n)
		screen.attachPanelAt(sPanel, sRow, "", "", True, False, PanelStyles.PANEL_STYLE_MAIN_BLACK25, -2, y - 4, w, iSize + 3, eWid, 1, 2)
		screen.addDDSGFCAt("", sRow, info.getButton(), -1, -1, iSize, iSize, eWid, 1, 2, False)
		screen.setImageButtonAt(PF + "img" + szRow, sRow, "", 0, 4, w, iSize + 3, eWid, 1, 2)
		if iSize >= 2 * dy - 4 and sLine2:
			screen.setTextAt(PF + szRow, sRow, sFont + sLine1, 1<<0, iSize + 4, iSize // 2 - dy - 1, 0, eFont, eWid, 1, 2)
			screen.setTextAt(PF + "b" + szRow, sRow, sFontSmall + "<color=200,200,200>" + sLine2, 1<<0, iSize + 4, iSize // 2 - 1, 0, eFont, eWid, 1, 2)
		else:
			if sLine2:
				sLine1 += " - " + sLine2
			screen.setTextAt(PF + szRow, sRow, sFont + sLine1, 1<<0, iSize + 4, iSize // 2 - dy // 2 - 2, 0, eFont, eWid, 1, 2)
		n += 1
		y += iSize + 4
		bFirst = False
	return n, y


def onBuildChoice(ui, city, bShiftKey):
	"""Called by CvMainInterface's input handler right before a build order from the city panel is sent.
	EXIT_ON_CHOICE: the first order given to an idle city closes the panel (Shift held = stay, to queue more).
	The order is a game message that the exe carries out a moment later, so the panel is only marked here and
	closed by checkPopupExit once the city really has production."""
	if not ENABLED or not EXIT_ON_CHOICE:
		return
	if bShiftKey or city.isProduction() or not ui.InCity:
		return
	ui.GovExitCity = ui.InCity.iCityID
	ui.GovExitWait = 0


def checkPopupExit(ui, screen):
	"""Called at the top of CvMainInterface.redraw (every frame) while a city is marked by onBuildChoice."""
	iCity = ui.GovExitCity
	InCity = ui.InCity
	if not InCity or InCity.iCityID != iCity:
		ui.GovExitCity = None   # the player moved on by himself
		return
	if not InCity.CyCity.isProduction():
		# the order has not arrived yet; give up if it never does (the engine refused it)
		ui.GovExitWait += 1
		if ui.GovExitWait > EXIT_WAIT_FRAMES:
			ui.GovExitCity = None
		return
	ui.GovExitCity = None
	ui.NewQueueRowTime = []   # the queue row this was meant for goes away with the panel
	if ui.bCityScreen and not ui.CityOpt.isFullCityScreenOnEmptyBuildQueue():
		# the player went into the city screen himself: close the build panel only
		if ui.iCityTab > -1:
			ui.exitCityTab(screen)
	else:
		# same as Esc: the city is deselected, the interface cleans the panel up, the game selects the next idle city
		CyInterface().clearSelectedCities()


def onAdminBuildingClicked(screen, iBuilding):
	"""Called by CvMainInterface's input handler after a building was queued from the city management panel:
	the row goes away (a second click would only confuse the interface's queue list)."""
	screen.deleteWidget("CT|GovRow%d" % iBuilding)


# ---------------------------------------------------------------- acting

def _announce(city, iPlayer, text):
	if not ANNOUNCE:
		return
	try:
		import CvUtil
		CvUtil.sendMessage(text, iPlayer, 16, None, -1, city.getX(), city.getY(), True, True)
	except:
		_logError("announce")


def _queueLength(city):
	return city.getOrderQueueLength()


def _trackCity(city):
	"""Recommend mode: never touch the queue. Only forget a plan the player turned down: the city is busy, and the
	advised step is neither built nor anywhere in its queue."""
	if city.isProductionAutomated():
		return
	iT, iS = _getRecord(city)
	if iT < 0 and iS < 0:
		return
	if iT >= 0 and city.hasBuilding(iT):
		_setRecord(city, -1, -1)   # the target stands: plan done
		return
	if not city.isProduction():
		return   # idle: the player has not answered yet
	if iS < 0 or (not city.hasBuilding(iS) and city.getFirstBuildingOrder(iS) < 0):
		_setRecord(city, -1, -1)


def _governCity(city, iPlayer):
	"""MODE_AUTO (v2): fill an idle city's queue."""
	bFront = False
	if city.isProduction():
		# An automated city never has an empty queue at these events (the engine refills it during the city's own
		# turn), so every RECHECK_TURNS turns look whether a building scores again: if so take the city back and
		# put the governor's building in FRONT of what the engine chose (that order stays queued behind it).
		if not city.isProductionAutomated() or GC.getGame().getGameTurn() % RECHECK_TURNS != 0:
			return
		path, score = pickForCity(city)
		if not path:
			return
		city.setProductionAutomated(False)
		bFront = True
	else:
		if city.isProductionAutomated():
			city.setProductionAutomated(False)
		path, score = pickForCity(city)
		if not path:
			city.setProductionAutomated(True)
			_log("%s: nothing scores, handed to the engine's automation (re-checked every %d turns)" % (city.getName(), RECHECK_TURNS))
			return
	iStep = path[0]
	nBefore = _queueLength(city)
	city.pushOrder(OrderTypes.ORDER_CONSTRUCT, iStep, -1, False, False, not bFront, False)
	if _queueLength(city) == nBefore:
		_log("%s: the engine refused %s" % (city.getName(), _name(iStep)))
		return
	if len(path) > 1:
		_setRecord(city, path[-1], iStep)
		route = " -> ".join([_name(i) for i in path])
		_log("%s: %s  [path %s] (score %.1f)" % (city.getName(), _name(iStep), route, score))
		_announce(city, iPlayer, "Governor: %s builds %s (path: %s)" % (city.getName(), _name(iStep), route))
	else:
		_setRecord(city, -1, -1)
		_log("%s: %s (score %.1f)" % (city.getName(), _name(iStep), score))
		_announce(city, iPlayer, "Governor: %s builds %s" % (city.getName(), _name(iStep)))


def runPlayerTurn(iPlayer):
	if not ENABLED:
		return
	pPlayer = GC.getPlayer(iPlayer)
	if not pPlayer.isHuman() or GC.getGame().isNetworkMultiPlayer():
		return
	for city in pPlayer.cities():
		try:
			if MODE_AUTO:
				_governCity(city, iPlayer)
			else:
				_trackCity(city)
		except:
			_logError("city %s" % city.getName())
