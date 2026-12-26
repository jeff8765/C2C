## HorizonsBench - test and benchmark hook of the Horizons pack.
##
## Completely inert in normal play: init() returns at once unless the file
##   <mod>\HorizonsDev\bench\control.txt
## exists when the game starts (HorizonsDev\bench\bench.py creates it for an unattended run and removes it afterwards).
## In a run it switches the mod's autosaves off, times every Python event handler and every game turn,
## and writes the results to the log file named in control.txt.
##
## Python 2.4 (the game's interpreter).
import os
import sys
import time

_on = False
_cfg = {}
_logPath = None
_tTurn = None
_tPlayer = None
_iStartTurn = None
_py = {}
_turns = []
_players = {}
_pyErrors = 0
_done = False
_qlTicks = -1
_qlTries = 0
_etTurn = -1
_etTicks = 0
_optAsked = [0]
_guLast = [None]
_autosetIds = {}
_ufpAt = [None]
_rosterAtLoad = {}
_posAtTurnStart = {}
_loaded = [False]
_scn = {}


def _controlPath():
	return os.path.dirname(sys.executable) + "\\Mods\\Caveman2Cosmos\\HorizonsDev\\bench\\control.txt"


def _w(s):
	if _logPath is None:
		return
	try:
		f = open(_logPath, "a")
		f.write(s + "\n")
		f.close()
	except:
		pass


def _fail(where):
	import traceback
	_w("HOOKERROR in %s\n%s" % (where, traceback.format_exc()))


