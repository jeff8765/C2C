# Scenario for the bench hook (Python 2.4, tabs): round 15 U7 (the Voyages tab) + U8 (cost of the pulse) on the player's
# save copy (go15 STAGE, stage on, 24 players, every seat AI). r14-bench, 2026-12-06; paper content/r15/BENCH_R15.md.
# Lines "R15T". Files: tab.tsv (every drawing), pulse.tsv (per game turn: pulse calls / seconds / worst, story calls).
#   onStart: every major team gets TECH_HZ_GENERATION_SHIPS (the pulse trigger's technology) - nothing else; trigger
#     indices of LV / LS / LP; the tab drawn with 0 ships
#   turn 1: one ship for player 0 (unit made + consumed, hall in the capital) -> turn 2: the tab with 1 ship
#   turn 3: eleven more ships, made + consumed, halls in the capitals of 11 other players -> turn 5: 12 entries; their
#     launch turns L shifted back so that the news of stage 1 (and for 3 ships later stages, as a catch-up) falls into
#     the measured turns; the tab with 12 ships, at 1024 x 768 and at the run's resolution, every row and star clicked,
#     the Atlas on for the long cards
#   turn ctl:scn_move: player 0's Palace moved to its second-largest city (markers in the old capital: values?)
#   ctl:scn_max turns, the pulse cost per turn throughout.
from CvPythonExtensions import *
import os
import time
execfile(cfg.get("scn_lib", ""), globals())
ST = {"t0": None, "done": 0, "last": None, "shifted": 0, "old": None}
OTHER = ("ALPHA_CENTAURI", "BARNARDS_STAR", "EPSILON_ERIDANI", "ROSS_128", "TAU_CETI", "TEEGARDENS_STAR", "GLIESE_1061",
	"LUYTENS_STAR", "WOLF_1061", "GLIESE_1002", "TRAPPIST_1")


def note(s):
	log("R15T " + s)


def majors():
	out = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive() and not p.isNPC() and not p.isMinorCiv() and p.getTeam() >= 0 and p.getNumCities() > 0:
			out.append(i)
	return out


