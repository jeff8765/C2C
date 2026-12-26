# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage A3 = probe Q6 (ENGINE_MAP_CLIMATE.md): the order of the
# Python GameStart event against CvGame::doPreTurn0, and plot script data written DURING map generation, read at game
# start and after save + reload (r13-bench, 2026-12-05; paper content\r13\BENCH_R13.md).
#   ctl:scn_mode=new     (a NEW small C2C_Sol game, autorun=1): at GameStart log the GameStart handler list and the age
#                        of the engine's AutoSave_Initial file (doPreTurn0 writes it, CvGame.cpp 603-606); then wrap the
#                        loaded map script module's afterGeneration IN MEMORY (no file is changed) so that it writes a
#                        marker "HzDT1:<index>" into the plot script data of every Earth land plot, and run the real
#                        generation sequence again with CyGame.regenerateMap() (CvGame.cpp 715 ff.: erasePlots,
#                        generateRandomMap + addGameElements = the map script, setInitialItems, doPreTurn0); a few updates
#                        later read the markers, save (ctl:scn_save), clear every marker and save again (ctl:scn_save2) for
#                        the size, end the run
#   ctl:scn_mode=reload  (the first save loaded): read the markers back
# Lines start with "R13A3".
from CvPythonExtensions import *
import os
import sys
import time
GC = CyGlobalContext()
SV = {"ticks": 0, "stage": 0, "wrapped": 0, "t0": time.time(), "mod": None}


def note(s):
	log("R13A3 " + s)


def earthLand(p):
	m = GC.getMap()
	cx = (m.getGridWidth() - 1) / 2.0
	cy = (m.getGridHeight() - 1) / 2.0
	r = 0.29 * m.getGridWidth()
	dx = p.getX() - cx
	dy = p.getY() - cy
	return (not p.isWater()) and dx * dx + dy * dy <= r * r


def autosaves():
	out = []
	home = os.environ.get("USERPROFILE", "")
	for base in (os.path.join(home, "OneDrive", "Documents"), os.path.join(home, "Documents")):
		d = os.path.join(base, "My Games", "Beyond the Sword", "Saves", "single", "auto")
		if not os.path.isdir(d):
			continue
		for f in os.listdir(d):
			if f.startswith("AutoSave_Initial"):
				try:
					out.append("%s age %.1f s" % (f, time.time() - os.path.getmtime(os.path.join(d, f))))
				except:
					out.append("%s age ?" % f)
	return out


def handlers(ev):
	try:
		import CvEventInterface
		em = CvEventInterface.getEventManager()
		out = []
		for h in em.EventHandlerMap.get(ev, []):
			nm = getattr(h, "__name__", str(h))
			mod = getattr(h, "__module__", "")
			try:
				mod = h.im_class.__module__ + "." + h.im_class.__name__
			except:
				pass
			out.append("%s.%s" % (mod, nm))
		return out
	except:
		return ["? (%s)" % (sys.exc_info()[1],)]


def countMarkers():
	m = GC.getMap()
	n = good = other = 0
	for i in xrange(m.numPlots()):
		s = m.plotByIndex(i).getScriptData()
		if not s:
			continue
		n += 1
		if s == "HzDT1:%d" % i:
			good += 1
		else:
			other += 1
	return n, good, other


def findMapModule():
	nm = GC.getMap().getMapScriptName()
	cands = []
	for k, v in sys.modules.items():
		if v is None:
			continue
		if hasattr(v, "afterGeneration") and hasattr(v, "generatePlotTypes"):
			cands.append(k)
	note("map script name %s; modules with afterGeneration + generatePlotTypes: %s" % (nm, cands))
	for k in cands:
		if k.lower().endswith(nm.lower().replace(".py", "")) or nm.lower().find(k.lower()) >= 0:
			return k, sys.modules[k]
	if len(cands) == 1:
		return cands[0], sys.modules[cands[0]]
	return None, None


def wrapAfterGeneration(mod):
	orig = mod.afterGeneration

	def afterGenerationWithMarker():
		r = orig()
		try:
			m = GC.getMap()
			n = 0
			for i in xrange(m.numPlots()):
				p = m.plotByIndex(i)
				if earthLand(p):
					p.setScriptData("HzDT1:%d" % i)
					n += 1
			SV["wrapped"] = n
			note("afterGeneration (wrapped in memory) wrote %d markers; turn %d" % (n, GC.getGame().getGameTurn()))
		except:
			fail("R13A3 marker write")
		return r
	mod.afterGeneration = afterGenerationWithMarker
	return orig


def onStart():
	G = GC.getGame()
	mode = cfg.get("scn_mode", "new")
	note("START mode %s turn %d elapsed %d map %s %dx%d; markers on plots now %s" % (mode, G.getGameTurn(), G.getElapsedGameTurns(),
		GC.getMap().getMapScriptName(), GC.getMap().getGridWidth(), GC.getMap().getGridHeight(), countMarkers()))
	if mode == "reload":
		n, good, other = countMarkers()
		note("RELOAD markers read back: %d plots with script data, %d exact HzDT1:<index>, %d other" % (n, good, other))
		SV["stage"] = 90
		return
	note("GameStart handlers in call order: %s" % handlers("GameStart"))
	note("OnLoad handlers in call order: %s" % handlers("OnLoad"))
	note("AutoSave_Initial files at this GameStart handler: %s" % (autosaves() or "none found"))
	try:
		k, mod = findMapModule()
		if mod is None:
			note("map script module NOT found in sys.modules - regenerate skipped")
			SV["stage"] = 2
			return
		orig = wrapAfterGeneration(mod)
		note("canRegenerateMap %s; module %s wrapped" % (G.canRegenerateMap(), k))
		t0 = time.clock()
		r = G.regenerateMap()
		note("regenerateMap returned %s in %.2f s; wrapper wrote %d; markers now %s; AutoSave_Initial %s" % (r, time.clock() - t0, SV["wrapped"],
			countMarkers(), autosaves()))
		mod.afterGeneration = orig
	except:
		fail("R13A3 regenerate")
	SV["stage"] = 1


def onUpdate():
	SV["ticks"] += 1
	if SV["stage"] in (1, 2) and SV["ticks"] >= 30:
		G = GC.getGame()
		n, good, other = countMarkers()
		note("after %d updates (turn %d): %d plots with script data, %d exact, %d other" % (SV["ticks"], G.getGameTurn(), n, good, other))
		try:
			sp = cfg.get("scn_save")
			if sp:
				t0 = time.clock()
				G.saveGame(sp)
				note("SAVED with markers in %.2f s: %s (%d bytes)" % (time.clock() - t0, sp, os.path.getsize(sp)))
				m = GC.getMap()
				for i in xrange(m.numPlots()):
					p = m.plotByIndex(i)
					if p.getScriptData():
						p.setScriptData("")
				note("cleared: markers now %s" % (countMarkers(),))
				sp2 = cfg.get("scn_save2")
				if sp2:
					G.saveGame(sp2)
					note("SAVED without markers: %s (%d bytes)" % (sp2, os.path.getsize(sp2)))
		except:
			fail("R13A3 save")
		SV["stage"] = 90
	if SV["stage"] == 90:
		SV["stage"] = 99
		finish("R13A3 done")
