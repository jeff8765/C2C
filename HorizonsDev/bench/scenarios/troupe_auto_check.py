# Scenario for the bench hook (Python 2.4, runs inside the game): "Automate Tour" of the round-4 troupes (2026-11-12,
# engine round 6 = AUTOMATE_PERFORM).  Lines start with TA.  Errors show as HOOKERROR + traceback.
#   Setup (turn 1): all techs but the capstone; our capital (already celebrating) and three more cities at growing
#   distance; a met, peaceful neighbour city; then
#     A  one Troubadours troupe in the capital, automated with the real command (doCommand COMMAND_AUTOMATE)
#     B  a Commedia troupe in the capital, automated a moment later (must pick another city than A: mission targets)
#     C  a Bone-Flute Band (no resident players), automated
#     W  a lone warrior: the command must be refused (canAutomate is false for units without the Perform action)
#   Every turn: where each tracked unit is, whether it is alive and still automated, its mission; every city's
#   happiness timer, resident players and culture; the neighbour's attitude extra towards us.
#   Expected: A, B and C walk to cities that can host a show and perform (units die after the show, cities start
#   celebrating, residents +1 for Troubadours / Commedia); once every reachable own city celebrates, a remaining troupe
#   goes abroad (the neighbour's attitude extra rises to +1) or waits in a city, still automated.
#   (Stacks cannot be formed from Python in this build - no joinGroup binding - so groups are not tested here.)
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {"units": {}, "cities": [], "shows": 0}


def T(s):
	return GC.getInfoTypeForString(s)


def landPlot(avoid, dmin, dmax, near=None):
	MAP = GC.getMap()
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"):
			continue
		ok = 1
		for (x, y) in avoid:
			d = max(abs(x - p.getX()), abs(y - p.getY()))
			if d < 4:
				ok = 0
		if near is not None:
			d = max(abs(near[0] - p.getX()), abs(near[1] - p.getY()))
			if d < dmin or d > dmax:
				ok = 0
		if not ok:
			continue
		if p.getArea() != ST.get("area", p.getArea()):
			continue
		return p
	return None


def residents(c):
	n = 0
	for s in ("SPECIALIST_ARTIST", "SPECIALIST_CELEBRITY"):
		if T(s) >= 0:
			n += c.getAddedFreeSpecialistCount(T(s))
	return n


def clearWild():
	# wild animals and barbarians near our cities block every cautious path of an unarmed troupe (and kill it): this
	# test is about the choice of city, so the area round our capital is cleared every turn
	if "cap" not in ST:
		return 0
	x0, y0 = ST["cap"]
	n = 0
	for iP in xrange(GC.getMAX_PLAYERS()):
		other = GC.getPlayer(iP)
		if not other.isAlive() or not other.isNPC():
			continue
		doomed = []
		for u in other.units():
			if max(abs(u.getX() - x0), abs(u.getY() - y0)) <= 25:
				doomed.append(u)
		for u in doomed:
			u.kill(False, -1)
			n += 1
	return n


def track(tag, u):
	ST["units"][tag] = (u.getOwner(), u.getID())


def automate(tag, u):
	iAuto = int(AutomateTypes.AUTOMATE_PERFORM)
	u.doCommand(CommandTypes.COMMAND_AUTOMATE, iAuto, -1)
	log("TA %s: %s doCommand(AUTOMATE_PERFORM) -> group automate type %d (wanted %d)" % (
		tag, GC.getUnitInfo(u.getUnitType()).getType(), u.getGroup().getAutomateType(), iAuto))