def giveShip(i, sKey):
	p = GC.getPlayer(i)
	c = p.getCapitalCity()
	u = p.initUnit(GC.getInfoTypeForString(UNITS[sKey]), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	u.kill(True, -1)
	c.changeHasBuilding(hallOf(sKey), True)
	note("SHIP %s for player %d in %s: hall %d" % (sKey, i, cityName(c), c.hasBuilding(hallOf(sKey))))


def tab(tag, res=None):
	import HzHistory
	import HzVoyagesScreen as VS
	t = time.clock()
	HzHistory.show()
	s = HzHistory.screen()
	t1 = time.clock() - t
	if res is not None:
		s.xRes = res[0]
		s.yRes = res[1]
	t = time.clock()
	s.tab = 3
	s.drawTabs()
	s.drawPage()
	t2 = time.clock() - t
	last = dict([(k, v) for k, v in VS.LAST.items() if k not in ("boxes", "layout")])
	note("TAB %s res %dx%d: show %.2f s, Voyages page %.2f s; widgets %d; LAST %s; layout %s" % (tag, s.xRes, s.yRes, t1, t2, len(s.dyn), last,
		VS.LAST.get("layout")))
	wappend("tab.tsv", "%s\t%d\t%d\t%.3f\t%.3f\t%d\t%s" % (tag, s.xRes, s.yRes, t1, t2, len(s.dyn), last))
	return s, VS


def clicks(s, VS, tag):
	ok = 0
	bad = []
	rows = list(VS._state.get("rows", []))
	for k in range(len(rows)):
		VS._state["sel"] = None
		t = time.clock()
		VS.voyagesInput(s, VS.ROW_PREFIX + VS._code(k))
		if VS.LAST.get("card") == rows[k]:
			ok += 1
		else:
			bad.append(("row", k, rows[k], VS.LAST.get("card")))
	stars = list(VS._state.get("stars", []))
	nOk = 0
	for k in range(len(stars)):
		VS._state["sel"] = None
		VS.voyagesInput(s, VS.STAR_PREFIX + VS._code(k))
		if VS.LAST.get("card") == stars[k]:
			nOk += 1
		else:
			bad.append(("star", k, stars[k], VS.LAST.get("card")))
	VS._state["sel"] = None
	note("CLICKS %s: rows %d / %d reach their card, stars %d / %d; wrong %s" % (tag, ok, len(rows), nOk, len(stars), bad[:6]))


def longCards(s, VS, tag):
	"""Card text against its box: lines of text x line height against the box height (addMultilineText box h - lh - 8)."""
	L = VS.LAST.get("layout") or {}
	if not L.get("card"):
		note("LONGCARD %s: no layout" % tag)
		return
	x, y, w, h = L["card"]
	lh = L["lh"]
	M = HVmod()
	f = s.fonts
	rows = {}
	for r in M.ledger(0):
		rows[r["key"]] = r
	import re
	cpl = max(10, int(w / VS._cw(getattr(s, "fontScale", 1), 4)))
	room = (h - lh - 8) // lh
	out = []
	nOver = 0
	for ship in M.ships():
		txt = VS._cardText(M, ship, rows.get(ship["key"]), GC.getGame().getGameTurn(), VS._endTurn(), f, VS._atlas(0))
		n = 0
		for l in txt.split("\n"):
			plain = re.sub(r"<[^>]*>", "", l)
			n += max(1, (len(plain) + cpl - 1) // cpl)
		if n > room:
			nOver += 1
		out.append((ship["key"], n))
	note("LONGCARD %s res %dx%d: box %dx%d px, line height %d, about %d characters per line -> room for %d lines; %d of %d cards longer; (star, wrapped lines) %s" % (
		tag, s.xRes, s.yRes, w, h - lh - 8, lh, cpl, room, nOver, len(out), out))


def triggerOrder():
	parts = []
	for i in xrange(GC.getNumEventTriggerInfos()):
		ty = GC.getEventTriggerInfo(i).getType()
		if ty == "EVENTTRIGGER_HZ_LV_PULSE" or ty.startswith("EVENTTRIGGER_HZ_LS_") or ty.startswith("EVENTTRIGGER_HZ_LP_") or ty == "EVENTTRIGGER_HZ_DA_PULSE":
			parts.append((i, ty))
	ls = [i for i, t in parts if "_LS_" in t]
	lp = [i for i, t in parts if "_LP_" in t]
	note("TRIGGERS LV pulse %s; DA pulse %s; LP %d-%d; LS %d-%d" % ([i for i, t in parts if t.endswith("LV_PULSE")], [i for i, t in parts if t.endswith("DA_PULSE")],
		min(lp), max(lp), min(ls), max(ls)))


def shift():
	"""Launch turns moved back: ship j's landfall news on turn now + 2 + j; three ships also with later stages due."""
	M = HVmod()
	ok, rec = M._load()
	iTurn = GC.getGame().getGameTurn()
	S = M.stageOffsets()
	ents = []
	for iP, pr in rec.get("p", {}).items():
		for k, e in pr["ships"].items():
			ents.append((k, iP, e))
	ents.sort()
	j = 0
	for k, iP, e in ents:
		target = iTurn + 2 + j
		e["L"] = target - e["T"] - S[0] - e["D"]
		j += 1
	# three entries: their stage-2 news due as well (a catch-up of two stages in one pulse)
	for k, iP, e in ents[:3]:
		e["L"] = iTurn + 3 - e["T"] - S[1] - e["D"]
	M._store(rec)
	ST["shifted"] = 1
	note("SHIFT %d entries: %s" % (len(ents), [(k, iP, e["L"], M.newsTurn(e, 1), M.newsTurn(e, 2)) for k, iP, e in ents]))


def pulseRow():
	M = HVmod()
	p = M.STATS["pulse"]
	st = M.STATS["story"]
	cur = (p[0], p[1], st[0], st[1])
	if ST["last"] is not None:
		d = (cur[0] - ST["last"][0], cur[1] - ST["last"][1], cur[2] - ST["last"][2], cur[3] - ST["last"][3])
		wappend("pulse.tsv", "%d\t%d\t%.4f\t%.4f\t%d\t%.4f" % (GC.getGame().getGameTurn(), d[0], d[1], p[2], d[2], d[3]))
		note("PULSE turn %d: %d calls %.1f ms (worst call ever %.1f ms); stories %d calls %.1f ms" % (GC.getGame().getGameTurn(), d[0], d[1] * 1000,
			p[2] * 1000, d[2], d[3] * 1000))
	ST["last"] = cur


def moveCapital():
	pl = GC.getPlayer(0)
	old = pl.getCapitalCity()
	best = None
	for c in pl.cities():
		if c.getID() != old.getID() and (best is None or c.getPopulation() > best.getPopulation()):
			best = c
	mk = [b for b in xrange(GC.getNumBuildingInfos()) if GC.getBuildingInfo(b).getType().startswith("BUILDING_HZ_LV_") and old.hasBuilding(b)]
	def vals(tag):
		parts = []
		for b in mk:
			parts.append("%s in old %d (culture %d research %d) in new %d" % (GC.getBuildingInfo(b).getType()[15:], old.hasBuilding(b),
				old.getBuildingCommerceByBuilding(2, b), old.getBuildingCommerceByBuilding(1, b), best.hasBuilding(b)))
		note("MOVEVAL %s: %s; player building happiness %d; player commerce rates %s" % (tag, parts, pl.getBuildingHappiness(),
			[pl.getCommerceRate(CommerceTypes(k)) for k in xrange(4)]))
	vals("before")
	iPal = B("BUILDING_PALACE")
	best.changeHasBuilding(iPal, True)
	if old.hasBuilding(iPal):
		old.changeHasBuilding(iPal, False)
	note("MOVE capital %s -> %s" % (cityName(old), cityName(pl.getCapitalCity())))
	vals("after")
	ST["old"] = (old, best, vals)


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	M = HVmod()
	note("START turn %d speed %s players %d" % (ST["t0"], GC.getGameSpeedInfo(G.getGameSpeedType()).getType(), len(majors())))
	try:
		triggerOrder()
		iT = GC.getInfoTypeForString("TECH_HZ_GENERATION_SHIPS")
		seen = {}
		for i in majors():
			t = GC.getPlayer(i).getTeam()
			if not seen.has_key(t):
				seen[t] = 1
				GC.getTeam(t).setHasTech(iT, True, i, False, False)
		note("GENERATION SHIPS to %d teams" % len(seen))
		s, VS = tab("0 ships")
		HzHistoryHide()
		pulseRow()
	except:
		fail("R15T start")


def HzHistoryHide():
	import HzHistory
	HzHistory.hide()


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 500)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		M = HVmod()
		pulseRow()
		logNew("turn")
		if k == 1:
			giveShip(0, "LALANDE_21185")
		if k == 2:
			note("LEDGER %s" % ledgerRows())
			tab("1 ship")
			HzHistoryHide()
		if k == 3:
			ms = [i for i in majors() if i != 0]
			for j in range(len(OTHER)):
				giveShip(ms[j % len(ms)], OTHER[j])
		if k == 5:
			note("LEDGER %s" % ledgerRows())
			shift()
			s, VS = tab("12 ships")
			clicks(s, VS, "12 ships")
			longCards(s, VS, "no Atlas")
			T = GC.getTeam(GC.getPlayer(0).getTeam())
			T.changeProjectCount(GC.getInfoTypeForString("PROJECT_HZ_LV_ATLAS"), 1)
			s, VS = tab("12 ships + Atlas")
			longCards(s, VS, "Atlas")
			s, VS = tab("12 ships + Atlas 1024", (1024, 768))
			clicks(s, VS, "1024x768")
			longCards(s, VS, "Atlas 1024x768")
			HzHistoryHide()
		if k == int(cfg.get("scn_move", "12")):
			moveCapital()
		if ST["old"] is not None and k == int(cfg.get("scn_move", "12")) + 1:
			ST["old"][2]("next turn")
		if k % 5 == 0:
			note("TURN %d: ledger %s; P0 markers %s; STATS %s" % (iTurn, ledgerRows(), markersOf(0), M.STATS))
		if k >= int(cfg.get("scn_max", "25")):
			ST["done"] = 1
			s, VS = tab("end")
			HzHistoryHide()
			note("REPORT %s" % M.report())
			finish("R15T done")
	except:
		fail("R15T turn %d" % k)
