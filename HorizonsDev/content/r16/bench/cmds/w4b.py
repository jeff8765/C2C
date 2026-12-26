# W4 part b: two Cohorts in one turn - a third space city, mass for two (gift path giveMass), three Cohort orders with
# full production; the turn is played by autoplay(1)
pl = GC.getPlayer(0)
iC = T("UNIT_HZ_SW_COLLECTOR_COHORT")
if len(ST["cities"]) < 4:
    cx = ST["A"][0] + 6
    cy = ST["A"][1] + 4
    say("city C site %s canFound %d" % (pS(cx, cy), pl.canFound(cx, cy)))
    pl.initCity(cx, cy)
    cC = P(cx, cy).getPlotCity()
    cC.changeHasBuilding(T("BUILDING_CISLUNAR_DOCKING_BAY"), True)
    ST["cities"].append((cx, cy))
say(gate("BEFORE gift"))
ok = HzSunward.giveMass(0, 1)
say("giveMass(0, 1) -> %s; %s" % (ok, gate("AFTER gift")))
res = []
for xy in ST["cities"][1:]:
    c = P(xy[0], xy[1]).getPlotCity()
    c.clearOrderQueue()
    try:
        c.pushOrder(OrderTypes.ORDER_TRAIN, iC, -1, False, False, False, False)
    except:
        res.append("pushOrder failed: " + traceback.format_exc().split("\n")[-2])
        continue
    need = c.getProductionNeeded()
    c.changeProduction(need - c.getProductionProgress())
    res.append("%s: order %s, progress %d of %d, turns left %d" % (asc(c.getName()), asc(c.getProductionName()),
        c.getProductionProgress(), need, c.getProductionTurnsLeft()))
say("ORDERS: " + " | ".join(res))
ST["built0"] = len([e for e in EV if e[0] == "built" and e[2] == "UNIT_HZ_SW_COLLECTOR_COHORT"])
ST["ev0"] = len(EV)
