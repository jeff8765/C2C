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
		if kind == "LOAD" and _cfg.get("savetest"):
			# how long does writing a save of this game take?  (twice: the second one has warm caches)
			for k in (1, 2):
				t0 = time.clock()
				GAME.saveGame(_cfg["savetest"])
				_w("SAVETEST %d: %.2f s, %d bytes" % (k, time.clock() - t0, os.path.getsize(_cfg["savetest"])))
		if kind == "LOAD" and _cfg.get("killhuman") == "1":
			# Benchmark only, in memory only: remove the human player's units so that the AI which takes over the
			# seat has no army of its own to move.  What is timed is then the rest of the world (and the cities).
			pl = GC.getPlayer(GAME.getActivePlayer())
			us = []
			for unit in pl.units():
				us.append(unit)
			for unit in us:
				unit.kill(False, -1)
			_w("KILLHUMAN removed %d units of player %d; left %d" % (len(us), GAME.getActivePlayer(), pl.getNumUnits()))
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


def onGameStart(argsList):
	global _qlTicks
	_start("NEW")
	try:
		_dump()
	except:
		_fail("dump")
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


def onGameUpdate(argsList):
	global _qlTicks, _qlTries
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
			_w("T %d %.3f players=%d cities=%d units=%d pop=%d gold=%d score=%d" % (iTurn - 1, dt, nAlive, nCities, nUnits, nPop, nGold, nScore))
		_tTurn = now
		if _iStartTurn is not None and iTurn - _iStartTurn >= int(_cfg.get("turns", "20")):
			_finish("turn limit")
	except:
		_fail("onBeginGameTurn")


def onBeginPlayerTurn(argsList):
	global _tPlayer
	_tPlayer = (argsList[1], time.clock())
	if _cfg.get("livelog") == "1":
		_w("P %d begin (turn %d)" % (argsList[1], argsList[0]))


def onEndPlayerTurn(argsList):
	global _tPlayer
	if _tPlayer is not None and _tPlayer[0] == argsList[1]:
		dt = time.clock() - _tPlayer[1]
		if _cfg.get("livelog") == "1":
			_w("P %d end %.2f" % (argsList[1], dt))
		r = _players.get(argsList[1])
		if r is None:
			_players[argsList[1]] = [1, dt, dt]
		else:
			r[0] += 1
			r[1] += dt
			if dt > r[2]:
				r[2] = dt
	_tPlayer = None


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
