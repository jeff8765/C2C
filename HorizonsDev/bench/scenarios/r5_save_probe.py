# Scenario for the bench hook (Python 2.4): what round 5 "Epics" does in a loaded save (the player's own game).
# Every turn: for each civilization, the round-5 quests in its log and the round-5 buildings it holds; at load the same
# baseline. After cfg scn_r5s_turns turns (default 4) it writes "R5S DONE" (use it as the stop pattern of ab.py).
# Lines start with R5S.
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {}


def T(s):
	return GC.getInfoTypeForString(s)


def r5types():
	evq, trg, bld = [], [], []
	for i in xrange(GC.getNumEventInfos()):
		info = GC.getEventInfo(i)
		ty = info.getType()
		for p in ("EVENT_HZ_SR_", "EVENT_HZ_SA_", "EVENT_HZ_SB_"):
			if ty.startswith(p):
				if info.isQuest():
					evq.append(i)
				else:
					trg.append(i)
	for i in xrange(GC.getNumBuildingInfos()):
		ty = GC.getBuildingInfo(i).getType()
		ST.setdefault("allb", {})[i] = ty
	return evq, trg


def held(pl):
	out = {}
	(c, it) = pl.firstCity(False)
	while c:
		for b in ST["r5b"]:
			if c.hasBuilding(b):
				out[b] = out.get(b, 0) + 1
		(c, it) = pl.nextCity(it, False)
	return out


def report(tag):
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive() or pl.getNumCities() == 0:
			continue
		q = [GC.getEventInfo(e).getType().replace("EVENT_HZ_", "") for e in ST["q"] if pl.getEventOccured(e) is not None]
		ev = [GC.getEventInfo(e).getType().replace("EVENT_HZ_", "") for e in ST["ev"] if pl.getEventOccured(e) is not None]
		h = held(pl)
		names = ["%s%s" % (GC.getBuildingInfo(b).getType().replace("BUILDING_HZ_", ""), n > 1 and "x%d" % n or "") for b, n in h.items()]
		log("R5S %s player %d (%s, %d cities, research %d): open quests %d %s; recent choices %d %s; round-5 buildings %d %s" % (
			tag, iP, pl.getCivilizationShortDescription(0), pl.getNumCities(), pl.getCurrentResearch(), len(q), q, len(ev), ev,
			len(names), names))


def onStart():
	q, ev = r5types()
	ST["q"], ST["ev"] = q, ev
	ST["r5b"] = []
	for k in ("SR", "SA", "SB"):
		pass
	# the round-5 event-only buildings: every BUILDING_HZ_ type granted by a round-5 event
	for e in ev:
		b = GC.getEventInfo(e).getBuilding()
		if b >= 0 and b not in ST["r5b"]:
			ST["r5b"].append(b)
	ST["t0"] = GC.getGame().getGameTurn()
	log("R5S load: game turn %d; round-5 quest events %d, choice events %d, granted buildings %d" % (ST["t0"], len(q), len(ev), len(ST["r5b"])))
	pl = GC.getPlayer(0)
	log("R5S player 0 status at load: isHuman %s, humanDisabled %s, AI autoplay %d" % (pl.isHuman(), pl.isHumanDisabled(), GC.getGame().getAIAutoPlay(0)))
	report("load")


def onPlayerEnd(iPlayer, iTurn):
	# called by the hook after each player's turn processing; the loaded save's own player is player 0: report what
	# its first turn after the load brought, then stop (a loaded save waits for the modifier-recalculation popup)
	if not ST.has_key("t0") or iPlayer != 0 or ST.get("p0done"):
		return
	ST["p0done"] = 1
	pl = GC.getPlayer(0)
	log("R5S player 0 status: isHuman %s, humanDisabled %s, AI autoplay %d" % (pl.isHuman(), pl.isHumanDisabled(), GC.getGame().getAIAutoPlay(0)))
	report("after player 0's turn %d" % iTurn)
	log("R5S DONE")


def onTurn(iTurn):
	if not ST.has_key("t0"):
		return
	report("turn %d" % iTurn)
	if iTurn - ST["t0"] >= int(cfg.get("scn_r5s_turns", "4")) and not ST.get("done"):
		ST["done"] = 1
		log("R5S DONE")
