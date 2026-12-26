# round-11 copy of firmament_lib.py (r11-bench, 2026-11-28): the same helpers, lines start with R11 OK / R11 FAIL / R11.
# Shared helpers of the round-7 "Tapestry" bench scenarios (Python 2.4).  execfile'd into a scenario's namespace,
# which already holds the hook's log / cfg / fail / finish / outdir (bench\scenarios\tapestry_*.py; the tests and
# their results are described in bench\TAPESTRY_TESTS.md).
# Every check prints ONE line: "R11 OK <test> ..." | "R11 FAIL <test> ..."; "R11 <test> ..." is information.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
R7 = {"ok": 0, "fail": 0, "per": {}, "acq": [], "splash": [], "newflag": None}
HZT = "TECH_HZ_"
# the two new civic categories of round 7 and their effect-free defaults
NEW_OPTIONS = (("CIVICOPTION_HZ_FAMILY", "CIVIC_HZ_KIN_BAND"), ("CIVICOPTION_HZ_CITIES", "CIVIC_HZ_ORGANIC_GROWTH"), ("CIVICOPTION_HZ_DOCTRINE", "CIVIC_HZ_CUSTOMARY_WAR"))


def T(s):
	return GC.getInfoTypeForString(s)


def _count(test, key):
	r = R7["per"].setdefault(test, [0, 0])
	if key == "ok":
		r[0] += 1
	else:
		r[1] += 1
	R7[key] += 1


def ok(test, msg):
	_count(test, "ok")
	log("R11 OK %s %s" % (test, msg))


def bad(test, msg):
	_count(test, "fail")
	log("R11 FAIL %s %s" % (test, msg))


def note(test, msg):
	log("R11 %s %s" % (test, msg))


def check(test, cond, msg):
	if cond:
		ok(test, msg)
	else:
		bad(test, msg)
	return cond


def run(t, fn, *args):
	"""run one test (or one part); an exception is reported and the next test goes on"""
	try:
		return fn(*args)
	except:
		fail("R11 %s %s" % (t, getattr(fn, "__name__", "")))
		bad(t, "exception in %s (traceback above)" % getattr(fn, "__name__", ""))
	return None


def summary():
	parts = ["%s %d/%d" % (t, v[0], v[0] + v[1]) for t, v in sorted(R7["per"].items())]
	log("R11 per test (ok/all): %s" % ", ".join(parts))
	log("R11 SUMMARY ok=%d fail=%d" % (R7["ok"], R7["fail"]))


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def isText(s):
	"""a display text, not a missing key"""
	try:
		s = u"%s" % s
	except:
		return False
	return len(s) > 0 and s.find(u"TXT_KEY") < 0


def flat(s):
	return asc(s).replace("\r", "").replace("\n", "\\n").replace("\t", " ")


