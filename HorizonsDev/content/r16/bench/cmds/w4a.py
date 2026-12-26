# W4 part a: the Cohort greyed at mass 0 (hover text), then turns ended as the human (forced end turn) one at a time,
# logging mass / feed marker / canTrain at each player-0 turn begin
pl = GC.getPlayer(0)
iC = T("UNIT_HZ_SW_COLLECTOR_COHORT")
cities = [capital(), P(ST["A"][0], ST["A"][1]).getPlotCity(), P(ST["B"][0], ST["B"][1]).getPlotCity()]
for c in cities[1:]:
    c.changeHasBuilding(T("BUILDING_CISLUNAR_DOCKING_BAY"), True)
ST["cities"] = [(c.getX(), c.getY()) for c in cities]


def gate(tag):
    r = HzSunward._peek()
    pr = r["p"][0]
    out = []
    for xy in ST["cities"]:
        c = P(xy[0], xy[1]).getPlotCity()
        out.append("%s train %d/vis %d feedstock %d ledger %d" % (asc(c.getName()), c.canTrain(UnitTypes(iC), False, False, False, False),
            c.canTrain(UnitTypes(iC), False, True, False, False), c.hasBuilding(T("BUILDING_HZ_SW_FEEDSTOCK")), c.hasBuilding(T("BUILDING_HZ_SW_FEED_LEDGER"))))
    return "%s turn %d: mass %d fd %d open berths %d | %s" % (tag, GC.getGame().getGameTurn(), pr["m"], pr["fd"],
        HzSunward.openBerths(r), " | ".join(out))


say(gate("GATE now"))
try:
    say("HOVER (capital): " + asc(CyGameTextMgr().getUnitHelp(iC, False, True, False, cities[0])).replace("\n", " / ")[:900])
except:
    say("hover failed: " + traceback.format_exc().split("\n")[-2])


def gateBegin(iPlayer, iTurn):
    if iPlayer == 0:
        wappend("gate.log", gate("BEGIN P0"))


def gateTurn(iTurn):
    wappend("gate.log", gate("TURN hook"))


if gateBegin not in BEGIN:
    BEGIN.append(gateBegin)
if gateTurn not in TURN:
    TURN.append(gateTurn)


def endTurn():
    GC.getGame().doControl(ControlTypes.CONTROL_FORCEENDTURN)
    note("FORCEENDTURN at turn %d" % GC.getGame().getGameTurn())
