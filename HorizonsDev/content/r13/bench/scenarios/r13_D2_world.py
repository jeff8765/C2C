# r13_D2_world.py (r13-bench, 2026-12-06) = r13_C0_world.py for Stage D2 on the INSTALLED game, plus: BBAI logging in
# memory (city 2 / player 2 / unit 3, as r13_R_rivals) for the "(Horizons r16" lines; HzDeepTime.canAsk / answer
# counted (as r13_C5_save); at the end DT stories fired per player; ctl:scn_more=N in mode reload: N turns after the
# load, then the record again. Lines "R13C1".
# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C1 - a new Ice Age world on the DT + DM test stage
# (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md). Run as the rivals baseline (RIVALS kind: Giant C2C_Sol, Snail,
# the player's options, autorun=0 human seat on AI autoplay, ctl:scn_handicap, ctl:scn_civs=18).
#   ctl:scn_mode=ice     map option "World age" at its default (Ice Age): at GameStart the DT record / plot strings, the
#                        Earth census (land, ice, permafrost, tundra, Shelf Plain, sea ice) against DM's SUMMARY, every
#                        start plot (shelf / ice / permafrost, shelf neighbours, Holocene land in rings 1-2, found value);
#                        the 4 missing civs are added with the MAP SCRIPT's own findStartingPlot (decision 21 rules);
#                        after ctl:scn_turns turns the founded capitals the same way, save to ctl:scn_save, end
#   ctl:scn_mode=reload  the save loaded: record, strings, Shelf Plain count
#   ctl:scn_mode=holo    the option on Holocene: the engine cannot set a custom map option from Python or the ini, so the
#                        map script's iceAgeWanted() is wrapped IN MEMORY to answer False and the real generation runs
#                        again (CyGame.regenerateMap); DT's record from the first (Ice Age) map is deleted so that DT
#                        activates afresh at the first turn as on a map without an Ice Age; then ctl:scn_turns turns:
#                        no Shelf Plain, no HzDT1 string, no plot type / terrain change on Earth
# C0 (r13_C0_world.py, 2026-12-05 afternoon): the same plus per start / capital the non-cold land of rings 1-2 (the map
# script's warm-ring rule, >= 12 of 24), Shelf Plain without a water neighbour in rings 1-2, Shelf Plain with hill / peak /
# bonus; ctl:scn_regen=1: Regenerate Map at turn 0 (DT's MapRegen path, review M1), then ctl:scn_grant=6 gives the
# column-6 technologies so T1 is forecast and played: the run ends when T1's pulse is over (or ctl:scn_max turns).
# Lines "R13C1" (as C1).
from CvPythonExtensions import *
import sys
import time
GC = CyGlobalContext()
SV = {"t0": None, "ticks": 0, "stage": 0, "digest": None, "mod": None, "orig": [], "asks": 0, "answers": 0}
KEYS = {"Autolog__LogLevelCityBBAI": 2, "Autolog__LogLevelPlayerBBAI": 2, "Autolog__LogLevelUnitBBAI": 3}


def wrappedOpt(argsList):
	if argsList[0] in KEYS:
		return KEYS[argsList[0]]
	return SV["orig"][0](argsList)


def setupD2():
	try:
		import CvAppInterface
		SV["orig"].append(CvAppInterface.getOptionINT)
		CvAppInterface.getOptionINT = wrappedOpt
		GC.refreshOptionsBUG()
	except:
		fail("R13C1 BBAI wrap")
	try:
		import HzDeepTime as H
		oc = H.canAsk
		oa = H.answer

		def canAsk2(argsList):
			r = oc(argsList)
			if r:
				SV["asks"] += 1
				note("QUESTION canAsk True turn %d player %s (asked so far %d)" % (GC.getGame().getGameTurn(), argsList[0].ePlayer, SV["asks"]))
			return r

		def answer2(argsList):
			SV["answers"] += 1
			note("ANSWER call turn %d event %s" % (GC.getGame().getGameTurn(), GC.getEventInfo(int(argsList[0])).getType()))
			return oa(argsList)
		H.canAsk = canAsk2
		H.answer = answer2
	except:
		fail("R13C1 question wrap")