def onStart():
	GAME = GC.getGame()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	ST["player"] = iPlayer
	iCap = T("TECH_KARDASHEV_ASCENSION")
	for i in xrange(GC.getNumTechInfos()):
		if i != iCap and not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
	log("TA AUTOMATE_PERFORM = %d, NUM_AUTOMATE_TYPES = %d, mission %d" % (
		int(AutomateTypes.AUTOMATE_PERFORM), int(AutomateTypes.NUM_AUTOMATE_TYPES), T("MISSION_HZ_PERFORM")))
	found = []
	for i in xrange(GC.getNumActionInfos()):
		btn = GC.getActionInfo(i).getButton()
		if btn and btn.find("hz_perform_auto") >= 0:
			found.append(i)
	log("TA actions with the Automate Tour button: %s (of %d actions)" % (found, GC.getNumActionInfos()))
	p0 = landPlot([], 0, 0)
	ST["area"] = p0.getArea()
	ST["cap"] = (p0.getX(), p0.getY())
	if cfg.get("scn_clearwild", "1") == "1":
		log("TA wild units removed near the capital: %d" % clearWild())
	cap = pl.initCity(p0.getX(), p0.getY())
	cap.setPopulation(20)
	cap.changeHappinessTimer(30)    # the capital is already celebrating: the troupes must travel
	cities = [cap]
	avoid = [(p0.getX(), p0.getY())]
	for (dmin, dmax) in ((4, 6), (7, 10), (11, 16)):
		p = landPlot(avoid, dmin, dmax, (p0.getX(), p0.getY()))
		if p is None:
			log("TA no plot for a city %d-%d plots away" % (dmin, dmax))
			continue
		c = pl.initCity(p.getX(), p.getY())
		c.setPopulation(8)
		cities.append(c)
		avoid.append((p.getX(), p.getY()))
	for c in cities:
		c.setCulture(iPlayer, 5000, True)
	ST["cities"] = [(iPlayer, c.getID()) for c in cities]
	# a neighbour: another civilization's city, met and at peace
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		other = GC.getPlayer(iP)
		if iP == iPlayer or not other.isAlive():
			continue
		p = landPlot(avoid, 5, 9, (p0.getX(), p0.getY()))
		if p is None:
			break
		h = other.initCity(p.getX(), p.getY())
		h.setPopulation(6)
		h.setCulture(iP, 5000, True)
		team.meet(other.getTeam(), False)
		ST["host"] = (iP, h.getID())
		ST["cities"].append((iP, h.getID()))
		log("TA neighbour: player %d, city at (%d,%d), met %s, at war %s, attitude extra %d" % (
			iP, p.getX(), p.getY(), team.isHasMet(other.getTeam()), team.isAtWarWith(other.getTeam()), other.AI_getAttitudeExtra(iPlayer)))
		break
	for c in cities:
		log("TA city %s at (%d,%d), distance %d, timer %d" % (c.getName(), c.getX(), c.getY(),
			max(abs(c.getX() - p0.getX()), abs(c.getY() - p0.getY())), c.getHappinessTimer()))
	x, y = cap.getX(), cap.getY()
	ua = pl.initUnit(T("UNIT_HZ_TROUBADOURS"), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	track("A", ua)
	automate("A", ua)
	ub = pl.initUnit(T("UNIT_HZ_COMMEDIA_TROUPE"), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	track("B", ub)
	automate("B", ub)
	uc = pl.initUnit(T("UNIT_HZ_BONE_FLUTE_BAND"), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	track("C", uc)
	automate("C", uc)
	ul = None
	for u in pl.units():
		if GC.getUnitInfo(u.getUnitType()).getType().find("_HZ_") < 0:
			ul = u
			break
	if ul is not None:
		track("W", ul)
		automate("W", ul)
	report(0)


def report(iTurn):
	parts = []
	for tag in ("A", "B", "C", "W"):
		if tag not in ST["units"]:
			continue
		iP, iID = ST["units"][tag]
		u = GC.getPlayer(iP).getUnit(iID)
		if u is None:
			parts.append("%s gone" % tag)
			continue
		g = u.getGroup()
		m = -1
		if g.getLengthMissionQueue() > 0:
			m = g.getMissionType(0)
		parts.append("%s at (%d,%d) auto %d mission %d moves %d" % (tag, u.getX(), u.getY(), g.getAutomateType(), m, u.movesLeft()))
	log("TA turn %d units: %s" % (iTurn, "; ".join(parts)))
	cs = []
	for (iP, iID) in ST["cities"]:
		c = GC.getPlayer(iP).getCity(iID)
		if c is None:
			continue
		cs.append("%s[p%d] timer %d residents %d culture %d" % (c.getName(), iP, c.getHappinessTimer(), residents(c), c.getCulture(iP)))
	log("TA turn %d cities: %s" % (iTurn, "; ".join(cs)))
	iMe = ST["player"]
	team = GC.getTeam(GC.getPlayer(iMe).getTeam())
	extra = []
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		other = GC.getPlayer(iP)
		if iP == iMe or not other.isAlive():
			continue
		met = team.isHasMet(other.getTeam())
		busy = []
		for c in other.cities():
			if c.getHappinessTimer() > 0 or (met and iTurn == 0):
				busy.append("%s(%d,%d) timer %d revealed %s" % (c.getName(), c.getX(), c.getY(), c.getHappinessTimer(), c.isRevealed(GC.getPlayer(iMe).getTeam(), False)))
		if met or busy or other.AI_getAttitudeExtra(iMe):
			extra.append("p%d met %s war %s attitude extra %d cities: %s" % (iP, met, team.isAtWarWith(other.getTeam()), other.AI_getAttitudeExtra(iMe), ", ".join(busy) or "-"))
	log("TA turn %d others: %s" % (iTurn, " | ".join(extra)))
	n = 0
	if "cap" in ST:
		for iP in xrange(GC.getMAX_PLAYERS()):
			other = GC.getPlayer(iP)
			if other.isAlive() and other.isNPC():
				for u in other.units():
					if max(abs(u.getX() - ST["cap"][0]), abs(u.getY() - ST["cap"][1])) <= 25:
						n += 1
	log("TA turn %d our gold %d, NPC units within 25 plots %d" % (iTurn, GC.getPlayer(iMe).getGold(), n))


def onTurn(iTurn):
	if cfg.get("scn_clearwild", "1") == "1":
		clearWild()
	pl = GC.getPlayer(ST["player"])
	if pl.getGold() < 50000:
		pl.changeGold(100000)      # no bankruptcy: a broke empire disbands units
	report(iTurn)


def onPlayerEnd(iPlayer, iTurn):
	if iPlayer == ST.get("player"):
		report(iTurn)
