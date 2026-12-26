tabClose()
cap = capital()
cap.setPopulation(125)
pop0 = cap.getPopulation()
u = GC.getPlayer(0).initUnit(T("UNIT_HZ_SEEDSHIP_LUYTENS_STAR"), cap.getX(), cap.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
iM = GC.getInfoTypeForString("MISSION_HZ_DEPART")
can = u.getGroup().canStartMission(iM, -1, -1, cap.plot(), False)
u.getGroup().pushMission(MissionTypes(iM), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, cap.plot(), u)
n = 0
for k in range(8):
    if HzSunward.setDial(0, 2, 1):
        n += 1
say("DEPART 2 (real mission, Luyten's Star): can %d hall %d pop %d -> %d; dial %s (%d steps); %s" % (can, cap.hasBuilding(hallOf("LUYTENS_STAR")), pop0, cap.getPopulation(), HzSunward._peek()["p"][0]["d"], n, ship15()))
# W11 material: one quarry by a real Rigger on a Mercury plot not beside a city
r = HzSunward._peek()
qxy = None
for i in r["qp"]:
    x, y = HzSunward._xy(i)
    p = P(x, y)
    if p.getFeatureType() < 0 and not p.isCity() and len([1 for xy in nine(x, y) if P(xy[0], xy[1]).isCity()]) == 0:
        qxy = (x, y)
        break
say("QUARRY at %s: %s" % (qxy, stack("UNIT_HZ_SWARM_RIGGER", qxy, "BUILD_HZ_SW_OPEN_QUARRY")))
for w in list(GC.getPlayer(0).units()):
    if w.getUnitType() == T("UNIT_HZ_SWARM_RIGGER"):
        w.kill(False, -1)
say("quarries %s" % dict([(HzSunward._xy(i), e) for i, e in HzSunward._peek()["q"].items()]))
autoplay(10)