def wfile(name, lines):
	p = os.path.join(outdir, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def cfgInt(key, default):
	try:
		return int(cfg.get(key, default))
	except:
		return int(default)


# ------------------------------------------------------------------------------------------------- technologies
def ttype(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE(%d)" % i
	return GC.getTechInfo(i).getType()


def tshort(i):
	s = ttype(i)
	if s.startswith("TECH_"):
		return s[5:]
	return s


def orList(i):
	return [int(j) for j in GC.getTechInfo(i).getPrereqOrTechs()]


def andList(i):
	return [int(j) for j in GC.getTechInfo(i).getPrereqAndTechs()]


def newFlags():
	"""[is it a TECH_HZ_ technology] for every tech index (built once)"""
	if R7["newflag"] is None or len(R7["newflag"]) != GC.getNumTechInfos():
		R7["newflag"] = [GC.getTechInfo(i).getType().startswith(HZT) for i in xrange(GC.getNumTechInfos())]
	return R7["newflag"]


def isNew(i):
	return newFlags()[i]


def numNew():
	return len([1 for f in newFlags() if f])


def techCounts(iTeam):
	"""(owned techs, owned new techs) of a team"""
	team = GC.getTeam(iTeam)
	fl = newFlags()
	n = 0
	nNew = 0
	for i in xrange(len(fl)):
		if team.isHasTech(i):
			n += 1
			if fl[i]:
				nNew += 1
	return n, nNew


def eraType(e):
	if e < 0 or e >= GC.getNumEraInfos():
		return "NONE(%d)" % e
	return GC.getEraInfo(e).getType()


# ------------------------------------------------------------------------------------------------------ civics
def ctype(c):
	if c < 0 or c >= GC.getNumCivicInfos():
		return "NONE(%d)" % c
	return GC.getCivicInfo(c).getType()


def cshort(c):
	s = ctype(c)
	if s.startswith("CIVIC_"):
		return s[6:]
	return s


def otype(o):
	if o < 0 or o >= GC.getNumCivicOptionInfos():
		return "NONE(%d)" % o
	return GC.getCivicOptionInfo(o).getType()


def oshort(o):
	s = otype(o)
	if s.startswith("CIVICOPTION_"):
		return s[12:]
	return s


def civicsOf(pl):
	return [pl.getCivics(o) for o in xrange(GC.getNumCivicOptionInfos())]


def isNewCivic(c):
	return ctype(c).startswith("CIVIC_HZ_")


def isChoice(c):
	"""a new civic that is a choice (has a technology), not one of the two effect-free defaults"""
	return isNewCivic(c) and GC.getCivicInfo(c).getTechPrereq() >= 0


def defaultsHeld(test):
	"""G1 / G2: every living player (NPC included) has a civic in every category, and the default in the two new ones"""
	nO = GC.getNumCivicOptionInfos()
	for optType, civType in NEW_OPTIONS:
		o = T(optType)
		c = T(civType)
		wrong = []
		nP = 0
		if o >= 0:
			for iP in xrange(GC.getMAX_PLAYERS()):
				pl = GC.getPlayer(iP)
				if not pl.isAlive():
					continue
				nP += 1
				if pl.getCivics(o) != c:
					wrong.append("player %d has %s" % (iP, ctype(pl.getCivics(o))))
		check(test, o >= 0 and c >= 0 and not wrong, "every living player (%d, NPC included) holds %s in %s (option id %d, civic id %d) %s" % (
			nP, civType, optType, o, c, wrong[:5]))
	none = []
	nP = 0
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if pl.isAlive():
			nP += 1
			for o in xrange(nO):
				if pl.getCivics(o) < 0:
					none.append("player %d option %d" % (iP, o))
	check(test, not none, "no living player (%d) has an empty civic slot in any of the %d categories %s" % (nP, nO, none[:5]))


# ----------------------------------------------------------------------------------------------------- players
def pcPlayers():
	"""ids of the living players that are no NPC"""
	out = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and not pl.isNPC():
			out.append(i)
	return out


def civName(pl):
	try:
		return GC.getCivilizationInfo(pl.getCivilizationType()).getType().replace("CIVILIZATION_", "")
	except:
		return "?"


def dist(a, b):
	return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def freePlot(avoid, gap, bEarth):
	"""an unowned flat land plot without city, feature or resource, at least `gap` from every plot of avoid; with bEarth
	only ordinary Earth terrains with room around (on C2C_Sol everything else is space)"""
	MAP = GC.getMap()
	good = ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB", "TERRAIN_DESERT", "TERRAIN_TAIGA")
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.isImpassable() or p.getOwner() != -1 or p.getFeatureType() >= 0 or p.getBonusType(-1) >= 0:
			continue
		if bEarth and GC.getTerrainInfo(p.getTerrainType()).getType() not in good:
			continue
		xy = (p.getX(), p.getY())
		far = True
		for a in avoid:
			if dist(a, xy) < gap:
				far = False
				break
		if not far:
			continue
		if bEarth:
			n = 0
			for dx in xrange(-2, 3):
				for dy in xrange(-2, 3):
					q = MAP.plot(p.getX() + dx, p.getY() + dy)
					if q is not None and not q.isWater():
						n += 1
			if n < 15:
				continue
		return p
	return None


def cityPlot(avoid):
	return freePlot(avoid, 6, True) or freePlot(avoid, 4, True) or freePlot(avoid, 3, False)


def newCity(pl, iPlayer, x, y, pop, bCapital):
	c = pl.initCity(x, y)
	c.setCulture(iPlayer, 5000, True)
	c.setPopulation(pop)
	iPal = T("BUILDING_PALACE")
	if bCapital and iPal >= 0 and not c.hasBuilding(iPal):
		c.changeHasBuilding(iPal, True)
	return c


def startCities():
	"""plots to keep clear of: every player's starting plot and every city"""
	out = []
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive():
			if not pl.isNPC():
				sp = pl.getStartingPlot()
				if sp is not None:
					out.append((sp.getX(), sp.getY()))
			for c in pl.cities():
				out.append((c.getX(), c.getY()))
	return out


def addCiv(bHorizons, tag):
	"""a new civilization in a free player slot (CyGame.addPlayer + setAlive, as Revolution does): its player id or
	-1.  bHorizons: one of the pack's own civilizations (CIVILIZATION_HZ_*), else an ordinary one"""
	slot = -1
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if not p.isEverAlive() and not p.isAlive():
			slot = i
			break
	civs, leaders = {}, {}
	for i in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive():
			civs[p.getCivilizationType()] = 1
			leaders[p.getLeaderType()] = 1
	pick = None
	for c in xrange(GC.getNumCivilizationInfos()):
		info = GC.getCivilizationInfo(c)
		if civs.has_key(c) or not info.isPlayable() or (info.getType().find("_HZ_") >= 0) != bHorizons:
			continue
		for l in xrange(GC.getNumLeaderHeadInfos()):
			if not leaders.has_key(l) and info.isLeaders(l):
				pick = (c, l)
				break
		if pick is not None:
			break
	if slot < 0 or pick is None:
		note(tag, "no free player slot / civilization for a test civilization (slot %d, pick %s)" % (slot, pick))
		return -1
	GC.getGame().addPlayer(slot, pick[1], pick[0], False)
	pl = GC.getPlayer(slot)
	pl.setAlive(True, False)
	note(tag, "new player %d: %s / %s, alive %s" % (slot, GC.getCivilizationInfo(pick[0]).getType(), GC.getLeaderHeadInfo(pick[1]).getType(), pl.isAlive()))
	return slot


def boostResearch(pl, iAmount):
	"""research for a test: a commerce change on the palace of the capital (CvCity::setBuildingCommerceChange, the
	engine's own mechanism for event bonuses).  False without a capital with a palace."""
	c = pl.getCapitalCity()
	iPal = T("BUILDING_PALACE")
	if c is None or iPal < 0 or not c.hasBuilding(iPal):
		return False
	c.setBuildingCommerceChange(iPal, CommerceTypes.COMMERCE_RESEARCH, iAmount)
	return True


# ------------------------------------------------------------------------------------------ the state of a game
def stateLines():
	"""Everything round 7 can touch in a game, one item per line (compared offline: before / after a save round
	trip, baseline / stage): G = game counts, TT = team, tech, owned, progress, PL = player line, PC = player,
	civic option, civic, PQ = player, queue position, tech."""
	GAME = GC.getGame()
	out = []
	out.append("G\tturn\t%d" % GAME.getGameTurn())
	out.append("G\ttechInfos\t%d" % GC.getNumTechInfos())
	out.append("G\tcivicInfos\t%d" % GC.getNumCivicInfos())
	out.append("G\tcivicOptions\t%d" % GC.getNumCivicOptionInfos())
	types = [GC.getTechInfo(i).getType() for i in xrange(GC.getNumTechInfos())]
	for iTeam in xrange(GC.getMAX_TEAMS()):
		team = GC.getTeam(iTeam)
		if not team.isAlive():
			continue
		for i in xrange(len(types)):
			h = team.isHasTech(i)
			p = team.getResearchProgress(i)
			if h or p:
				out.append("TT\t%d\t%s\t%d\t%d" % (iTeam, types[i], int(h), p))
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		out.append("PL\t%d\tteam=%d\tciv=%s\tera=%d\tresearch=%s\tqueue=%d\tcities=%d\tanarchy=%d\ttechscore=%d\toverflow=%d\tgold=%d" % (
			iP, pl.getTeam(), civName(pl), pl.getCurrentEra(), ttype(pl.getCurrentResearch()), pl.getLengthResearchQueue(),
			pl.getNumCities(), pl.getAnarchyTurns(), pl.getTechScore(), pl.getOverflowResearch(), pl.getGold()))
		for o in xrange(GC.getNumCivicOptionInfos()):
			out.append("PC\t%d\t%s\t%s" % (iP, GC.getCivicOptionInfo(o).getType(), ctype(pl.getCivics(o))))
		if not pl.isNPC():
			for i in xrange(len(types)):
				if pl.isResearchingTech(i):
					out.append("PQ\t%d\t%d\t%s" % (iP, pl.getQueuePosition(i), types[i]))
	return out


def dumpState(name):
	lines = stateLines()
	wfile(name, lines)
	return len(lines)


# ------------------------------------------------------------------------------------------------- observers
def _onTechAcq(argsList):
	# CvEventManager 'techAcquired': (iTech, iTeam, iPlayer, bAnnounce)
	try:
		R7["acq"].append((GC.getGame().getGameTurn(), int(argsList[0]), int(argsList[1]), int(argsList[2]), bool(argsList[3])))
	except:
		pass


def watchTechs():
	"""record every technology any team acquires from now on: R7["acq"] = [(game turn, tech, team, player, bAnnounce)]"""
	import CvEventInterface
	CvEventInterface.getEventManager().addEventHandler("techAcquired", _onTechAcq)


def watchSplash(bOpen):
	"""count the tech splash screens the game opens (CvScreensInterface.showTechSplash is called when the popup is
	shown): R7["splash"] = [(game turn, tech)].  bOpen: the call goes through to the real screen; without it the
	screen is not opened (an unattended run has nobody to close it, and the popups behind it would never come up)"""
	import CvScreensInterface
	orig = CvScreensInterface.showTechSplash

	def counted(argsList):
		try:
			R7["splash"].append((GC.getGame().getGameTurn(), int(argsList[0])))
		except:
			pass
		if bOpen:
			return orig(argsList)
		return None
	CvScreensInterface.showTechSplash = counted


# ------------------------------------------------------------------------------------------------- the game's logs
def logsDir():
	try:
		import SystemPaths
		return os.path.join(SystemPaths.userDir, "Logs")
	except:
		fail("SystemPaths")
		return None


def liveLog(name):
	"""the text of one of the running game's log files, or None"""
	d = logsDir()
	if d is None:
		return None
	p = os.path.join(d, name)
	if not os.path.isfile(p):
		return None
	try:
		return open(p).read()
	except:
		return None


def missingTypes():
	"""(lines of Xml_MissingTypes.log, written during this game start?).  The game writes that file only when a type is
	missing - and getInfoTypeForString of an unknown name from Python adds a line too - so a file older than this
	run's control file (written by bench.py just before the launch) belongs to an earlier run.  Call it BEFORE the
	scenario asks for any type that may not exist."""
	d = logsDir()
	if d is None:
		return None, False
	p = os.path.join(d, "Xml_MissingTypes.log")
	if not os.path.isfile(p):
		return [], False
	fresh = True
	try:
		ctl = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "control.txt")
		fresh = os.path.getmtime(p) >= os.path.getmtime(ctl)
	except:
		pass
	try:
		lines = [l for l in open(p).read().replace("\r", "").split("\n") if l.strip()]
	except:
		return None, False
	return lines, fresh


def pyErrCheck(test):
	"""PythonErr.log of the running game must be empty (the copy bench.py takes after the run is checked again offline)"""
	txt = liveLog("PythonErr.log")
	if txt is None:
		note(test, "PythonErr.log of the running game cannot be read here - see the copy in the run's logs folder")
		return
	lines = [l for l in txt.replace("\r", "").split("\n") if l.strip()]
	check(test, not lines, "PythonErr.log of the running game is empty (%d lines) %s" % (len(lines), [l[:120] for l in lines[:6]]))


# --------------------------------------------------------------------------- the Old Books (batch TX), if installed
def tapestry():
	"""the module HzTapestry, or None when batch TX is not installed (baseline runs)"""
	if T("EVENTTRIGGER_HZ_OLD_BOOKS") < 0:
		return None
	try:
		import HzTapestry
		return HzTapestry
	except:
		fail("import HzTapestry")
		return None


def gapsNow():
	"""{player: [gap technology Types]} from HzTapestry.gapReport() ({} without batch TX)"""
	out = {}
	hz = tapestry()
	if hz is not None:
		for iPlayer, iTeam, bHuman, lTypes in hz.gapReport():
			out[iPlayer] = lTypes
	return out


def oldBooksAsked(pl):
	"""[1] / [2] / [] : the choices of the Old Books this player has on record"""
	out = []
	for k in (1, 2):
		e = T("EVENT_HZ_OLD_BOOKS_%d" % k)
		if e >= 0 and pl.getEventOccured(e) is not None:
			out.append(k)
	return out


def probeLoad():
	"""the TX author's own probe (staging\\TX\\_work\\bench\\tapestry_probe.py, copied next to this file) in its own
	namespace, so that its TXB lines come out of the same run; None when it is not there or TX is not installed"""
	p = os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_probe.py")
	if tapestry() is None or not os.path.isfile(p):
		note("TXB", "the TX author's probe is not chained (batch TX not installed, or no tapestry_probe.py in bench\\scenarios)")
		return None
	ns = {"log": log, "cfg": cfg, "fail": fail}
	try:
		execfile(p, ns)
		return ns
	except:
		fail("loading tapestry_probe.py")
		return None


def probeCall(ns, name, *args):
	if ns is None:
		return
	fn = ns.get(name)
	if fn is None:
		return
	try:
		fn(*args)
	except:
		fail("tapestry_probe %s" % name)


def probeResult(ns):
	if ns is None:
		return
	st = ns.get("ST", {})
	if not st.get("done") and ns.get("result") is not None:
		# its own schedule has not ended it (it stops later than this scenario): let it draw its conclusions now
		probeCall(ns, "result")
	check("TXB", st.get("done") and not st.get("bad"), "the TX author's probe (mode %s): finished %s, %s checks passed, %d failed %s (its "
		"own lines: R7 OK TX / R7 FAIL TX / TXB)" % (st.get("mode"), bool(st.get("done")), st.get("nok"), len(st.get("bad", [])),
		[b[:140] for b in st.get("bad", [])][:6]))