def storiesLine(where):
	try:
		import HzDeepTime as H
		tab = H._stories()
		per = {}
		for i in majors():
			pl = GC.getPlayer(i)
			for k in tab.keys():
				if pl.isTriggerFired(k):
					ty = GC.getEventTriggerInfo(k).getType().replace("EVENTTRIGGER_HZ_", "")
					per[ty] = per.get(ty, 0) + 1
		note("STORIES fired %s (story: players): %s; question asked %d, answer calls %d" % (where, sorted(per.items()), SV["asks"], SV["answers"]))
	except:
		fail("R13C1 stories")
COLD = []
CIVS = [("CIVILIZATION_MAYA", "LEADER_PACAL"), ("CIVILIZATION_INCA", "LEADER_HUAYNA_CAPAC"), ("CIVILIZATION_NETHERLANDS", "LEADER_WILHELMINA"),
	("CIVILIZATION_FRANCE", "LEADER_JOANOFARC"), ("CIVILIZATION_JIVARO", "LEADER_CHIEF_HEAD_HUNTER"), ("CIVILIZATION_ZULU", "LEADER_SHAKA"),
	("CIVILIZATION_JAPAN", "LEADER_TOKUGAWA"), ("CIVILIZATION_EGYPT", "LEADER_RAMESSES"), ("CIVILIZATION_CELT", "LEADER_BRENNUS"),
	("CIVILIZATION_INDIA", "LEADER_ASOKA"), ("CIVILIZATION_SUMERIA", "LEADER_GILGAMESH")]


