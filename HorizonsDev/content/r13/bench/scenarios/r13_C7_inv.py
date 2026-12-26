# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C additions - the FD / YA / DX inventory in the game
# (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md). Lines "R13I".
#   at start: every Type of the staged FD / YA / DX info files exists (getInfoTypeForString), every TXT_KEY they use or
#   define resolves (CyTranslator getText is not the key itself, has no "TXT_KEY_" in it); the 54 EventArt names as
#   the trigger infos give them (getEventArt)
#   the FD wonders: per FD building, the number of cities of any player that canConstruct it now, that hold the Ice Age
#   marker BUILDING_HZ_MARK_ICE_AGE, and whose owner's team has the PrereqTech
#   the two DX guide pages: pedia jumps (CIVILOPEDIA_PAGE_CONCEPT_NEW) then close, queued (bench shotlib); a Python
#   exception shows in PythonErr.log
#   ctl:scn_story=FD|YA  on each later turn: DT's story hook (HzDeepTime.storyCanDo, the real function) is asked for
#   player 0 and every trigger of that batch; when it picks one: player 0 leaves autoplay (human), CyPlayer.trigger(it)
#   runs through the engine (which asks canDoHzDeepTimeStory again), the game is saved to ctl:scn_save and the run ends
#   - the popup is read from the save by popcount_r13.py; ctl:scn_max turns at most
#   ctl:scn_types=<path of runs\inv_types.txt>
from CvPythonExtensions import *
GC = CyGlobalContext()
SV = {"t0": None, "done": 0}


def note(s):
	log("R13I " + s)


def T(s):
	return GC.getInfoTypeForString(s)


class Data:
	def __init__(self, eTrigger, ePlayer):
		self.eTrigger = eTrigger
		self.ePlayer = ePlayer


def checkTypes():
	f = open(cfg["scn_types"], "r")
	lines = f.read().split(chr(10))
	f.close()
	tr = CyTranslator()
	n = {"TYPE": 0, "KEY": 0, "ART": 0}
	bad = []
	for l in lines:
		w = l.split()
		if len(w) != 3:
			continue
		b, kind, name = w
		if kind == "ART":
			continue
		n[kind] += 1
		if kind == "TYPE":
			if T(name) < 0:
				bad.append("TYPE " + name)
		else:
			try:
				s = tr.getText(name, ())
			except:
				s = name
			if s == name or s.find("TXT_KEY_") >= 0 or len(s) == 0:
				bad.append("KEY " + name)
	note("TYPES %d of %d exist; TEXT KEYS %d of %d resolve; missing: %s" % (n["TYPE"] - len([x for x in bad if x[:4] == "TYPE"]), n["TYPE"],
		n["KEY"] - len([x for x in bad if x[:3] == "KEY"]), n["KEY"], bad[:30] or "none"))
	t = GC.getEventTriggerInfo(0)
	note("CvEventTriggerInfo getters with Art / Pic / Image in the name: %s" % [x for x in dir(t) if x.find("Art") >= 0 or x.find("Pic") >= 0 or x.find("Image") >= 0])


