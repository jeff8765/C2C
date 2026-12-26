# Scenario for the bench hook (Python 2.4), 2026-11-18: after the wonder rebalance + national-wonder-cap removal,
# load a COPY of the player's save and read back from the ENGINE (a) every value of content/balance/wonder_plan.json
# (scn_plan = a flattened tsv: type, tag, index, value) and (b) the culture levels' national-wonder caps.
# Lines "RB ..." in the log; "RB DONE" at the end.  Run with ctl:autoplay=0.
from CvPythonExtensions import *
GC = CyGlobalContext()
SV = {"ticks": 0, "done": 0}
GET = {
	"YieldChanges": "getYieldChange", "CommerceChanges": "getCommerceChange", "YieldModifiers": "getYieldModifier",
	"CommerceModifiers": "getCommerceModifier", "GlobalYieldModifiers": "getGlobalYieldModifier",
	"GlobalCommerceModifiers": "getGlobalCommerceModifier", "iHappiness": "getHappiness", "iHealth": "getHealth",
	"iGlobalHappiness": "getGlobalHappiness", "iGlobalHealth": "getGlobalHealth", "iAreaHappiness": "getAreaHappiness",
	"iAreaHealth": "getAreaHealth", "iGreatPeopleRateChange": "getGreatPeopleRateChange",
	"iGreatPeopleRateModifier": "getGreatPeopleRateModifier", "iGlobalGreatPeopleRateModifier": "getGlobalGreatPeopleRateModifier",
	"iTradeRoutes": "getTradeRoutes", "iTradeRouteModifier": "getTradeRouteModifier", "iWorkerSpeedModifier": "getWorkerSpeedModifier",
	"iFoodKept": "getFoodKept", "iExperience": "getFreeExperience", "iMilitaryProductionModifier": "getMilitaryProductionModifier",
	"iGlobalTradeRoutes": "getGlobalTradeRoutes", "iForeignTradeRouteModifier": "getForeignTradeRouteModifier",
}


def note(s):
	log("RB " + s)


def check():
	ok = 0
	bad = []
	unread = {}
	rows = [l.rstrip("\r\n").split("\t") for l in open(cfg["scn_plan"]).readlines() if l.strip()]
	for t, tag, idx, v in rows:
		b = GC.getInfoTypeForString(t)
		if b < 0:
			bad.append("%s missing" % t)
			continue
		info = GC.getBuildingInfo(b)
		fn = getattr(info, GET.get(tag, "-"), None)
		if fn is None:
			unread[tag] = unread.get(tag, 0) + 1
			continue
		try:
			if idx == "-":
				got = fn()
			else:
				got = fn(int(idx))
		except:
			unread[tag] = unread.get(tag, 0) + 1
			continue
		if got == int(v):
			ok += 1
		else:
			bad.append("%s %s[%s]: engine %s, plan %s" % (t, tag, idx, got, v))
	note("plan values read back from the engine: %d equal, %d different %s; tags without a Python getter: %s" % (ok, len(bad), bad[:12], unread))
	# CvCultureLevelInfo has no Python getter for the cap: read it through every city of every player
	caps = {}
	for iP in xrange(GC.getMAX_PLAYERS()):
		q = GC.getPlayer(iP)
		if q.isAlive():
			for c in q.cities():
				k = (c.getCultureLevel(), c.getMaxNumNationalWonders())
				caps[k] = caps.get(k, 0) + 1
	note("(culture level, national-wonder cap): cities - %s" % sorted(caps.items()))
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	cs = [c for c in pl.cities()]
	note("game turn %d, player human %s, cities %d, max national wonders per city now: %s; No Wonder Limit option %s" % (
		GC.getGame().getGameTurn(), pl.isHuman(), len(cs), sorted(set([c.getMaxNumNationalWonders() for c in cs])),
		GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_WONDER_LIMIT)))
	o = GC.getInfoTypeForString("BUILDING_HZ_OLDUVAI_GORGE")
	oi = GC.getBuildingInfo(o)
	note("Olduvai Gorge in the engine: production %d, worker speed %d" % (oi.getYieldChange(1), oi.getWorkerSpeedModifier()))


def onStart():
	try:
		check()
	except:
		fail("rebalance_check")


def onUpdate():
	SV["ticks"] += 1
	if SV["ticks"] == 20 and not SV["done"]:
		SV["done"] = 1
		log("RB DONE")
		finish("rb")
