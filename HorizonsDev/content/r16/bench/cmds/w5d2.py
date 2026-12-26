cap = capital()
iM = GC.getInfoTypeForString('MISSION_HZ_DEPART')
u = [w for w in GC.getPlayer(0).units() if w.getUnitType() == T('UNIT_HZ_SEEDSHIP_LALANDE_21185')][0]
g = u.getGroup()
say('mission %d; can start %d (visible %d); moves %d; active player %d; turn active %d' % (iM, g.canStartMission(iM, -1, -1, cap.plot(), False), g.canStartMission(iM, -1, -1, cap.plot(), True), u.movesLeft(), GC.getGame().getActivePlayer(), GC.getPlayer(0).isTurnActive()))
g.pushMission(MissionTypes(iM), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, cap.plot(), u)
say('after push: hall %d pop %d unit alive %d; %s' % (cap.hasBuilding(hallOf(SHIP)), cap.getPopulation(), alive(u), ship15()))
import HzVoyages
say('voyages report: %s' % [asc(l) for l in HzVoyages.report()][:6])
