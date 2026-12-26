# the Swarm tab's Keystone line, from the holder's seat (0) and from another seat (1)
GC.getGame().setAIAutoPlay(0, 0)
import HzSunwardScreen


def kline(tag):
    try:
        L = HzSunwardScreen.LAST
        tx = [asc(e[5])[:140] for e in L.get("texts", []) if str(e[5]).find("Keystone") >= 0]
        say("KLINE %s active %d: %s" % (tag, GC.getGame().getActivePlayer(), tx))
    except:
        say("KLINE %s ERR %s" % (tag, traceback.format_exc().split("\n")[-2]))


def seat(i):
    GC.getGame().setActivePlayer(i, False)


do(clean)
do(tabTimed, "lpk_own")
do(kline, "own")
wait(3)
shot("lpk_own", False)
do(tabClose)
do(seat, 1)
do(tabTimed, "lpk_seat1")
do(kline, "seat1")
wait(3)
shot("lpk_seat1", False)
do(tabClose)
do(seat, 0)
do(say, "back to seat %d" % 0)
