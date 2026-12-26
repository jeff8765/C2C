# 16.1 bench sitting 2: every ORDER_TRAIN in every city queue, with its contract delivery plot (high 16 bits of iData1)
# set ORDTAG first (ot.py). Writes grow\dumps161\orders_<ORDTAG>.txt
M = GC.getMap()
W = M.getGridWidth()
rows = []
nAll = 0
nTrain = 0
for ip in range(GC.getMAX_PLAYERS()):
    pp = GC.getPlayer(ip)
    if not pp.isAlive():
        continue
    (c, it) = pp.firstCity(False)
    while c:
        for q in range(c.getOrderQueueLength()):
            od = c.getOrderFromQueue(q)
            nAll += 1
            if od.eOrderType == OrderTypes.ORDER_TRAIN:
                nTrain += 1
                d1 = od.iData1
                ut = d1 & 0xFFFF
                pi = (d1 >> 16) & 0xFFFF
                if pi != 0xFFFF:
                    rows.append("O %d %d %s | q %d | %s | index %d -> (%d, %d)" % (ip, c.getID(), asc(c.getName()), q,
                        GC.getUnitInfo(ut).getType(), pi, pi % W, pi // W))
        (c, it) = pp.nextCity(it, False)
_f = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "orders_%s.txt" % ORDTAG)
fo = open(_f, "w")
fo.write("width %d, turn %d: orders %d, train %d, with a delivery plot %d\n" % (W, GC.getGame().getGameTurn(), nAll, nTrain, len(rows)))
for r in rows:
    fo.write(r + "\n")
fo.close()
say("ORDERS %s: width %d, orders %d, train %d, with a delivery plot %d" % (ORDTAG, W, nAll, nTrain, len(rows)))
for r in rows[:6]:
    say("  " + r)
