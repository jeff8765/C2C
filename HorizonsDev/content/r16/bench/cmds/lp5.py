# the five History tabs, each opened and drawn, one picture each (prefix LPT)
import HzHistory


def tabN(t):
    try:
        t0 = time.clock()
        HzHistory.show()
        s = HzHistory.screen()
        s.tab = t
        s.drawTabs()
        s.drawPage()
        say("TABN %s %d drawn in %.0f ms" % (LPT, t, (time.clock() - t0) * 1000.0))
    except:
        say("TABN %s %d ERR %s" % (LPT, t, traceback.format_exc().split("\n")[-2]))


do(clean)
for t in range(5):
    do(tabN, t)
    wait(3)
    shot("%s_tab%d" % (LPT, t), False)
do(tabClose)
