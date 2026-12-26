# W5 setup (turn 0): capital + second Earth city, technologies to column 188, two space cities with docking bays,
# round 12's Mars stage M1 started (its two projects), the turn logs
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
hookEvents()
CyInterface().setPausedPopups(True)
GC.getGame().setAIAutoPlay(0, 1)
pl = GC.getPlayer(0)
if pl.getNumCities() == 0:
    sp0 = pl.getStartingPlot()
    pl.initCity(sp0.getX(), sp0.getY())
cap = capital()
n = grant(0, 188)
calmGold()
cap.setPopulation(30)
cap.changeHasBuilding(T("BUILDING_HZ_WORLDSHIP_YARD"), True)
e2 = None
for xy in plotsFor(0, 40, 3):
    if plotDistance(xy[0], xy[1], cap.getX(), cap.getY()) >= 6:
        e2 = xy
        break
pl.initCity(e2[0], e2[1])
c2 = P(e2[0], e2[1]).getPlotCity()
c2.setPopulation(20)
ST["E2"] = e2
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
# two space cities at least 5 from the Sun (outside the ring and its neighbours), 4 apart
space = []
for (dx, dy) in ((14, 4), (14, -4), (13, 8), (13, -8), (16, 0), (12, 12)):
    x = c[0] + dx
    y = c[1] + dy
    if not CyMap().isPlot(x, y) or distSun((x, y), sun) < 5:
        continue
    if pl.canFound(x, y) and len([s for s in space if cheb(s, (x, y)) < 4]) == 0:
        pl.initCity(x, y)
        cc = P(x, y).getPlotCity()
        cc.changeHasBuilding(T("BUILDING_CISLUNAR_DOCKING_BAY"), True)
        cc.setPopulation(10)
        space.append((x, y))
    if len(space) >= 2:
        break
ST["space"] = space
# round 12: the two projects that start Mars stage M1
tm = GC.getTeam(0)
for sP in ("PROJECT_HZ_LIFE_DETECTION_SURVEY", "PROJECT_HZ_COMING_MARTIAN_SPRING"):
    ip = T(sP)
    if ip >= 0 and tm.getProjectCount(ip) == 0:
        tm.changeProjectCount(ip, 1)
say("capital %s %s pop %d yard %d; techs granted %d; Earth city 2 %s %s; space cities %s; Sun %d plots centre %s" % (
    asc(cap.getName()), (cap.getX(), cap.getY()), cap.getPopulation(), cap.hasBuilding(T("BUILDING_HZ_WORLDSHIP_YARD")), n,
    asc(c2.getName()), e2, [(xy, asc(P(xy[0], xy[1]).getPlotCity().getName())) for xy in space], len(sun), c))
say("projects created: %s" % [(sP, GC.getGame().getProjectCreatedCount(T(sP))) for sP in ("PROJECT_HZ_LIFE_DETECTION_SURVEY", "PROJECT_HZ_COMING_MARTIAN_SPRING")])
say("victory DYSON valid %s" % GC.getGame().isVictoryValid(T("VICTORY_DYSON_SWARM")))
for fn in (turnLog, w5turn):
    if fn not in TURN:
        TURN.append(fn)
# round 15: the seedship's real Depart mission; when it is refused (as in run w5), the hall by changeHasBuilding (MODULE PATH)
GC.getGame().setAIAutoPlay(0, 0)
u = GC.getPlayer(0).initUnit(T("UNIT_HZ_SEEDSHIP_LALANDE_21185"), cap.getX(), cap.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
iM = GC.getInfoTypeForString("MISSION_HZ_DEPART")
can = u.getGroup().canStartMission(iM, -1, -1, cap.plot(), False)
u.getGroup().pushMission(MissionTypes(iM), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, cap.plot(), u)
how = "DEPART MISSION"
if not cap.hasBuilding(hallOf(SHIP)):
    how = "MODULE PATH (mission refused: canStartMission %d)" % can
    cap.changeHasBuilding(hallOf(SHIP), True)
    cap.changePopulation(-10)
    if alive(u):
        u.kill(False, -1)
say("SEEDSHIP %s: %s; hall %d; capital population %d" % (SHIP, how, cap.hasBuilding(hallOf(SHIP)), cap.getPopulation()))
ip = T("PROJECT_HZ_ECOPOIESIS_TRIALS")
if tm.getProjectCount(ip) == 0:
    tm.changeProjectCount(ip, 1)
say("M2 project %d" % GC.getGame().getProjectCreatedCount(ip))
sleepAll(0)
autoplay(9)
