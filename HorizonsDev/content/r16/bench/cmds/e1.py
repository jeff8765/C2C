g = GC.getGame()
iNE = GameOptionTypes.GAMEOPTION_NO_EVENTS
cap = capital()
iP = GC.getInfoTypeForString("PROCESS_RESEARCH")
cap.clearOrderQueue()
cap.pushOrder(OrderTypes.ORDER_MAINTAIN, iP, -1, False, False, False, True)
say("E OPTIONS: NO_EVENTS %d; TOTAL valid %d; DYSON valid %d; record %s; city API %s" % (g.isOption(iNE), g.isVictoryValid(T("VICTORY_TOTAL")), g.isVictoryValid(T("VICTORY_DYSON_SWARM")), HzSunward._peek() is not None, [m for m in dir(cap) if m.find('roduction') >= 0 or m.find('urry') >= 0]))
ST['xres'] = XR
do(clean)
do(tabTimed, "tabNE0_%d" % XR)
wait(3)
shot("tabNE0_%d" % XR, False)
do(tabClose)
