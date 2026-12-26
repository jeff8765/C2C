execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
import HzCrescendo
td = [FakeTD(0)]
g = GC.getGame()
iT = HzCrescendo.D.SWARM_EPILOGUE_TURNS * HzCrescendo._speedPercent() // 100
pr8 = HzCrescendo._prec(HzCrescendo._records(), 0, False)
iK = HzSunward._ids["key"]
kc = None
for c in GC.getPlayer(0).cities():
    if c.hasBuilding(iK):
        kc = c
say("EPILOGUE 2 turn %d: round 8 needs %d turns after record %s; Keystone in %s; %s" % (g.getGameTurn(), iT, pr8 and pr8.get("swarm"),
    kc and asc(kc.getName()), ship15()))
a1 = HzCrescendo.swarmEpilogue(td)
o1 = HzSunward._ORIG[0](td)
kc.changeHasBuilding(iK, False)
a2 = HzCrescendo.swarmEpilogue(td)
o2 = HzSunward._ORIG[0](td)
kc.changeHasBuilding(iK, True)
say("  with Keystone: swarmEpilogue %s (round 8's own %s); Keystone taken away for the call: swarmEpilogue %s (round 8's own %s); "
    "Keystone back %d" % (a1, o1, a2, o2, GC.getTeam(0).getBuildingCount(iK)))
say("winner %d; Coordinator %d; Keystone %d" % (g.getWinner(), GC.getTeam(0).getBuildingCount(T("BUILDING_DYSON_SWARM_COORDINATOR")), GC.getTeam(0).getBuildingCount(iK)))
