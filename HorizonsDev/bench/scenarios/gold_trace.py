# Scenario for the bench hook (Python 2.4, runs inside the game): runs orbitals_check.py and, on top of it, writes a
# line (GT ...) every time the active player's gold is seen to have changed, together with the game event at which the
# change was noticed. Answers "where did that gold come from".
import os
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "orbitals_check.py"), globals())

_base_onStart = onStart
_base_onTurn = onTurn
GT = {"last": None, "n": 0}


def _gold():
	return GC.getPlayer(GC.getGame().getActivePlayer()).getGold()


def _describe(name, args):
	try:
		if name == "greatPersonBorn":
			return "%s in %s" % (GC.getUnitInfo(args[0].getUnitType()).getType(), args[2].getName())
		if name in ("unitCreated", "unitKilled"):
			u = args[0]
			return "%s of player %d at (%d,%d)" % (GC.getUnitInfo(u.getUnitType()).getType(), u.getOwner(), u.getX(), u.getY())
		if name == "unitBuilt":
			return "%s in %s" % (GC.getUnitInfo(args[1].getUnitType()).getType(), args[0].getName())
		if name == "buildingBuilt":
			return "%s in %s (owner %d)" % (GC.getBuildingInfo(args[1]).getType(), args[0].getName(), args[0].getOwner())
		if name == "projectBuilt":
			return "%s in %s" % (GC.getProjectInfo(args[1]).getType(), args[0].getName())
		if name == "techAcquired":
			return "%s player %d" % (GC.getTechInfo(args[0]).getType(), args[2])
		if name == "cityDoTurn":
			c = args[0]
			return "%s (owner %d, pop %d, gold rate %d, producing %s)" % (c.getName(), args[1], c.getPopulation(), c.getCommerceRate(0), c.getProductionName())
		if name in ("BeginPlayerTurn", "EndPlayerTurn"):
			return "turn %d player %d" % (args[0], args[1])
		if name == "cityBuilt":
			return "%s (owner %d)" % (args[0].getName(), args[0].getOwner())
		if name == "improvementBuilt":
			return "improvement %d at (%d,%d)" % (args[0], args[1], args[2])
	except:
		return "(no detail)"
	return ""


def _mk(name, always):
	def handler(argsList):
		try:
			g = _gold()
			changed = (g != GT["last"])
			if changed or always:
				if GT["n"] < 600:
					GT["n"] += 1
					if changed:
						log("GT gold %s -> %d (%+d) noticed at %s: %s" % (GT["last"], g, g - (GT["last"] or 0), name, _describe(name, argsList)))
					else:
						log("GT %s: %s" % (name, _describe(name, argsList)))
				GT["last"] = g
		except:
			fail("GT " + name)
	return handler


def onStart():
	_base_onStart()
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	GT["last"] = pl.getGold()
	log("GT after onStart: gold %d, gold per turn %d, gold rate %d, research rate %d, commerce sliders gold %d research %d culture %d espionage %d" % (
		pl.getGold(), pl.getGoldPerTurn(), pl.calculateGoldRate(), pl.calculateResearchRate(-1),
		pl.getCommercePercent(CommerceTypes.COMMERCE_GOLD), pl.getCommercePercent(CommerceTypes.COMMERCE_RESEARCH),
		pl.getCommercePercent(CommerceTypes.COMMERCE_CULTURE), pl.getCommercePercent(CommerceTypes.COMMERCE_ESPIONAGE)))
	import CvEventInterface
	em = CvEventInterface.getEventManager()
	for name, always in (("BeginPlayerTurn", False), ("EndPlayerTurn", False), ("cityDoTurn", False), ("greatPersonBorn", True),
			("unitCreated", False), ("unitKilled", True), ("unitBuilt", False), ("buildingBuilt", False), ("projectBuilt", True),
			("techAcquired", True), ("cityBuilt", False), ("improvementBuilt", False), ("BeginGameTurn", False), ("gameUpdate", False)):
		em.addEventHandler(name, _mk(name, always))
	log("GT handlers registered")


def onTurn(iTurn):
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	units = {}
	try:
		for u in pl.units():
			ty = GC.getUnitInfo(u.getUnitType()).getType()
			units[ty] = units.get(ty, 0) + 1
	except:
		fail("GT unit list")
	log("GT onTurn %d: gold %d, anarchy %s, golden age %s, gold rate %d, units %s" % (iTurn, pl.getGold(), pl.isAnarchy(), pl.isGoldenAge(), pl.calculateGoldRate(), units))
	# which random events have happened to this player so far (new ones since the last turn), with their gold
	try:
		seen = GT.setdefault("events", {})
		new = []
		total = 0
		for i in xrange(GC.getNumEventInfos()):
			if i in seen:
				continue
			if pl.getEventOccured(i) is not None:
				seen[i] = 1
				info = GC.getEventInfo(i)
				new.append("%s (gold %d)" % (info.getType(), info.getGold()))
				total += info.getGold()
		log("GT onTurn %d: events that happened since the last report: %d, base gold in sum %d: %s" % (iTurn, len(new), total, "; ".join(new)))
	except:
		fail("GT event list")
	_base_onTurn(iTurn)
