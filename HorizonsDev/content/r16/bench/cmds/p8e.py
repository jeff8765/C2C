# P8 d (set PFX): close an AI diplomacy screen left open at load (no input: CyDiplomacy().closeScreen()), then the swarm
# frames: fog-sight near / far, in sight near
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
GC.getGame().setAIAutoPlay(0, 0)
CyInterface().setPausedPopups(True)
try:
    d = CyDiplomacy()
    names = [m for m in dir(d) if m.lower().find("close") >= 0]
    d.closeScreen()
    say("diplomacy: closeScreen called (methods with 'close': %s)" % names)
except:
    say("diplomacy close ERR " + traceback.format_exc().split("\n")[-2])
def closeD():
    try:
        CyDiplomacy().closeScreen()
    except:
        pass


for k in range(15):
    do(closeD)
    wait(2)
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
do(clean)
look(c[0], c[1], 0.45)
wait(5)
shot(PFX + "_fog045", False)
look(c[0], c[1], 1.0)
wait(5)
shot(PFX + "_fogfar", False)
look(c[0] - 14, c[1], 0.3)
wait(5)
shot(PFX + "_rim03", False)
u = GC.getPlayer(0).initUnit(T("UNIT_HZ_SW_COLLECTOR_COHORT"), c[0] + 16, c[1], UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
look(c[0], c[1], 0.45)
wait(5)
shot(PFX + "_sight045", False)
u.kill(False, -1)