def wonders(prefixFile):
	iMark = T("BUILDING_HZ_MARK_ICE_AGE")
	f = open(cfg["scn_types"], "r")
	names = [l.split()[2] for l in f.read().split(chr(10)) if l.startswith("FD TYPE BUILDING_")]
	f.close()
	out = []
	marked = 0
	cities = 0
	for p in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		c, it = pl.firstCity(False)
		while c:
			cities += 1
			if iMark >= 0 and c.hasBuilding(iMark):
				marked += 1
			c, it = pl.nextCity(it, False)
	for b in names:
		k = T(b)
		info = GC.getBuildingInfo(k)
		tech = info.getPrereqAndTech()
		can = 0
		tc = 0
		for p in xrange(GC.getMAX_PLAYERS()):
			pl = GC.getPlayer(p)
			if not pl.isAlive():
				continue
			hasT = tech < 0 or GC.getTeam(pl.getTeam()).isHasTech(tech)
			c, it = pl.firstCity(False)
			while c:
				if hasT:
					tc += 1
				try:
					if c.canConstruct(k, False, False, False):
						can += 1
				except:
					if c.canConstruct(k, False, False, False, False):
						can += 1
				c, it = pl.nextCity(it, False)
		out.append("%s %d/%d" % (b.replace("BUILDING_HZ_", ""), can, tc))
	note("FD WONDERS (cities that canConstruct now / cities whose team has the tech), %d cities, %d with the Ice Age marker: %s" % (cities, marked, ", ".join(out)))


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	r = None
	try:
		import SdToolKit
		r = SdToolKit.sdGetGlobal("Horizons", "deeptime")
	except:
		pass
	note("START turn %d; DT record %s" % (SV["t0"], r and ("ice=%s ep=%s ph=%s ans=%s" % (r.get("ice"), r.get("ep"), r.get("ph"), r.get("ans"))) or "none"))
	b = cfg.get("scn_story", "")
	if b:
		fired = []
		for i in xrange(GC.getNumEventTriggerInfos()):
			ty = GC.getEventTriggerInfo(i).getType()
			if ty.startswith("EVENTTRIGGER_HZ_%s_" % b) and GC.getPlayer(0).isTriggerFired(i):
				fired.append(ty.replace("EVENTTRIGGER_HZ_", ""))
		note("STORIES of %s already fired for P0 (cities %d): %d %s" % (b, GC.getPlayer(0).getNumCities(), len(fired), fired))
	if cfg.get("scn_answer"):
		import HzDeepTime
		HzDeepTime.answer((T("EVENT_HZ_DT_" + cfg["scn_answer"]), None))
		import SdToolKit
		note("ANSWERED %s: record ans %s" % (cfg["scn_answer"], SdToolKit.sdGetGlobal("Horizons", "deeptime").get("ans")))
	if cfg.get("scn_grant"):
		col = int(cfg["scn_grant"])
		tm = GC.getTeam(GC.getPlayer(0).getTeam())
		n = 0
		for i in xrange(GC.getNumTechInfos()):
			if GC.getTechInfo(i).getGridX() == col and not tm.isHasTech(i):
				tm.setHasTech(i, True, 0, False, False)
				n += 1
		note("GRANT turn %d: %d technologies of column %d" % (G.getGameTurn(), n, col))
	try:
		checkTypes()
	except:
		fail("R13I types")
	try:
		wonders(None)
	except:
		fail("R13I wonders")
	try:
		for c in cfg.get("scn_concepts", "CONCEPT_HZ_DEEPTIME_ICE_AGE+CONCEPT_HZ_DEEPTIME_SEASONS").split("+"):
			i = T(c)
			info = GC.getNewConceptInfo(i)
			tr = CyTranslator()
			txt = info.getCivilopedia()
			note("CONCEPT %s index %d: description '%s', pedia text %d characters, a raw TXT_KEY in it %s" % (c, i, info.getDescription().encode("ascii", "replace"), len(txt), txt.find(u"TXT_KEY") >= 0))
			if cfg.get("scn_nopedia"):
				continue
			if cfg.get("scn_hold"):
				SV["hold"] = 1
				G.setAIAutoPlay(0, 0)
				do(note, "PEDIA hold: P0 human %s, autoplay off; the jump comes now" % GC.getPlayer(0).isHuman())
			pedia("concept", c)
			wait(2)
			do(note, "PEDIA %s opened (queued jump done)" % c)
			pedia_close()
			wait(1)
	except:
		fail("R13I concepts")
	if not cfg.get("scn_story", ""):
		then_finish("R13I done")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0 and not SV["done"] and not SV.get("hold"):
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	b = cfg.get("scn_story", "")
	if not b:
		if iTurn - SV["t0"] >= 12:
			SV["done"] = 1
			finish("R13I queue did not finish in 12 turns")
		return
	import HzDeepTime
	pick = -1
	cand = 0
	for i in xrange(GC.getNumEventTriggerInfos()):
		ty = GC.getEventTriggerInfo(i).getType()
		if ty.startswith("EVENTTRIGGER_HZ_%s_" % b):
			cand += 1
			try:
				if HzDeepTime.storyCanDo((Data(i, 0),)):
					pick = i
			except:
				fail("R13I storyCanDo")
	if pick < 0:
		if iTurn % 8 == 5:
			note("STORY turn %d (DT's lane): the hook picks none of %d %s triggers for P0" % (iTurn, cand, b))
		if iTurn - SV["t0"] >= int(cfg.get("scn_max", "40")):
			SV["done"] = 1
			finish("R13I no story")
		return
	t = GC.getEventTriggerInfo(pick)
	G = GC.getGame()
	pl = GC.getPlayer(0)
	G.setAIAutoPlay(0, 0)
	note("STORY turn %d: DT's hook picks %s for P0; P0 human %s; firing through the engine" % (iTurn, t.getType(), pl.isHuman()))
	if cfg.get("scn_pop"):
		c, it = pl.firstCity(False)
		if c:
			before = c.getPopulation()
			c.setPopulation(max(before, int(cfg["scn_pop"])))
			note("STORY setup: P0's capital population %d -> %d (player total %d)" % (before, c.getPopulation(), pl.getTotalPopulation()))
	try:
		d = pl.initTriggeredData(pick, True, -1, -1, -1, -1, -1, -1, -1, -1, -1)
	except:
		d = None
		fail("R13I initTriggeredData")
	if d is None:
		note("STORY the engine returned no triggered data (refused)")
	else:
		note("STORY triggered data id %d trigger %s city %d plot (%d,%d); isTriggerFired %s" % (d.iId, GC.getEventTriggerInfo(d.eTrigger).getType(), d.iCityId, d.iPlotX, d.iPlotY, pl.isTriggerFired(pick)))
		SV["tid"] = d.iId
	wait(3)
	do(probe)
	then_finish("R13I story")
	SV["done"] = 1


def probe():
	pl = GC.getPlayer(0)
	t = None
	try:
		t = pl.getEventTriggered(SV.get("tid", -1))
	except:
		pass
	note("STORY 3 s later: interface focused (a popup waits) %s; triggered data still pending %s; P0 human %s" % (CyInterface().isFocused(), t is not None, pl.isHuman()))
	try:
		GC.getGame().saveGame(cfg["scn_save"])
		note("SAVED %s" % cfg["scn_save"])
	except:
		fail("R13I save")


def unused():
	SV["done"] = 1
	finish("R13I story")
