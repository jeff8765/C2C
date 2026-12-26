# Scenario for the bench hook (Python 2.4), 2026-12-13: after the building raise (tools/building_raise.py), read back
# from the ENGINE every planned value of content/balance/raise/raise_plan.json (scn_plan = a flattened tsv: type, tag,
# index, value; property amounts have no Python getter and are not in the tsv).  Works in a quickstart game (no save
# needed: building infos are global).  Lines "RC ..." in the log; "RC DONE" at the end.  Run with ctl:autoplay=0.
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
	log("RC " + s)


def check():
	ok = 0
	bad = []
	unread = {}
	types = {}
	rows = [l.rstrip("\r\n").split("\t") for l in open(cfg["scn_plan"]).readlines() if l.strip()]
	for t, tag, idx, v in rows:
		types[t] = 1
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
	note("plan values read back from the engine: %d equal, %d different %s; buildings %d; tags without a Python getter: %s" % (
		ok, len(bad), bad[:12], len(types), unread))
	# three spot checks with their names (help text)
	for t in ("BUILDING_HZ_HAFTING_BENCH", "BUILDING_HZ_COKE_OVENS", "BUILDING_HZ_CIVIL_DEFENCE_SHELTERS"):
		b = GC.getInfoTypeForString(t)
		if b >= 0:
			i = GC.getBuildingInfo(b)
			note("%s: yields %d/%d/%d commerce %d/%d/%d/%d health %d" % (t, i.getYieldChange(0), i.getYieldChange(1),
				i.getYieldChange(2), i.getCommerceChange(0), i.getCommerceChange(1), i.getCommerceChange(2),
				i.getCommerceChange(3), i.getHealth()))
	note("game turn %d, buildings %d" % (GC.getGame().getGameTurn(), GC.getNumBuildingInfos()))


def onStart():
	try:
		check()
	except:
		fail("raise_check")


def onUpdate():
	SV["ticks"] += 1
	if SV["ticks"] == 20 and not SV["done"]:
		SV["done"] = 1
		log("RC DONE")
		finish("rc")
