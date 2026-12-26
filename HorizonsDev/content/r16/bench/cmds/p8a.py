# P8 pictures, part a (the converted player's copy): minimap of the whole grown map, the new Sun near / far, Mercury,
# Venus, the old Sun's place, the strip's corners - each without and with the debug reveal (the player has not explored there)
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
import HzSolLayout as L
GC.getGame().setAIAutoPlay(0, 0)
CyInterface().setPausedPopups(True)
M = GC.getMap()
opt = int(M.getCustomMapOption(0))
g = L.SolGeometry(164, 164, opt)
old = g.bodyPlots["SUN"]
ox = sum([i % 164 for i in old]) // len(old)
oy = sum([i // 164 for i in old]) // len(old)
sun, c = sunPlots()
say("P8a: grid %d x %d, new Sun %d plots centre %s, old Sun centre (%d, %d)" % (M.getGridWidth(), M.getGridHeight(), len(sun), c, ox, oy))
do(clean)
SPOTS = (("sun_045", c[0], c[1], 0.45), ("sun_far", c[0], c[1], 1.0), ("mercury", 167, 43, 0.45), ("venus", 152, 55, 0.45),
         ("oldsun", ox, oy, 0.45), ("strip_ne", 176, 8, 0.45), ("strip_se", 176, 155, 0.45), ("seam", 163, 100, 0.45))
for (tag, x, y, z) in SPOTS:
    look(x, y, z)
    wait(4)
    shot("p8a_" + tag, False)
do(dbg, True)
for (tag, x, y, z) in SPOTS:
    look(x, y, z)
    wait(4)
    shot("p8a_" + tag + "_dbg", False)
interface("minimap")
wait(3)
shot("p8a_minimap_dbg", False)
do(dbg, False)
wait(3)
shot("p8a_minimap", False)
interface("show")