def note(s):
	log("R13C1 " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def majors():
	out = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and not pl.isNPC():
			out.append(i)
	return out


def mapModule():
	nm = GC.getMap().getMapScriptName()
	for k, v in sys.modules.items():
		if v is not None and hasattr(v, "afterGeneration") and hasattr(v, "findStartingPlot") and hasattr(v, "iceAgeWanted"):
			return k, v
	return None, None


def record():
	try:
		import SdToolKit
		return SdToolKit.sdGetGlobal("Horizons", "deeptime")
	except:
		return None


def strings():
	M = GC.getMap()
	n = 0
	for i in xrange(M.numPlots()):
		if M.plotByIndex(i).getScriptData()[:6] == "HzDT1:":
			n += 1
	return n, M.plotByIndex(0).getScriptData()[:7] == "HzDT1H:"


def recLine(where):
	rec = record()
	n, hdr = strings()
	r = "none"
	if rec:
		r = "v=%s ice=%s base=%d ep=%s ph=%s q=%s ans=%s lead=%s" % (rec.get("v"), rec.get("ice"), len(rec.get("base", {})), rec.get("ep"),
			rec.get("ph"), rec.get("q"), rec.get("ans"), rec.get("lead"))
	note("RECORD %s: turn %d, header on plot 0 %s, HzDT1 strings %d, record %s, HzDeepTime loaded %s" % (where, GC.getGame().getGameTurn(),
		hdr, n, r, sys.modules.get("HzDeepTime") is not None))
	return rec


def holoLand(rec, i, p):
	# Holocene plot type of plot i: the stored baseline for changed plots, else the live one
	b = None
	if rec:
		b = rec.get("base", {}).get(i)
	if b is not None:
		return b[0] != 3
	return not p.isWater()


def census(rec, where):
	M = GC.getMap()
	tn = [GC.getTerrainInfo(t).getType() for t in xrange(GC.getNumTerrainInfos())]
	ter = [M.plotByIndex(i).getTerrainType() for i in xrange(M.numPlots())]
	try:
		import HzDeepTimeRules
		zone = HzDeepTimeRules.earthZone({"ter": ter}, tn)
	except:
		fail("R13C1 earthZone")
		return
	iIce = T("FEATURE_ICE")
	cnt = {}
	land = holo = shelfDry = pluvial = seaIce = seaIceNew = 0
	base = {}
	if rec:
		base = rec.get("base", {})
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getFeatureType() == iIce and p.isWater():
			seaIce += 1
			b = base.get(i)
			if b is not None and b[2] != iIce:
				seaIceNew += 1
		if not zone[i]:
			continue
		hl = holoLand(rec, i, p)
		if hl:
			holo += 1
		if not p.isWater():
			land += 1
			nm = tn[ter[i]].replace("TERRAIN_", "")
			cnt[nm] = cnt.get(nm, 0) + 1
			if not hl:
				shelfDry += 1
		elif hl:
			pluvial += 1
	ice = cnt.get("ICE", 0)
	cold = ice + cnt.get("PERMAFROST", 0) + cnt.get("TUNDRA", 0) + cnt.get("JAGGED", 0)
	note("CENSUS %s (Earth zone = HzDeepTimeRules.earthZone): land %d (Holocene %d), ICE %d (%.1f %%), PERMAFROST %d, TUNDRA %d, JAGGED %d, cold %.1f %%, HZ_SHELF %d, dry shelf (Holocene water now land) %d, pluvial (Holocene land now water) %d; sea ice on the whole map %d (new %d)" % (
		where, land, holo, ice, 100.0 * ice / max(1, land), cnt.get("PERMAFROST", 0), cnt.get("TUNDRA", 0), cnt.get("JAGGED", 0),
		100.0 * cold / max(1, land), cnt.get("HZ_SHELF", 0), shelfDry, pluvial, seaIce, seaIceNew))
	return cnt


def startCheck(rec, where, plots):
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	bad = (T("TERRAIN_ICE"), T("TERRAIN_PERMAFROST"), iS)
	W = M.getGridWidth()
	worst = 99
	nbad = 0
	for iP, p in plots:
		if p is None:
			note("START %s P%d: no plot" % (where, iP))
			continue
		nsh = 0
		perm = 0
		warm = 0
		lone = 0
		for dx in xrange(-2, 3):
			for dy in xrange(-2, 3):
				if dx == 0 and dy == 0:
					continue
				q = M.plot(p.getX() + dx, p.getY() + dy)
				if q is None:
					continue
				if max(abs(dx), abs(dy)) == 1 and q.getTerrainType() == iS:
					nsh += 1
				qi = q.getY() * W + q.getX()
				if holoLand(rec, qi, q):
					perm += 1
				dry = 0
				if rec:
					b = rec.get("base", {}).get(qi)
					if b is not None and len(b) > 6 and b[6] > 0:
						dry = 1
				if not q.isWater() and not q.isPeak() and not dry and q.getTerrainType() not in COLD:
					warm += 1
				if q.getTerrainType() == iS and not q.isWater():
					wn = 0
					for ex in xrange(-1, 2):
						for ey in xrange(-1, 2):
							r2 = M.plot(q.getX() + ex, q.getY() + ey)
							if r2 is not None and r2.isWater():
								wn = 1
					if not wn:
						lone += 1
		fv = p.getFoundValue(iP)
		SV.setdefault("warm", []).append(warm)
		SV["lone"] = SV.get("lone", 0) + lone
		isBad = p.getTerrainType() in bad or nsh > 3 or (fv <= 0 and not p.isCity()) or warm < 12 or lone > 0
		if isBad:
			nbad += 1
		worst = min(worst, perm)
		note("START %s P%d %-12s (%d,%d) %s shelf-neighbours %d Holocene land in rings 1-2 %d/24 NON-COLD land %d/24 lone Shelf Plain (no water neighbour) %d found value %d%s" % (where, iP,
			GC.getPlayer(iP).getCivilizationShortDescription(0)[:12], p.getX(), p.getY(), GC.getTerrainInfo(p.getTerrainType()).getType().replace("TERRAIN_", ""),
			nsh, perm, warm, lone, fv, isBad and "  <-- BAD" or ""))
	w = SV.get("warm", [])[-len(plots):]
	w.sort()
	note("START %s summary: %d plots, %d bad (shelf / ice / permafrost / > 3 shelf neighbours / found value 0 / non-cold < 12 / lone Shelf Plain), worst Holocene ring land %d/24, non-cold worst %s median %s, lone Shelf Plain %d; map script fallbacks %s" % (where, len(plots), nbad, worst,
		w and w[0], w and w[len(w) // 2], SV.get("lone", 0), getattr(SV["mod"], "g_dtStartFallbacks", "?")))
	SV["lone"] = 0


def shelfProps(where):
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	n = hill = peak = bonus = 0
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getTerrainType() != iS:
			continue
		n += 1
		if p.isHills():
			hill += 1
		if p.isPeak():
			peak += 1
		if p.getBonusType(-1) >= 0:
			bonus += 1
	note("SHELF %s: Shelf Plain plots %d, on hills %d, peaks %d, with a bonus %d (decision 25: all must be 0)" % (where, n, hill, peak, bonus))


def addCivs(want, mod):
	have = majors()
	if len(have) >= want:
		return
	ref = GC.getPlayer(have[-1])
	kit = [u.getUnitType() for u in ref.units()]
	used = [GC.getPlayer(i).getCivilizationType() for i in have]
	slot = 0
	for civ, ldr in CIVS:
		if len(majors()) >= want:
			break
		ic = T(civ)
		il = T(ldr)
		if ic < 0 or il < 0 or ic in used:
			continue
		while slot < GC.getMAX_PC_PLAYERS() and (GC.getPlayer(slot).isAlive() or GC.getPlayer(slot).isEverAlive()):
			slot += 1
		if slot >= GC.getMAX_PC_PLAYERS():
			return
		try:
			GC.getGame().addPlayer(PlayerTypes(slot), LeaderHeadTypes(il), CivilizationTypes(ic), True)
			pl = GC.getPlayer(slot)
			idx = mod.findStartingPlot((slot,))
			M = GC.getMap()
			p = M.plotByIndex(idx)
			pl.setStartingPlot(p, True)
			for k in kit:
				pl.initUnit(k, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			used.append(ic)
			note("added player %d %s at (%d,%d) by the map script's findStartingPlot (fallbacks so far %s)" % (slot, civ, p.getX(), p.getY(),
				getattr(mod, "g_dtStartFallbacks", "?")))
		except:
			fail("R13C1 addPlayer %s" % civ)
		slot += 1


def mapDigest():
	M = GC.getMap()
	h = 0
	snap = []
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		snap.append((p.getPlotType(), p.getTerrainType()))
		h = (h * 31 + p.getPlotType() * 1000 + p.getTerrainType()) & 0x7FFFFFFF
	SV["snap1"] = snap
	return h


def tn(t):
	if t < 0:
		return "-"
	return GC.getTerrainInfo(t).getType().replace("TERRAIN_", "")


def shelfList(where):
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	out = []
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getTerrainType() == iS:
			out.append("(%d,%d)pt%d" % (p.getX(), p.getY(), p.getPlotType()))
	note("HZ_SHELF plots %s: %d %s" % (where, len(out), " ".join(out[:40])))


def diffList(old):
	M = GC.getMap()
	out = []
	n = 0
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		a = old[i]
		b = (p.getPlotType(), p.getTerrainType())
		if a != b:
			n += 1
			if len(out) < 40:
				out.append("(%d,%d) pt%d %s -> pt%d %s owner %d imp %d" % (p.getX(), p.getY(), a[0], tn(a[1]), b[0], tn(b[1]), p.getOwner(), p.getImprovementType()))
	note("plots changed since the regenerate: %d: %s" % (n, " | ".join(out)))


def onBeginPlayerTurn(argsList):
	try:
		if argsList[1] == 0 and SV["t0"] is not None:
			GC.getGame().setAIAutoPlay(0, 100)
	except:
		pass


def onStart():
	G = GC.getGame()
	mode = cfg.get("scn_mode", "ice")
	M = GC.getMap()
	COLD.extend([T(x) for x in ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA", "TERRAIN_JAGGED", "TERRAIN_HZ_SHELF")])
	try:
		note("sea level %s; map rand seed (ini) %s" % (GC.getSeaLevelInfo(M.getSeaLevel()).getType(), cfg.get("scn_seed", "?")))
	except:
		fail("R13C1 sea level")
	note("START mode %s turn %d map %s %dx%d speed %s" % (mode, G.getGameTurn(), M.getMapScriptName(), M.getGridWidth(), M.getGridHeight(),
		GC.getGameSpeedInfo(G.getGameSpeedType()).getType()))
	if cfg.get("scn_human") == "1":
		G.setAIAutoPlay(0, 100)
		try:
			import CvEventInterface
			CvEventInterface.getEventManager().addEventHandler("BeginPlayerTurn", onBeginPlayerTurn)
		except:
			fail("R13C1 BeginPlayerTurn handler")
	SV["t0"] = G.getGameTurn()
	setupD2()
	if mode == "reload":
		rec = recLine("after reload")
		census(rec, "after reload")
		storiesLine("at the load")
		if cfg.get("scn_more"):
			SV["stage"] = 80
			return
		SV["t0"] = None
		SV["stage"] = 90
		return
	if cfg.get("scn_handicap"):
		try:
			GC.getPlayer(0).setHandicap(T(cfg["scn_handicap"]), True)
		except:
			fail("R13C1 setHandicap")
	note("game handicap %s; majors %d" % (GC.getHandicapInfo(G.getHandicapType()).getType(), len(majors())))
	k, mod = mapModule()
	SV["mod"] = mod
	note("map script module %s; iceAgeWanted() %s; g_dtStartFallbacks %s; g_dtSummary %s; shelf plots %d" % (k, mod and mod.iceAgeWanted(),
		mod and getattr(mod, "g_dtStartFallbacks", "?"), mod and getattr(mod, "g_dtSummary", "?"), mod and len(getattr(mod, "g_dtShelf", {})) or -1))
	if mode == "holo":
		rec = recLine("GameStart, Ice Age map (before the Holocene regenerate)")
		orig = mod.iceAgeWanted
		mod.iceAgeWanted = lambda: False
		try:
			t0 = time.clock()
			r = G.regenerateMap()
			note("regenerateMap (iceAgeWanted -> False) returned %s in %.1f s" % (r, time.clock() - t0))
		except:
			fail("R13C1 regenerate")
		mod.iceAgeWanted = orig
		try:
			import SdToolKit
			SdToolKit.sdDelGlobal("Horizons", "deeptime")
			note("DT record deleted (DT activates again at the first turn)")
		except:
			fail("R13C1 record delete")
		try:
			import HzDeepTime
			HzDeepTime.resetCaches()
		except:
			fail("R13C1 resetCaches")
		recLine("after the Holocene regenerate")
		census(None, "Holocene regenerate")
		SV["digest"] = mapDigest()
		SV["snap0"] = SV["snap1"]
		note("map digest (plot type + terrain, every plot) %d" % SV["digest"])
		shelfList("after the Holocene regenerate")
		return
	rec = recLine("GameStart")
	if cfg.get("scn_regen") == "1":
		census(rec, "GameStart, first map (before the Regenerate)")
		n0 = len(rec.get("base", {}))
		try:
			t0 = time.clock()
			r = G.regenerateMap()
			note("REGEN regenerateMap returned %s in %.1f s (DT's MapRegen handler must drop the record and activate on the new map; its line goes to PythonDbg.log)" % (r, time.clock() - t0))
		except:
			fail("R13C1 regenerate")
		rec = recLine("after the Regenerate")
		note("REGEN record base %d -> %d plots; HzDT1 strings left %d" % (n0, len(rec and rec.get("base", {}) or {}), strings()[0]))
		k, mod = mapModule()
		SV["mod"] = mod
	census(rec, "GameStart")
	shelfProps("GameStart")
	try:
		addCivs(int(cfg.get("scn_civs", "18")), mod)
	except:
		fail("R13C1 addCivs")
	startCheck(rec, "start plots at GameStart", [(i, GC.getPlayer(i).getStartingPlot()) for i in majors()])


def onTurn(iTurn):
	if SV["t0"] is None:
		return
	k = iTurn - SV["t0"]
	mode = cfg.get("scn_mode", "ice")
	if SV["stage"] == 80:
		if k >= int(cfg["scn_more"]):
			rec = recLine("turn %d (%d turns after the load)" % (iTurn, k))
			census(rec, "turn %d after the load" % iTurn)
			storiesLine("turn %d after the load" % iTurn)
			SV["t0"] = None
			finish("R13C1 reload done")
		return
	if k == 1 and mode == "holo":
		recLine("holo turn 1")
		d = mapDigest()
		diffList(SV["snap0"])
	if cfg.get("scn_regen") == "1" and k >= 1 and SV["stage"] < 50:
		r = record()
		if SV["stage"] == 0:
			col = int(cfg.get("scn_grant", "6"))
			t = GC.getTeam(GC.getPlayer(0).getTeam())
			n = 0
			for i in xrange(GC.getNumTechInfos()):
				if GC.getTechInfo(i).getGridX() == col and not t.isHasTech(i):
					t.setHasTech(i, True, 0, False, False)
					n += 1
			note("GRANT turn %d: %d technologies of column %d to P0's team" % (iTurn, n, col))
			SV["stage"] = 1
			SV["plog"] = 0
			return
		try:
			import HzDeepTime
			for e in HzDeepTime.pulseLog[SV["plog"]:]:
				note("PULSE %s" % (e,))
			SV["plog"] = len(HzDeepTime.pulseLog)
		except:
			fail("R13C1 pulseLog")
		note("TURN %d ep %s ph %s q %s pulse %s" % (iTurn, r.get("ep"), r.get("ph"), r.get("q"), r.get("pulse") and r["pulse"].get("id")))
		if r.get("ph") == "T1" and r.get("pulse") is None and not r.get("q"):
			note("T1 COMPLETE at turn %d" % iTurn)
			SV["stage"] = 50
			census(r, "after T1")
		elif k < int(cfg.get("scn_max", "120")):
			return
		else:
			note("T1 NOT complete after %d turns" % k)
			SV["stage"] = 50
	elif k < int(cfg.get("scn_turns", "3")):
		return
	rec = recLine("turn %d" % iTurn)
	if mode == "ice":
		caps = []
		for i in majors():
			pl = GC.getPlayer(i)
			if pl.getNumCities() > 0:
				c = pl.getCapitalCity()
				caps.append((i, GC.getMap().plot(c.getX(), c.getY())))
			else:
				note("P%d has no capital at turn %d" % (i, iTurn))
		startCheck(rec, "capitals at turn %d" % iTurn, caps)
		census(rec, "turn %d" % iTurn)
		shelfProps("turn %d" % iTurn)
		storiesLine("turn %d" % iTurn)
		try:
			GC.getGame().saveGame(cfg["scn_save"])
			note("SAVED %s" % cfg["scn_save"])
		except:
			fail("R13C1 save")
	elif mode == "holo":
		d = mapDigest()
		census(rec, "holo turn %d" % iTurn)
		note("map digest now %d (after the regenerate %d): %s" % (d, SV["digest"], d == SV["digest"] and "UNCHANGED" or "CHANGED"))
		diffList(SV["snap0"])
		shelfList("at the end")
	SV["t0"] = None
	finish("R13C1 done")


def onUpdate():
	if SV["stage"] == 90:
		SV["stage"] = 99
		finish("R13C1 reload done")
