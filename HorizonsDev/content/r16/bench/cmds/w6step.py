# one step of the W6 slow game: pictures when a stage's look is done, else PACE real fields and one turn
PACE = globals().get("PACE", 2)
r = HzSunward._peek()
st, lk = r["st"], r["lk"]
nf = HzSunward._counts(r)[1]
pic = W6["pics"]
g = GC.getGame()
if st >= 1 and lk == st and not pic.has_key(st):
    pic[st] = g.getGameTurn()
    if not ST.get("closeAt"):
        ST["closeAt"] = HzSunward._xy(HzSunward.fieldLog[0][2])
    do(hideGP)
    V("c%d" % st)
    do(sightOn, 3)
    wait(2)
    V("c%dseen" % st)
    do(sightOff)
    if st == 3:
        do(dbg, 1)
        wait(2)
        V("c3debug")
        do(dbg, 0)
    if st in (3, 5):
        do(tabTimed, "tab%d_%d" % (st, ST["xres"]))
        wait(3)
        shot("tab%d_%d" % (st, ST["xres"]), False)
        do(tabClose)
    if st == 5:
        look(ST["c"][0], ST["c"][1], 1.0)
        wait(3)
        shot("mapfar_s5", False)
    say("PIC %d turn %d fields %d" % (st, g.getGameTurn(), nf))
else:
    if nf < 88:
        layTo(min(88, nf + PACE))
    autoplay(1)
    say("TURN %d fields %d st %d lk %d" % (g.getGameTurn(), HzSunward._counts(HzSunward._peek())[1], st, lk))
