# one step of the W6 BURST game: each stage's fields all laid in one turn; pictures (popups cleared first) once the look is done
r = HzSunward._peek()
st, lk = r["st"], r["lk"]
nf = HzSunward._counts(r)[1]
pic = W6["pics"]
g = GC.getGame()
TH = HzSunward.thresholds(r["n"])
XR = ST.get("xres", 1920)
if st >= 1 and lk == st and not pic.has_key(st):
    pic[st] = g.getGameTurn()
    if not ST.get("closeAt"):
        ST["closeAt"] = HzSunward._xy(HzSunward.fieldLog[0][2])
    do(clean)
    V("k%d" % st)
    if st in (2, 4):
        do(sightOn, 3)
        wait(2)
        do(clean)
        V("k%dseen" % st)
        do(sightOff)
    if st == 4:
        do(dbg, 1)
        wait(2)
        V("k4debug")
        do(dbg, 0)
    if st in (3, 5):
        do(clean)
        do(tabTimed, "tab%d_%d" % (st, XR))
        wait(3)
        shot("tabk%d_%d" % (st, XR), False)
        do(tabClose)
    if st == 5:
        do(clean)
        look(ST["c"][0], ST["c"][1], 1.0)
        wait(3)
        shot("mapk_s5", False)
    say("PIC %d turn %d fields %d" % (st, g.getGameTurn(), nf))
else:
    if lk == st and st < 5:
        layTo(TH[st])
    autoplay(1)
    say("TURN %d fields %d st %d lk %d" % (g.getGameTurn(), HzSunward._counts(HzSunward._peek())[1], st, lk))
