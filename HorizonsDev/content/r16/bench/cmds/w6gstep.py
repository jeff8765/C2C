# one step of the W6 BURST game: each stage's fields all laid in one turn; pictures (popups cleared first) once the look is done
r = HzSunward._peek()
st, lk = r["st"], r["lk"]
nf = HzSunward._counts(r)[1]
pic = W6["pics"]
g = GC.getGame()
TH = HzSunward.thresholds(r["n"])
XR = ST.get("xres", 1920)
if st >= 1 and lk == st and not pic.has_key(st):
    clean()
    say("READY %d" % st)
else:
    if lk == st and st < 5:
        layTo(TH[st])
    autoplay(1)
    say("TURN %d fields %d st %d lk %d" % (g.getGameTurn(), HzSunward._counts(HzSunward._peek())[1], st, lk))
