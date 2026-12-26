execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
import HzCrescendo
td = FakeTD(0)
pr8 = HzCrescendo._prec(HzCrescendo._records(), 0, False)
say("EPILOGUE (function level, fake trigger data; NOT a real Mastery game) turn %d: round 8 swarm record %s; hooked %s; "
    "Coordinator %d Keystone %d -> swarmEpilogue %s, round 8's own %s" % (GC.getGame().getGameTurn(), pr8 and pr8.get("swarm"),
    HzCrescendo.swarmEpilogue is HzSunward._epilogue, GC.getTeam(0).getBuildingCount(T("BUILDING_DYSON_SWARM_COORDINATOR")),
    GC.getTeam(0).getBuildingCount(HzSunward._ids["key"]), HzCrescendo.swarmEpilogue(td), HzSunward._ORIG[0](td)))
cap = capital()
cap.changeHasBuilding(T("BUILDING_DYSON_SWARM_COORDINATOR"), False)
say("Coordinator removed: %d" % GC.getTeam(0).getBuildingCount(T("BUILDING_DYSON_SWARM_COORDINATOR")))
execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'w5k5.py'), globals())
