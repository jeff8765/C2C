execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
# round 12's V1 (Venus) needs the Venus Sunshade (M1 and M2 are already done). canConstruct is 0 in this game, so:
# changeHasBuilding + round 12's own onBuildingBuilt handler (its build-event path)
cap = capital()
cap.clearOrderQueue()
iB = T("BUILDING_HZ_VENUS_SUNSHADE")
cap.changeHasBuilding(iB, True)
import HzWorldwright
HzWorldwright.onBuildingBuilt((cap, iB))
say("DIAL D turn %d: sunshade %d (module path); _solCheck %s" % (GC.getGame().getGameTurn(), cap.hasBuilding(iB), HzWorldwright._solCheck))
say("mirror rows in V1: %s" % [s["bonus"] for s in HzWorldwright.D.STAGES if s.get("id") == "V1"][:1])
say("round 12 cap %s" % HzWorldwright.D.SOL.get("cap"))
autoplay(4)
