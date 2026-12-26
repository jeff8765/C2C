# the real Depart mission in the human's turn
cap = capital()
pop0 = cap.getPopulation()
u = GC.getPlayer(0).initUnit(T("UNIT_HZ_SEEDSHIP_LALANDE_21185"), cap.getX(), cap.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
iM = GC.getInfoTypeForString("MISSION_HZ_DEPART")
can = u.getGroup().canStartMission(iM, -1, -1, cap.plot(), False)
u.getGroup().pushMission(MissionTypes(iM), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, cap.plot(), u)
say("DEPART (real mission): canStartMission %d; hall %d; population %d -> %d; unit alive %d; %s" % (can,
    cap.hasBuilding(hallOf(SHIP)), pop0, cap.getPopulation(), alive(u), ship15()))
autoplay(9)
