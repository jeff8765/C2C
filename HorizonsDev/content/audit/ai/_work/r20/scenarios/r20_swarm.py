# Scenario for the bench hook (Python 2.4, tabs): round 16 path for computer players under r20 (audit-ai,
# 2026-12-13). Lines "R20W". A new C2C_Sol game played by the AI (autorun). onStart: every civilization gets every
# enabled technology (Mercury Disassembly, Swarm Orchestration, Kardashev Ascension included) and ctl:scn_gold gold.
# To fit a bench run the pace knobs of HzSunwardData are shortened IN MEMORY for this game only (ctl:scn_fast=1:
# AI_LAG 2, AI_QUARRY_EVERY 1, AI_PERIOD 1, AI_BUY_MULT 4); the rules themselves (mass per field, gold per field, the
# caps, the Keystone floor, the Coordinator price) are the staged ones.
# Every turn: the swarm record - places, fields by owner, stage, Keystone holder; per AI part mass, virtual quarries,
# Coordinator payment, Keystone; Coordinator owners; the game's winner. Ends at a victory or after ctl:scn_max turns.
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t0": None, "done": 0, "last": ""}


def note(s):
	log("R20W " + s)


def civs():
	out = []
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if pl.isAlive() and not pl.isNPC() and not pl.isMinorCiv() and not (p == 0 and pl.isHuman()):
			out.append(p)		# the human seat (ctl:endturn=1, it only carries the difficulty) is left out
	return out


def btype(name):
	for b in xrange(GC.getNumBuildingInfos()):
		if GC.getBuildingInfo(b).getType() == name:
			return b
	return -1


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	# the difficulty: the game's handicap is the average of the human seats' (CvGame::averageHandicaps) and sets the
	# AI's cost percentages; quickstart ignores QuickHandicap, so the human seat's handicap is set here
	# (autorun: no seat is human; a seat on AI autoplay counts as a disabled human - isHumanPlayer(true) - so seat 0 is
	# put on autoplay first; it plays as an AI either way)
	G.setAIAutoPlay(0, 5000)
	want = cfg.get("scn_handicap", "HANDICAP_MONARCH")
	for h in xrange(GC.getNumHandicapInfos()):
		if GC.getHandicapInfo(h).getType() == want:
			GC.getPlayer(0).setHandicap(h, True)
	try:
		import HzSunwardData as D
		if cfg.get("scn_fast", "1") == "1":
			D.AI_LAG = 2
			D.AI_QUARRY_EVERY = 1
			D.AI_PERIOD = 1
			D.AI_BUY_MULT = 4
		note("START turn %d handicap %s; constants AI_LAG %d AI_QUARRY_EVERY %d AI_PERIOD %d AI_BUY_MULT %d AI_MAX_SHARE %d "
			"AI_TOTAL_SHARE %d AI_GOLD_PERCENT %d AI_MASS %d AI_COORD %d" % (SV["t0"],
			GC.getHandicapInfo(G.getHandicapType()).getType(), D.AI_LAG, D.AI_QUARRY_EVERY, D.AI_PERIOD, D.AI_BUY_MULT,
			D.AI_MAX_SHARE, D.AI_TOTAL_SHARE, D.AI_GOLD_PERCENT, D.AI_MASS, D.AI_COORD))
		t0 = time.clock()
		nT = GC.getNumTechInfos()
		want = [i for i in xrange(nT) if not GC.getTechInfo(i).isDisable()]
		skipMerc = cfg.get("scn_nomerc", "")		# players whose team gets no Mercury Disassembly (no virtual quarries)
		done = {}
		n = 0
		for p in civs():
			tm = GC.getPlayer(p).getTeam()
			if not done.has_key(tm):
				done[tm] = 1
				T = GC.getTeam(tm)
				for i in want:
					if str(p) in skipMerc.split(",") and GC.getTechInfo(i).getType() == "TECH_HZ_MERCURY_DISASSEMBLY":
						continue
					if not T.isHasTech(i):
						T.setHasTech(i, True, p, False, False)
						n += 1
			GC.getPlayer(p).changeGold(int(cfg.get("scn_gold", "3000000")))
		note("GRANT every enabled technology (%d) to %d teams: %d grants in %.1f s; gold %s each" % (len(want), len(done),
			n, time.clock() - t0, cfg.get("scn_gold", "3000000")))
		iV = -1
		for v in xrange(GC.getNumVictoryInfos()):
			if GC.getVictoryInfo(v).getType() == "VICTORY_DYSON_SWARM":
				iV = v
		try:
			sEv = str(G.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS))
		except:
			sEv = "?"
		note("VICTORY_DYSON_SWARM index %d valid %s; events off %s" % (iV, iV >= 0 and G.isVictoryValid(iV), sEv))
		for p in civs():
			pl = GC.getPlayer(p)
			note("CIV %d %s human %d humanDisabled %d cities %d" % (p, GC.getCivilizationInfo(pl.getCivilizationType()).getType(),
				int(pl.isHuman()), int(pl.isHumanDisabled()), pl.getNumCities()))
	except:
		fail("R20W start")


def report(iTurn):
	import HzSunward as HS
	rec = HS._peek()
	if rec is None:
		note("TURN %d no record yet" % iTurn)
		return
	by, total = HS._counts(rec)
	parts = []
	for p, pr in rec["p"].items():
		parts.append("%d:m%d,aq%d,cg%d,ks%s,ai%d" % (p, pr.get("m", 0), len(pr.get("aq", [])), pr.get("cg", 0),
			pr.get("ks", "-"), pr.get("ai", -1)))
	iCoord = btype("BUILDING_DYSON_SWARM_COORDINATOR")
	iKey = btype("BUILDING_HZ_SW_KEYSTONE")
	holders = []
	for p in civs():
		pl = GC.getPlayer(p)
		if iCoord >= 0 and pl.getBuildingCount(iCoord) > 0:
			holders.append("coord:%d" % p)
		if iKey >= 0 and pl.getBuildingCount(iKey) > 0:
			holders.append("key:%d" % p)
	G = GC.getGame()
	try:
		for v in xrange(GC.getNumVictoryInfos()):
			if GC.getVictoryInfo(v).getType() == "VICTORY_DYSON_SWARM":
				for p in civs():
					cd = GC.getTeam(GC.getPlayer(p).getTeam()).getVictoryCountdown(v)
					if cd >= 0:
						holders.append("dysonCountdown:%d=%d" % (p, cd))
	except:
		holders.append("countdown?")
	line = "scan %d places %d fields %d by %s stage %d key %d | %s | %s | winner %d state %d" % (rec["scan"], rec["n"], total,
		by, rec["st"], rec.get("key", -1), " ".join(parts), " ".join(holders), G.getWinner(), int(G.getGameState()))
	if line != SV["last"]:
		note("TURN %d %s" % (iTurn, line))
		SV["last"] = line
	return G.getWinner()


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	w = -1
	try:
		w = report(iTurn)
	except:
		fail("R20W turn")
	if (w is not None and w >= 0) or iTurn - SV["t0"] >= int(cfg.get("scn_max", "80")):
		SV["done"] = 1
		note("END turn %d winner %s" % (iTurn, w))
		finish("R20W done")
