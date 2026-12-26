# W3 setup: capital, technologies to column 177, docking bay, city A beside the ring BEFORE the berths, turn log
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
hookEvents()
pl = GC.getPlayer(0)
if pl.getNumCities() == 0:
    sp0 = pl.getStartingPlot()
    pl.initCity(sp0.getX(), sp0.getY())
cap = capital()
n = grant(0, 177)
cap.changeHasBuilding(T("BUILDING_CISLUNAR_DOCKING_BAY"), True)
say("capital %s at (%d,%d); techs granted %d; orch %d disasm %d; docking bay %d" % (asc(cap.getName()), cap.getX(), cap.getY(), n,
    GC.getTeam(0).isHasTech(T("TECH_HZ_SWARM_ORCHESTRATION")), GC.getTeam(0).isHasTech(T("TECH_HZ_MERCURY_DISASSEMBLY")),
    has(cap, "BUILDING_CISLUNAR_DOCKING_BAY")))
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
say("Sun plots %d centre %s; map %dx%d" % (len(sun), c, CyMap().getGridWidth(), CyMap().getGridHeight()))
# ring candidates by my own count (terrain inner solar, Chebyshev 1-2 of the Sun, no feature / improvement)
rt = ringTerr()
cand = []
for x in range(c[0] - 6, c[0] + 7):
    for y in range(c[1] - 6, c[1] + 7):
        if not CyMap().isPlot(x, y):
            continue
        d = distSun((x, y), sun)
        if d in (1, 2) and P(x, y).getTerrainType() == rt:
            cand.append((x, y))
ST["cand"] = cand
say("ring plots (terrain, distance 1-2) %d" % len(cand))
# city A: east of the Sun, distance 3
x = c[0]
while distSun((x, c[1]), sun) < 3:
    x += 1
ST["A"] = (x, c[1])
pa = P(x, c[1])
say("city A site %s; canFound %d" % (pS(x, c[1]), pl.canFound(x, c[1])))
pl.initCity(x, c[1])
ca = pa.getPlotCity()
say("city A founded: %s; its nine: %s" % (asc(ca.getName()), [pS(a, b) for a, b in nine(x, c[1])]))
watch("A9", nine(x, c[1]))
if turnLog not in TURN:
    TURN.append(turnLog)
say("record now: %s" % recS())
