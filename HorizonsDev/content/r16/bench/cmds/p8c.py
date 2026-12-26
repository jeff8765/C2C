# P8 c: turn times with the Sun on screen (P8CAM = "sun" | "capital"), 3 turns of autoplay; the T lines carry the times
c = ST["c"]
if P8CAM == "sun":
    look(c[0], c[1], 0.45)
else:
    cap = GC.getPlayer(0).getCapitalCity()
    look(cap.getX(), cap.getY(), 0.45)
say("P8c camera %s from turn %d" % (P8CAM, GC.getGame().getGameTurn()))
GC.getGame().setAIAutoPlay(0, 3)