def init():
	global _on, _logPath
	try:
		p = _controlPath()
		if not os.path.isfile(p):
			return
		for line in open(p).read().splitlines():
			if "=" in line:
				k, v = line.split("=", 1)
				_cfg[k.strip()] = v.strip()
		_logPath = _cfg.get("log")
		_w("INIT %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
		_install()
		_on = True
		_w("INSTALLED")
	except:
		_fail("init")


def _noop(*args, **kwargs):
	return None


def _noopMethod(self, *args, **kwargs):
	return None


def _install():
	import CvEventInterface
	em = CvEventInterface.getEventManager()
	em.addEventHandler("GameStart", onGameStart)
	em.addEventHandler("OnLoad", onLoad)
	em.addEventHandler("BeginGameTurn", onBeginGameTurn)
	em.addEventHandler("BeginPlayerTurn", onBeginPlayerTurn)
	em.addEventHandler("EndPlayerTurn", onEndPlayerTurn)
	em.addEventHandler("gameUpdate", onGameUpdate)
	if _cfg.get("endturn") == "1":
		_installEndTurn()
	# no saves into the player's folder during a run
	try:
		import AutoSave
		AutoSave.autoSave = _noop
		AutoSave.save = _noop
	except:
		_fail("AutoSave")
	# no "Dawn of Man" screen: nobody is there to close it, and while it is open the quick-load control is refused
	try:
		import CvEventManager
		CvEventManager.CvEventManager.doDawnOfMan = _noopMethod
	except:
		_fail("DawnOfMan")
	# time every Python event handler
	import BugEventManager
	BugEventManager.BugEventManager._handleDefaultEvent = _timedDefault


def _name(h):
	try:
		m = getattr(h, "__module__", None)
		if m is None and hasattr(h, "im_class"):
			m = h.im_class.__module__
		return "%s.%s" % (m, h.__name__)
	except:
		return repr(h)


def _timedDefault(self, eventType, argsList):
	global _pyErrors
	hmap = self.EventHandlerMap
	if hmap.has_key(eventType):
		clock = time.clock
		for eventHandler in hmap[eventType]:
			t = clock()
			try:
				eventHandler(argsList)
			except:
				_pyErrors += 1
				if _pyErrors <= 40:
					_fail("event %s handler %s" % (eventType, _name(eventHandler)))
			dt = clock() - t
			k = (eventType, _name(eventHandler))
			r = _py.get(k)
			if r is None:
				_py[k] = [1, dt, dt]
			else:
				r[0] += 1
				r[1] += dt
				if dt > r[2]:
					r[2] = dt


def _gameInfo():
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	GAME = GC.getGame()
	MAP = GC.getMap()
	nCities = 0
	nUnits = 0
	nAlive = 0
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive():
			nAlive += 1
			nCities += pl.getNumCities()
			nUnits += pl.getNumUnits()
	return GAME, MAP, nAlive, nCities, nUnits


def _start(kind):
	global _tTurn, _iStartTurn
	try:
		from CvPythonExtensions import CyGlobalContext
		GC = CyGlobalContext()
		GAME, MAP, nAlive, nCities, nUnits = _gameInfo()
		_iStartTurn = GAME.getGameTurn()
		_tTurn = None
		del _turns[:]
		_py.clear()
		_players.clear()
		_w("START %s turn=%d map=%s %dx%d plots=%d world=%s speed=%s era=%s players=%d cities=%d units=%d buildings=%d unitTypes=%d" % (
			kind, _iStartTurn, MAP.getMapScriptName(), MAP.getGridWidth(), MAP.getGridHeight(), MAP.numPlots(),
			GC.getWorldInfo(MAP.getWorldSize()).getType(), GC.getGameSpeedInfo(GAME.getGameSpeedType()).getType(),
			GC.getEraInfo(GAME.getCurrentEra()).getType(), nAlive, nCities, nUnits,
			GC.getNumBuildingInfos(), GC.getNumUnitInfos()))
		opts = []
		for i in xrange(GC.getNumGameOptionInfos()):
			if GAME.isOption(i):
				opts.append(GC.getGameOptionInfo(i).getType().replace("GAMEOPTION_", ""))
		_w("OPTIONS " + " ".join(opts))
		for i in xrange(GC.getMAX_PLAYERS()):
			pl = GC.getPlayer(i)
			if pl.isAlive() and (pl.getNumUnits() > 0 or pl.getNumCities() > 0):
				try:
					nm = pl.getName().encode("ascii", "replace")
				except:
					nm = "?"
				try:
					civ = GC.getCivilizationInfo(pl.getCivilizationType()).getType().replace("CIVILIZATION_", "")
					ldr = GC.getLeaderHeadInfo(pl.getLeaderType()).getType().replace("LEADER_", "")
				except:
					civ = ldr = "?"
				_w("  player %2d %-22s cities %3d units %4d  %s / %s%s" % (i, nm, pl.getNumCities(), pl.getNumUnits(), civ, ldr, ["", "  (human)"][pl.isHuman()]))
		if kind == "LOAD" and _cfg.get("fingerprint") == "2":
			for i in xrange(GC.getMAX_PC_PLAYERS()):
				if GC.getPlayer(i).isAlive():
					_fpReport(i, "load")
		if kind == "LOAD" and _cfg.get("savetest"):
			# how long does writing a save of this game take?  (twice: the second one has warm caches)
			if _cfg.get("savedelay"):
				_w("SAVEDELAY %s s" % _cfg["savedelay"])
				time.sleep(float(_cfg["savedelay"]))
			for k in xrange(1, int(_cfg.get("savecount", "2")) + 1):	# savecount=N: N saves in a row (profiling)
				sp = _cfg["savetest"]
				if k > 2:
					sp = sp + ".%d" % k
				if k == 2:
					sp = sp + ".2nd"
				t0 = time.clock()
				GAME.saveGame(sp)
				dt = time.clock() - t0
				try:
					sz = os.path.getsize(sp)
				except:
					sz = -1
				_w("SAVETEST %d: %.2f s, %d bytes" % (k, dt, sz))
		if kind == "LOAD" and _cfg.get("nosplash") == "1":
			# nosplash=1 (2026-11-19): the "technology discovered" splash screen waits for a click and stops a
			# turncomplete run (the Giant Sol save, turn 907) - show nothing instead, for this run only
			try:
				import CvScreensInterface
				def _noTechSplash(argsList):
					_w("NOSPLASH: technology %s discovered" % (argsList[0],))
				CvScreensInterface.showTechSplash = _noTechSplash
				_w("NOSPLASH: technology splash screens are off for this run")
			except:
				_fail("nosplash")
		if kind == "LOAD" and _cfg.get("autoproduction") == "1":
			# autoproduction=1 (2026-11-19): in C2C the End Turn control selects a city with an empty build queue
			# instead of ending the turn (CvGameInterface.cpp, CONTROL_ENDTURN / hasIdleCity) - let the city governor
			# choose for the human player's cities, in memory only
			try:
				nAutoCity = 0
				for city in GC.getPlayer(GAME.getActivePlayer()).cities():
					try:
						city.setProductionAutomated(True, False)
					except:
						city.setProductionAutomated(True)
					nAutoCity += 1
				_w("AUTOPRODUCTION: %d cities of the human player set to automated production" % nAutoCity)
			except:
				_fail("autoproduction")
		if kind == "LOAD" and _cfg.get("autoresearch") == "2":
			# autoresearch=2 (2026-11-19): a discovered technology puts something up that holds the human turn (the
			# Giant Sol save, turn 907, even with the splash screen replaced) - so research the most expensive
			# technology that can be started now: nothing is discovered during a run of a dozen turns
			try:
				from CvPythonExtensions import CyMessageControl
				plR = GC.getPlayer(GAME.getActivePlayer())
				tmR = GC.getTeam(plR.getTeam())
				iBestT = -1
				iBestLeft = -1
				for iT in xrange(GC.getNumTechInfos()):
					if plR.canResearch(iT, True, True):
						iLeft = tmR.getResearchCost(iT) - tmR.getResearchProgress(iT)
						if iLeft > iBestLeft:
							iBestLeft = iLeft
							iBestT = iT
				if iBestT != -1:
					CyMessageControl().sendResearch(iBestT, False)
				_w("AUTORESEARCH 2: research switched from %d to %d (%d beakers left)" % (plR.getCurrentResearch(), iBestT, iBestLeft))
			except:
				_fail("autoresearch 2")
		if kind == "LOAD" and _cfg.get("autoresearch") == "1":
			# autoresearch=1 (2026-11-19): queue technologies for the human player, cheapest column first, so that
			# no "choose a technology" popup stops a later turn of an endturn / turncomplete run
			try:
				from CvPythonExtensions import CyMessageControl
				plR = GC.getPlayer(GAME.getActivePlayer())
				lTech = []
				for iT in xrange(GC.getNumTechInfos()):
					if plR.canResearch(iT, False, True) and iT != plR.getCurrentResearch():
						lTech.append((GC.getTechInfo(iT).getGridX(), iT))
				lTech.sort()
				for iX, iT in lTech[:30]:
					CyMessageControl().sendResearch(iT, True)
				_w("AUTORESEARCH: %d technologies queued (current %d)" % (len(lTech[:30]), plR.getCurrentResearch()))
			except:
				_fail("autoresearch")
		if kind == "LOAD" and _cfg.get("autoset"):
			pl = GC.getPlayer(GAME.getActivePlayer())
			rules = []
			for part in _cfg["autoset"].split(","):
				if ":" in part:
					rules.append((part.split(":")[0].strip(), int(part.split(":")[1])))
			n = 0
			for unit in pl.units():
				sType = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
				for sPrefix, iAuto in rules:
					if sType.startswith(sPrefix):
						unit.getGroup().setAutomateType(iAuto)
						_autosetIds[unit.getID()] = 1
						n += 1
						break
			_w("AUTOSET %s: %d units switched to automation" % (_cfg["autoset"], n))
		if kind == "LOAD" and _cfg.get("census") == "1":
			pl = GC.getPlayer(GAME.getActivePlayer())
			byAuto = {}
			byType = {}
			for unit in pl.units():
				try:
					iAuto = unit.getGroup().getAutomateType()
				except:
					iAuto = -2
				sType = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
				try:
					sAI = GC.getUnitAIInfo(unit.getUnitAIType()).getType().replace("UNITAI_", "")
				except:
					sAI = str(unit.getUnitAIType())
				byAuto[iAuto] = byAuto.get(iAuto, 0) + 1
				k = (iAuto, sType, sAI)
				byType[k] = byType.get(k, 0) + 1
			_w("CENSUS player %d: %d units; by automation type (-1 = not automated): %s" % (GAME.getActivePlayer(), pl.getNumUnits(), sorted(byAuto.items())))
			rows = [(n, k) for k, n in byType.items()]
			rows.sort()
			rows.reverse()
			for n, k in rows[:60]:
				_w("CENSUS %4d  auto=%d  %s  (%s)" % (n, k[0], k[1], k[2]))
		if kind == "LOAD" and _cfg.get("killhuman") in ("1", "auto", "autoset"):
			# Benchmark only, in memory only: remove the human player's units so that the AI which takes over the
			# seat has no army of its own to move.  What is timed is then the rest of the world (and the cities).
			pl = GC.getPlayer(GAME.getActivePlayer())
			us = []
			for unit in pl.units():
				if _cfg.get("killhuman") == "auto" and unit.isAutomated():
					continue
				if _cfg.get("killhuman") == "autoset" and unit.getID() in _autosetIds:
					continue
				us.append(unit)
			for unit in us:
				unit.kill(False, -1)
			_w("KILLHUMAN removed %d units of player %d; left %d" % (len(us), GAME.getActivePlayer(), pl.getNumUnits()))
			if _cfg.get("unitfp"):
				try:
					_outsideStats("at load")
					_rosterAtLoad.clear()
					for unit in pl.units():
						_rosterAtLoad[unit.getID()] = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
				except:
					_fail("outside stats at load")
		if kind == "LOAD" and _cfg.get("autoplay", "1") == "1" and _cfg.get("endturn") != "1":
			GAME.setAIAutoPlay(GAME.getActivePlayer(), int(_cfg.get("turns", "20")) + 5)
			_w("AUTOPLAY set for player %d" % GAME.getActivePlayer())
	except:
		_fail("start")


def _dump():
	"""dump=<file>: ask the game for its own help text of every Horizons item (the text a player sees in the
	Civilopedia) and write it out, one item per line: kind, Type, name, text.  Doubles as a test: generating the
	help text exercises the DLL's parser for every tag the item uses."""
	path = _cfg.get("dump")
	if not path:
		return
	from CvPythonExtensions import CyGlobalContext, CyGameTextMgr
	GC = CyGlobalContext()
	TM = CyGameTextMgr()
	kinds = [
		("building", GC.getNumBuildingInfos, GC.getBuildingInfo, lambda i: TM.getBuildingHelp(i, False, None, True, False, False)),
		("unit", GC.getNumUnitInfos, GC.getUnitInfo, lambda i: TM.getUnitHelp(i, True, False, False, None)),
		("project", GC.getNumProjectInfos, GC.getProjectInfo, lambda i: TM.getProjectHelp(i, True, None)),
		("bonus", GC.getNumBonusInfos, GC.getBonusInfo, lambda i: TM.getBonusHelp(i, True)),
		("leader", GC.getNumLeaderHeadInfos, GC.getLeaderHeadInfo, lambda i: TM.parseLeaderTraits(i, False, True)),
		("civ", GC.getNumCivilizationInfos, GC.getCivilizationInfo, lambda i: TM.parseCivInfos(i, False)),
		# round 6 (2026-11-13): the natural wonders (FEATURE_PLATY_HZ_NW_*), CyGameTextMgr.getFeatureHelp
		("feature", GC.getNumFeatureInfos, GC.getFeatureInfo, lambda i: TM.getFeatureHelp(i, False)),
	]
	t0 = time.clock()
	nErr = [0]
	f = open(path, "w")
	for kind, num, get, helpFn in kinds:
		n = 0
		for i in xrange(num()):
			info = get(i)
			ty = info.getType()
			if ty.find("_HZ_") < 0:
				continue
			try:
				txt = helpFn(i)
				line = u"%s\t%s\t%s\t%s" % (kind, ty, info.getDescription(), txt.replace(u"\r", u"").replace(u"\n", u"\\n"))
				f.write(line.encode("utf-8") + "\n")
				n += 1
			except:
				nErr[0] += 1
				if nErr[0] <= 10:
					_fail("dump %s %s" % (kind, ty))
		_w("DUMP %s: %d items" % (kind, n))
	# legend: which character the game font uses for each icon
	nSym = 0
	try:
		import CvPythonExtensions as CPE
		GAME = GC.getGame()
		for nm in dir(CPE.FontSymbols):
			if nm.endswith("_CHAR"):
				try:
					f.write("symbol\t%d\t%s\n" % (GAME.getSymbolID(getattr(CPE.FontSymbols, nm)), nm))
					nSym += 1
				except:
					pass
		for i in xrange(CPE.YieldTypes.NUM_YIELD_TYPES):
			f.write("symbol\t%d\t%s\n" % (GC.getYieldInfo(i).getChar(), GC.getYieldInfo(i).getType()))
			nSym += 1
		for i in xrange(CPE.CommerceTypes.NUM_COMMERCE_TYPES):
			f.write("symbol\t%d\t%s\n" % (GC.getCommerceInfo(i).getChar(), GC.getCommerceInfo(i).getType()))
			nSym += 1
		for i in xrange(GC.getNumBonusInfos()):
			c = GC.getBonusInfo(i).getChar()
			if c > 0:
				f.write("symbol\t%d\t%s\n" % (c, GC.getBonusInfo(i).getType()))
				nSym += 1
		for i in xrange(GC.getNumReligionInfos()):
			f.write("symbol\t%d\t%s\n" % (GC.getReligionInfo(i).getChar(), GC.getReligionInfo(i).getType()))
			nSym += 1
	except:
		_fail("dump symbols")
	try:
		for i in xrange(GC.getNumPropertyInfos()):
			f.write("symbol\t%d\t%s\n" % (GC.getPropertyInfo(i).getChar(), GC.getPropertyInfo(i).getType()))
			nSym += 1
	except:
		_fail("dump property symbols")
	_w("DUMP symbols: %d" % nSym)
	f.close()
	_w("DUMP done in %.1f s, %d errors" % (time.clock() - t0, nErr[0]))


def _scnFinish(reason):
	# scenarios may end the run themselves (e.g. a picture run once its last picture is taken)
	if not _done:
		_finish(reason)


def _scenarioLoad():
	p = _cfg.get("scenario")
	if not p:
		return
	try:
		ns = {"log": _w, "cfg": _cfg, "fail": _fail, "finish": _scnFinish,
			"outdir": os.path.dirname(_logPath or p)}
		# pictures (2026-11-13): HorizonsDev\bench\shotlib.py gives scenarios shot(), look(), pedia() ... (see
		# bench\SHOTS.md); it lives outside Assets\Python so that it can be changed without a game reload
		lib = os.path.join(os.path.dirname(_controlPath()), "shotlib.py")
		if os.path.isfile(lib):
			execfile(lib, ns)
		execfile(p, ns)
		_scn.clear()
		_scn.update(ns)
		_w("SCENARIO loaded %s" % p)
		fn = ns.get("onStart")
		if fn is not None:
			t0 = time.clock()
			fn()
			_w("SCENARIO onStart done in %.2f s" % (time.clock() - t0))
	except:
		_fail("scenario")


def _scenarioTurn(iTurn):
	fn = _scn.get("onTurn")
	if fn is None:
		return
	try:
		fn(iTurn)
	except:
		_fail("scenario onTurn %d" % iTurn)


def onGameStart(argsList):
	global _qlTicks
	_start("NEW")
	try:
		_dump()
	except:
		_fail("dump")
	if not _cfg.get("loadfile"):
		_scenarioLoad()
	if _cfg.get("loadfile"):
		# the run wants a saved game: this throw-away game only exists to get past the main menu
		_qlTicks = 30


def _passOption(argsList):
	# the engine asks Python for BUG options; in "endturn" runs it is told to end turns that need no decision
	if argsList[0] == "MainInterface__AutoEndDecisionlessTurns":
		_optAsked[0] += 1
		return True
	return _origGetOptionBOOL(argsList)


def _installEndTurn():
	global _origGetOptionBOOL
	import CvAppInterface
	_origGetOptionBOOL = CvAppInterface.getOptionBOOL
	CvAppInterface.getOptionBOOL = _passOption


_etSent = [None]
_spun = [False]
_etPass = [0]
_beat = [None]
_etTries = [0]
_tHuman = [None]	# when the active player's turn processing last began (turndelay)


def _endHumanTurn():
	"""endturn=1: the human player stays human and all of his units are put to sleep (in memory only), so the
	engine ends each of his turns by itself.  A turn then lasts exactly as long as a player waits after pressing
	End Turn: every AI player and the wild animals, but not an AI playing the human's own units."""
	global _etTicks
	_etTicks += 1
	if _etTicks % 40 != 1:
		return
	from CvPythonExtensions import CyGlobalContext, ActivityTypes
	GC = CyGlobalContext()
	GAME = GC.getGame()
	pl = GC.getPlayer(GAME.getActivePlayer())
	if not pl.isAlive() or not pl.isTurnActive():
		return
	import CvAppInterface
	if CvAppInterface.getOptionBOOL is not _passOption:
		_w("ENDTURN option hook was lost - installing it again")
		_installEndTurn()
	global _etTurn
	from CvPythonExtensions import CyInterface, EndTurnButtonStates, PlayerOptionTypes, CyMessageControl
	n = 0
	nAuto = 0
	asleep = None
	for unit in pl.units():
		g = unit.getGroup()
		if g.isAutomated():
			nAuto += 1
		elif g.readyToMove(True):
			g.setActivityType(ActivityTypes.ACTIVITY_SLEEP)
			n += 1
		elif asleep is None and g.getActivityType() == ActivityTypes.ACTIVITY_SLEEP and unit.canMove():
			asleep = g
	if n == 0 and _cfg.get("turncomplete") == "1" and (_loaded[0] or not _cfg.get("loadfile")) and (
			_tHuman[0] is None or time.clock() - _tHuman[0] >= float(_cfg.get("turndelay", "0"))):
		# turndelay=SECONDS: wait that long after the start of the human turn before pressing (lets the stalls after
		# the new turn pass, as a player would, and gives a profiler a known moment)
		# turncomplete=1 (2026-11-19): no unit waits for orders - press End Turn directly, once per turn, whatever
		# the end-turn button shows (END_TURN_GO or END_TURN_OVER_HIGHLIGHT); the wake / sleep nudge below can loop
		# an empty build queue stops End Turn in C2C (hasIdleCity): give such a city the first building it can make
		try:
			if pl.hasIdleCity():
				from CvPythonExtensions import OrderTypes
				for city in pl.cities():
					if not city.isProduction():
						for iB in xrange(GC.getNumBuildingInfos()):
							if city.canConstruct(iB, False, False, False):
								city.pushOrder(OrderTypes.ORDER_CONSTRUCT, iB, -1, False, False, True, False)
								_w("ENDTURN: idle city %s gets building %d (turn %d)" % (city.getName(), iB, GAME.getGameTurn()))
								break
		except:
			_fail("idle city")
		_etPass[0] += 1
		if _etSent[0] == GAME.getGameTurn():
			_etTries[0] += 1
			if _etTries[0] == 4:
				# End Turn was pressed several passes ago and the turn is still ours (a screen holds the focus):
				# use the engine's force-end-turn control
				from CvPythonExtensions import ControlTypes
				_w("ENDTURN: forcing the end of turn %d @%.2f (state %s, focused %s)" % (
					GAME.getGameTurn(), time.clock(), CyInterface().getEndTurnState(), CyInterface().isFocused()))
				GAME.doControl(ControlTypes.CONTROL_FORCEENDTURN)
				return
		else:
			_etTries[0] = 0
		if _etPass[0] % 25 == 0:
			_w("ENDTURN: still waiting in turn %d: state %s, idle city %s, research %d, focused %s" % (
				GAME.getGameTurn(), CyInterface().getEndTurnState(), pl.hasIdleCity(), pl.getCurrentResearch(), CyInterface().isFocused()))
		from CvPythonExtensions import ControlTypes
		GAME.doControl(ControlTypes.CONTROL_ENDTURN)	# what the End Turn button does (acts only when the engine shows "end turn")
		if _etSent[0] != GAME.getGameTurn():
			_etSent[0] = GAME.getGameTurn()
			_w("ENDTURN: End Turn pressed in turn %d @%.2f (state %s)" % (GAME.getGameTurn(), time.clock(), CyInterface().getEndTurnState()))
		return
	if n:
		_w("SLEEP %d groups of the human player (turn %d)" % (n, GAME.getGameTurn()))
	elif CyInterface().getEndTurnState() == EndTurnButtonStates.END_TURN_GO:
		# The engine is waiting for the End Turn button.  Switch "wait at end of turn" off for this run and wake one
		# unit for a moment: that clears the waiting state, the unit is put back to sleep on the next pass, and the
		# engine then ends the turn by itself.
		if pl.isOption(PlayerOptionTypes.PLAYEROPTION_WAIT_END_TURN):
			CyMessageControl().sendPlayerOption(PlayerOptionTypes.PLAYEROPTION_WAIT_END_TURN, False)
			_w("ENDTURN: 'wait at end of turn' switched off for this run")
		if asleep is not None:
			asleep.setActivityType(ActivityTypes.ACTIVITY_AWAKE)
			if _etTurn != GAME.getGameTurn():
				_etTurn = GAME.getGameTurn()
				_w("ENDTURN: nudging turn %d" % _etTurn)
	if _etTicks % 400 == 1:
		from CvPythonExtensions import CyInterface
		_w("WAIT turn %d: end-turn state %s, focused %s, automated units %d, option asked %d times" % (
			GAME.getGameTurn(), CyInterface().getEndTurnState(), CyInterface().isFocused(), nAuto, _optAsked[0]))


def _outsideStats(tag):
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	MAP = GC.getMap()
	iPlayer = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	iW = MAP.getGridWidth()
	iH = MAP.getGridHeight()
	nOut = nFar = iSum = 0
	for unit in pl.units():
		if unit.plot().getOwner() == iPlayer:
			continue
		nOut += 1
		x0 = unit.getX()
		y0 = unit.getY()
		best = 13
		for d in xrange(1, 13):
			found = False
			for dx in xrange(-d, d + 1):
				for dy in xrange(-d, d + 1):
					if max(abs(dx), abs(dy)) != d:
						continue
					x = x0 + dx
					y = y0 + dy
					if x < 0 or y < 0 or x >= iW or y >= iH:
						continue
					if MAP.plot(x, y).getOwner() == iPlayer:
						found = True
						break
				if found:
					break
			if found:
				best = d
				break
		if best > 2:
			nFar += 1
		iSum += best
	_w("OUTSIDE %s: units_outside=%d more_than_2_out=%d sum_of_distances=%d" % (tag, nOut, nFar, iSum))


def _unitFingerprint():
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	GAME = GC.getGame()
	MAP = GC.getMap()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	h = 17
	n = 0
	for unit in pl.units():
		for x in (unit.getID(), unit.getX(), unit.getY(), unit.getUnitType()):
			h = (h * 1000003 + x) & 0x3FFFFFFF
		n += 1
	hp = 17
	nRoute = nImp = nOwn = 0
	for i in xrange(MAP.numPlots()):
		plot = MAP.plotByIndex(i)
		if plot.getOwner() == iPlayer:
			nOwn += 1
			r = plot.getRouteType()
			m = plot.getImprovementType()
			if r >= 0:
				nRoute += 1
			if m >= 0:
				nImp += 1
			hp = (hp * 1000003 + (i * 7 + r) * 1009 + m) & 0x3FFFFFFF
	_w("UNITFP units=%d unithash=%08x plots=%d routes=%d improvements=%d plothash=%08x" % (n, h, nOwn, nRoute, nImp, hp))
	nMoved = nNoMoves = nQueued = nOutside = 0
	for unit in pl.units():
		p0 = _posAtTurnStart.get(unit.getID())
		if p0 is not None and p0 != (unit.getX(), unit.getY()):
			nMoved += 1
		if unit.movesLeft() <= 0:
			nNoMoves += 1
		if unit.getGroup().getLengthMissionQueue() > 0:
			nQueued += 1
		if unit.plot().getOwner() != iPlayer:
			nOutside += 1
	_w("UNITSTATE units=%d moved_since_turn_start=%d no_moves_left=%d with_mission_queued=%d outside_borders=%d" % (n, nMoved, nNoMoves, nQueued, nOutside))
	try:
		_outsideStats("one turn later")
		now = {}
		for unit in pl.units():
			now[unit.getID()] = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
		lost = {}
		gained = {}
		nKept = 0
		for k, v in _rosterAtLoad.items():
			if k in now:
				nKept += 1
			else:
				lost[v] = lost.get(v, 0) + 1
		for k, v in now.items():
			if k not in _rosterAtLoad:
				gained[v] = gained.get(v, 0) + 1
		_w("ROSTER at_load=%d still_there=%d lost=%s gained=%s" % (len(_rosterAtLoad), nKept, sorted(lost.items()), sorted(gained.items())))
	except:
		_fail("outside stats")


_upErr = [0]
_pendingFinish = [None]


def _scenarioUpdate():
	# called on every gameUpdate: the picture queue of shotlib.py (_shotsUpdate) and a scenario's own onUpdate()
	for nm in ("_shotsUpdate", "onUpdate"):
		fn = _scn.get(nm)
		if fn is not None:
			try:
				fn()
			except:
				_upErr[0] += 1
				if _upErr[0] <= 20:
					_fail("scenario %s" % nm)
	if _pendingFinish[0] is not None and not _done:
		reason, tLimit = _pendingFinish[0]
		if not _scenarioBusy() or time.time() > tLimit:
			_pendingFinish[0] = None
			_finish(reason)


def _scenarioBusy():
	fn = _scn.get("_shotsBusy")
	if fn is None:
		return False
	try:
		return fn()
	except:
		_fail("scenario busy")
		return False


def onGameUpdate(argsList):
	global _qlTicks, _qlTries
	if _scn:
		_scenarioUpdate()
	if _ufpAt[0] is not None and time.clock() >= _ufpAt[0]:
		_ufpAt[0] = None
		try:
			_unitFingerprint()
		except:
			_fail("unit fingerprint")
	if _loaded[0] and _cfg.get("beat"):
		# beat=SECONDS (2026-11-19): a line now and then that says whose turn it is - tells a stuck turn from a modal screen
		try:
			fNow = time.clock()
			if _beat[0] is None or fNow - _beat[0] >= float(_cfg["beat"]):
				_beat[0] = fNow
				from CvPythonExtensions import CyGlobalContext, CyInterface
				GCb = CyGlobalContext()
				Gb = GCb.getGame()
				lActive = [i for i in xrange(GCb.getMAX_PLAYERS()) if GCb.getPlayer(i).isAlive() and GCb.getPlayer(i).isTurnActive()]
				_w("BEAT @%.1f turn %d active players %s paused %s end-turn state %s focused %s" % (
					fNow, Gb.getGameTurn(), lActive, Gb.isPaused(), CyInterface().getEndTurnState(), CyInterface().isFocused()))
		except:
			_fail("beat")
	if _loaded[0] and _cfg.get("gaps") == "1":
		now = time.clock()
		if _guLast[0] is not None and now - _guLast[0] > 0.3:
			_w("GAP %.2f @%.2f" % (now - _guLast[0], now))
		_guLast[0] = now
	if _qlTicks < 0:
		if _cfg.get("endturn") == "1" and not _done and _iStartTurn is not None:
			try:
				_endHumanTurn()
			except:
				_fail("endturn")
		return
	_qlTicks -= 1
	if _qlTicks == 0:
		_qlTries += 1
		if _qlTries > 3:
			_qlTicks = -1
			_w("FATAL the saved game did not load")
			return
		_qlTicks = 600		# try again later, until the OnLoad event arrives
		try:
			from CvPythonExtensions import CyInterface
			_w("LOADFILE request %d (interface focused: %s): %s" % (_qlTries, CyInterface().isFocused(), _cfg["loadfile"]))
			# second argument: first try False, then True
			CyInterface().exitingToMainMenu(_cfg["loadfile"], _qlTries % 2 == 0)
		except:
			_fail("loadfile")


def onLoad(argsList):
	global _qlTicks
	_qlTicks = -1
	_start("LOAD")
	_guLast[0] = None
	_loaded[0] = True
	_w("LOADED @%.2f" % time.clock())
	_scenarioLoad()


def _fpCity(GC, city, iPlayer, level):
	v = [city.getID(), city.getX(), city.getY(), city.getPopulation(), city.getFood(), city.getProductionProgress(),
		city.getCulture(iPlayer), city.getYieldRate(0), city.getYieldRate(1), city.getYieldRate(2),
		city.getCommerceRate(0), city.getCommerceRate(1), city.getCommerceRate(2), city.getCommerceRate(3),
		city.happyLevel(), city.unhappyLevel(0), city.goodHealth(), city.badHealth(False),
		city.getNumBuildings(), city.getMaintenance(), city.getGreatPeopleProgress()]
	try:
		nm = city.getProductionName().encode("ascii", "replace")
	except:
		nm = "?"
	s = 0
	for ch in nm:
		s = (s * 31 + ord(ch)) & 0x3FFFFFFF
	v.append(s)
	n = 0
	hb = 7
	for b in xrange(GC.getNumBonusInfos()):
		if city.hasBonus(b):
			n += 1
			hb = (hb * 31 + b) & 0x3FFFFFFF
	v.append(n)
	v.append(hb)
	if level == "2":
		nHas = nActive = nCan = 0
		h1 = h2 = 7
		for b in xrange(GC.getNumBuildingInfos()):
			if city.hasBuilding(b):
				nHas += 1
				if city.isActiveBuilding(b):
					nActive += 1
					h1 = (h1 * 31 + b) & 0x3FFFFFFF
			elif city.canConstruct(b, False, False, False):
				nCan += 1
				h2 = (h2 * 31 + b) & 0x3FFFFFFF
		v += [nHas, nActive, h1, nCan, h2]
	return v


def _fpPlayer(GC, iPlayer, level, rows):
	pl = GC.getPlayer(iPlayer)
	h = 17
	n = 0
	for city in pl.cities():
		v = _fpCity(GC, city, iPlayer, level)
		for x in v:
			h = (h * 1000003 + int(x)) & 0x3FFFFFFF
		n += 1
		if rows is not None:
			rows.append((iPlayer, v))
	x = [n, pl.getNumUnits(), pl.getGold(), pl.getTotalPopulation(), pl.getCurrentResearch()]
	try:
		x.append(pl.calculateGoldRate())
		x.append(pl.calculateBaseNetResearch())
		x.append(pl.getTotalMaintenance())
		x.append(pl.getCulture())
	except:
		x.append(-999)
	for y in x:
		h = (h * 1000003 + int(y)) & 0x3FFFFFFF
	return h, x


def _fpTurn():
	if _cfg.get("fingerprint") not in ("1", "2"):
		return ""
	try:
		from CvPythonExtensions import CyGlobalContext
		GC = CyGlobalContext()
		hAll = 17
		for i in xrange(GC.getMAX_PC_PLAYERS()):
			if GC.getPlayer(i).isAlive():
				h, x = _fpPlayer(GC, i, "1", None)
				hAll = (hAll * 1000003 + h) & 0x3FFFFFFF
		return " fp=%08x" % hAll
	except:
		_fail("fingerprint turn")
		return " fp=error"


def _fpReport(iPlayer, tag):
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	t0 = time.clock()
	rows = []
	h, x = _fpPlayer(GC, iPlayer, "2", rows)
	_w("FP %s player=%d hash=%08x cities=%d units=%d gold=%d pop=%d research=%d rates=%s (%.1f s)" % (
		tag, iPlayer, h, x[0], x[1], x[2], x[3], x[4], "/".join([str(y) for y in x[5:]]), time.clock() - t0))
	try:
		f = open(_logPath + ".cities.tsv", "a")
		for iP, v in rows:
			f.write("%s\t%d\t%s\n" % (tag, iP, "\t".join([str(y) for y in v])))
		f.close()
	except:
		_fail("fingerprint file")


def onBeginGameTurn(argsList):
	global _tTurn, _done
	if _done or _qlTicks >= 0:
		return		# finished, or still waiting for the saved game to load
	try:
		now = time.clock()
		iTurn = argsList[0]
		if _tTurn is not None:
			dt = now - _tTurn
			GAME, MAP, nAlive, nCities, nUnits = _gameInfo()
			_turns.append((iTurn - 1, dt))
			nPop = nGold = nScore = 0
			try:
				from CvPythonExtensions import CyGlobalContext
				GC2 = CyGlobalContext()
				for i in xrange(GC2.getMAX_PC_PLAYERS()):
					pl = GC2.getPlayer(i)
					if pl.isAlive():
						nPop += pl.getTotalPopulation()
						nGold += pl.getGold()
						nScore += GAME.getPlayerScore(i)
			except:
				pass
			_w("T %d %.3f players=%d cities=%d units=%d pop=%d gold=%d score=%d%s" % (iTurn - 1, dt, nAlive, nCities, nUnits, nPop, nGold, nScore, _fpTurn()))
		_scenarioTurn(iTurn)
		_tTurn = time.clock()
		if _iStartTurn is not None and iTurn - _iStartTurn >= int(_cfg.get("turns", "20")) and _pendingFinish[0] is None:
			if _scenarioBusy():
				# pictures still queued: end the run once they are taken (at most 10 minutes later)
				_pendingFinish[0] = ("turn limit", time.time() + 600)
				_w("TURN LIMIT reached with pictures still queued - waiting for them")
			else:
				_finish("turn limit")
	except:
		_fail("onBeginGameTurn")


def onBeginPlayerTurn(argsList):
	global _tPlayer
	if _loaded[0] and _cfg.get("unitfp") and argsList[1] == 0:
		try:
			from CvPythonExtensions import CyGlobalContext
			_posAtTurnStart.clear()
			nOut = 0
			for unit in CyGlobalContext().getPlayer(0).units():
				_posAtTurnStart[unit.getID()] = (unit.getX(), unit.getY())
				if unit.plot().getOwner() != 0:
					nOut += 1
			_w("TURNSTART units=%d outside_borders=%d" % (len(_posAtTurnStart), nOut))
		except:
			_fail("turn start snapshot")
	# scenarios may define onPlayerBegin(iPlayer, iTurn): called at the start of a player's turn processing
	# (CvPlayer::doTurn, before its events) - 2026-11-13, so that a save probe can keep player 0 on AI autoplay
	fnBegin = _scn.get("onPlayerBegin")
	if fnBegin is not None and _loaded[0]:
		try:
			fnBegin(argsList[1], argsList[0])
		except:
			_fail("scenario onPlayerBegin")
	_tPlayer = (argsList[1], time.clock())
	try:
		from CvPythonExtensions import CyGlobalContext
		if argsList[1] == CyGlobalContext().getGame().getActivePlayer():
			_tHuman[0] = time.clock()
	except:
		pass
	if _cfg.get("livelog") == "1":
		_w("P %d begin (turn %d) @%.2f" % (argsList[1], argsList[0], time.clock()))
	# spinat=<player> spinturn=<game turn> spinsec=<seconds> (2026-11-19): keep the main thread busy for that long at the
	# start of that player's turn, once - a profiler started on the "SPIN" line then samples exactly what follows
	if _loaded[0] and _cfg.get("spinat") and not _spun[0]:
		try:
			if argsList[1] == int(_cfg["spinat"]) and argsList[0] >= int(_cfg.get("spinturn", "0")):
				_spun[0] = True
				fEnd = time.clock() + float(_cfg.get("spinsec", "8"))
				_w("SPIN %s s before player %d moves (turn %d) @%.2f" % (_cfg.get("spinsec", "8"), argsList[1], argsList[0], time.clock()))
				while time.clock() < fEnd:
					pass
				_w("SPIN over @%.2f" % time.clock())
		except:
			_fail("spin")


def onEndPlayerTurn(argsList):
	global _tPlayer
	if _tPlayer is not None and _tPlayer[0] == argsList[1]:
		dt = time.clock() - _tPlayer[1]
		if _cfg.get("livelog") == "1":
			_w("P %d end %.2f @%.2f" % (argsList[1], dt, time.clock()))
		if _loaded[0] and _cfg.get("unitfp") and argsList[1] == 0 and _ufpAt[0] is None:
			_ufpAt[0] = time.clock() + float(_cfg["unitfp"])
		r = _players.get(argsList[1])
		if r is None:
			_players[argsList[1]] = [1, dt, dt]
		else:
			r[0] += 1
			r[1] += dt
			if dt > r[2]:
				r[2] = dt
	_tPlayer = None
	# scenarios may define onPlayerEnd(iPlayer, iTurn): called after a player's turn processing (round 5: what a
	# loaded save's own player gets in its first turn, before anything can wait for input)
	fnEnd = _scn.get("onPlayerEnd")
	if fnEnd is not None and _loaded[0]:
		try:
			fnEnd(argsList[1], argsList[0])
		except:
			_fail("scenario onPlayerEnd")
	if _cfg.get("fingerprint") == "2" and not _done and _qlTicks < 0:
		try:
			_fpReport(argsList[1], "t%d" % argsList[0])
		except:
			_fail("fingerprint player")


def _finish(reason):
	global _done
	_done = True
	try:
		from CvPythonExtensions import CyGlobalContext
		GC = CyGlobalContext()
		tot = 0.0
		for t, dt in _turns:
			tot += dt
		n = len(_turns)
		if n:
			srt = [dt for t, dt in _turns]
			srt.sort()
			_w("SUMMARY turns=%d total=%.2f mean=%.3f median=%.3f max=%.3f" % (n, tot, tot / n, srt[n // 2], srt[-1]))
		_w("PYTHON handler table (event, handler, calls, total s, max s)")
		rows = [(v[1], k, v) for k, v in _py.items()]
		rows.sort()
		rows.reverse()
		pyTot = 0.0
		for sec, k, v in rows:
			pyTot += sec
		_w("PYTOTAL %.2f s of %.2f s (%d handler errors)" % (pyTot, tot, _pyErrors))
		for sec, k, v in rows[:45]:
			_w("PY %-22s %-60s %8d %9.3f %8.4f" % (k[0], k[1], v[0], v[1], v[2]))
		_w("PLAYERS (id, name, turns, total s, max s, cities, units)")
		rows = [(v[1], k, v) for k, v in _players.items()]
		rows.sort()
		rows.reverse()
		for sec, k, v in rows[:25]:
			pl = GC.getPlayer(k)
			try:
				nm = pl.getName().encode("ascii", "replace")
			except:
				nm = "?"
			_w("PL %3d %-24s %5d %9.3f %8.3f %4d %5d" % (k, nm, v[0], v[1], v[2], pl.getNumCities(), pl.getNumUnits()))
		sp = _cfg.get("save")
		if sp:
			try:
				GC.getGame().saveGame(sp)
				_w("SAVED %s" % sp)
			except:
				_fail("save")
	except:
		_fail("finish")
	_w("DONE %s" % reason)
