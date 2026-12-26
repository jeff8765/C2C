# Scenario for the bench hook (Python 2.4, tabs): round 11 "Grandeur" on a COPY of the player's save - BENCH_BRIEF_R11
# B1 (the save loads, ends ten turns, saves to a NEW name, reloads) and B7 (what the player's game shows).
# r11-bench, 2026-11-28.  Lines "R11 OK <test>" / "R11 FAIL <test>" / "R11 <test>".
# Run with bench.py run ... quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=<copy>" (player 0 kept on AI autoplay
# through onPlayerBegin; the hook's own autoplay is reset at player 0's turn start in a loaded save).
#   scn_mode=play     LOAD  the save is loaded: turn, cities, units, the round-11 Types the game holds; PythonErr.log
#                     LANG  the language ladder as the game holds it (CommerceModifiers gold / research of every
#                           CIVICOPTION_LANGUAGE civic, ordered by technology column) - the stage carries ladder v1
#                     FRONT the first round-11 technologies the player meets (columns 25-30): their cost for the
#                           player's team against the core / earlier-pack technologies of the same column
#                     TURNS scn_turns turns under AI autoplay (wall time per turn from the hook's own T lines in
#                           bench.log), then the game saved to scn_savefile (a NEW name, never the player's folder)
#   scn_mode=reload   the saved file loaded again: same turn, same counts, the round-11 record (HzGrandeur) present;
#                     two more turns
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
SV = {"mode": cfg.get("scn_mode", "play"), "t0": None, "done": 0, "wall": []}


def counts():
	nC = 0
	nU = 0
	for i in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive():
			nC += p.getNumCities()
			nU += p.getNumUnits()
	return nC, nU


def lang():
	o = T("CIVICOPTION_LANGUAGE")
	pl = GC.getPlayer(0)
	cs = []
	for c in xrange(GC.getNumCivicInfos()):
		ci = GC.getCivicInfo(c)
		if ci.getCivicOptionType() == o:
			tp = ci.getTechPrereq()
			x = 0
			if tp >= 0:
				x = GC.getTechInfo(tp).getGridX()
			cs.append((x, c))
	cs.sort()
	parts = []
	for x, c in cs:
		ci = GC.getCivicInfo(c)
		parts.append("%s(col %d) %d/%d/%d/%d" % (cshort(c), x, ci.getCommerceModifier(0), ci.getCommerceModifier(1), ci.getCommerceModifier(2), ci.getCommerceModifier(3)))
	note("LANG", "player 0 holds %s; the ladder in the game (gold/research/culture/espionage percent): %s" % (cshort(pl.getCivics(o)), "; ".join(parts)))
	wfile("lang_ladder.tsv", parts)


def front():
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	byCol = {}
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		x = ti.getGridX()
		if ti.isDisable() or x < 25 or x > cfgInt("scn_frontmax", 41):
			continue
		byCol.setdefault(x, []).append((ti.getType(), team.getResearchCost(i), ti.getResearchCost(), int(team.isHasTech(i))))
	r11 = {}
	try:
		rows = open(cfg.get("scn_lists", os.path.join(_D, "r11_lists.tsv"))).read().split("\n")
		for r in rows:
			f = r.split("\t")
			if len(f) > 1 and f[0] == "X":
				r11[f[1]] = 1
	except:
		fail("lists")
	out = []
	for x in sorted(byCol.keys()):
		new = [t for t in byCol[x] if r11.has_key(t[0])]
		old = [t for t in byCol[x] if not r11.has_key(t[0])]
		oc = [t[1] for t in old]
		oc.sort()
		med = 0
		if oc:
			med = oc[len(oc) / 2]
		note("FRONT", "column %d: round-11 %s; others (%d) team cost median %d, range %s..%s" % (x, ", ".join(["%s %d (base %d)" % (t[0].replace("TECH_HZ_", ""), t[1], t[2]) for t in new]) or "none",
			len(old), med, oc and oc[0] or "-", oc and oc[-1] or "-"))
		for t in byCol[x]:
			out.append("%d\t%s\t%d\t%d\t%d\t%d" % (x, t[0], int(r11.has_key(t[0])), t[1], t[2], t[3]))
	wfile("front_techs.tsv", ["column\tType\tround11\tteam_cost\tbase_cost\tknown"] + out)


def r11Types():
	n = {}
	for kind, num, get in (("building", "getNumBuildingInfos", "getBuildingInfo"), ("unit", "getNumUnitInfos", "getUnitInfo"),
			("tech", "getNumTechInfos", "getTechInfo"), ("civic", "getNumCivicInfos", "getCivicInfo")):
		n[kind] = getattr(GC, num)()
	return n


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	SV["clock"] = time.clock()
	try:
		c = counts()
		SV["counts"] = c
		note("LOAD", "%s: turn %d, cities %d, units %d, infos %s" % (SV["mode"], G.getGameTurn(), c[0], c[1], r11Types()))
		pyErrCheck("LOAD")
		lines, fresh = missingTypes()
		check("LOAD", not (lines and fresh), "Xml_MissingTypes.log not written at this start (%s lines, fresh %s)" % (lines and len(lines), fresh))
		if SV["mode"] == "play":
			run("LANG", lang)
			run("FRONT", front)
		else:
			import SdToolKit
			rec = SdToolKit.sdGetGlobal("Horizons", "grandeur")
			note("RELOAD", "HzGrandeur record in the save: %s" % (rec is not None and sorted(rec.keys()) or None))
	except:
		fail("grandeur_save onStart")


def onPlayerBegin(iPlayer, iTurn):
	if not SV["done"] and iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	n = iTurn - SV["t0"]
	now = time.clock()
	SV["wall"].append(now - SV["clock"])
	SV["clock"] = now
	want = cfgInt("scn_turns", 10)
	if SV["mode"] == "reload":
		want = cfgInt("scn_turns", 2)
	if n >= want:
		SV["done"] = 1
		ok("TURNS", "%d turns ended (turn %d -> %d); wall time per turn (s, the first includes the load): %s" % (n, SV["t0"], iTurn,
			" ".join(["%.1f" % w for w in SV["wall"]])))
		pyErrCheck("TURNS")
		sp = cfg.get("scn_savefile")
		if SV["mode"] == "play" and sp:
			t0 = time.clock()
			GC.getGame().saveGame(sp)
			check("SAVE", os.path.isfile(sp), "saved at turn %d in %.1f s to %s (%d bytes)" % (iTurn, time.clock() - t0, sp, os.path.isfile(sp) and os.path.getsize(sp) or -1))
		summary()
		log("R11 SAVE DONE")
		finish("grandeur_save %s" % SV["mode"])
