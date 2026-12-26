# P7 E1: an AI team that team 0 has not met gets a city beside the Sun's ring; its border reaches the sighted plots.
# Part 1 (E1STEP 1): pick the AI, found the city, report owned sighted plots. Part 2 (E1STEP 2, after a turn): met?
import HzSunward
r = HzSunward._peek()
M = GC.getMap()
t0 = GC.getPlayer(0).getTeam()
if E1STEP == 1:
    cand = []
    for ip in range(1, GC.getMAX_PC_PLAYERS()):
        pp = GC.getPlayer(ip)
        if pp.isAlive() and not pp.isNPC() and not GC.getTeam(t0).isHasMet(pp.getTeam()) and pp.getNumCities() > 0:
            cand.append(ip)
    say("AIs not met by team 0: %s" % cand)
    ring = dict([(HzSunward._xy(i), 1) for i in r["ring"]])
    c = r["c"]
    site = None
    for d in range(14, 25):
        for (dx, dy) in ((d, 0), (0, d), (0, -d), (-d, 0)):
            x = c[0] + dx
            y = c[1] + dy
            if not M.isPlot(x, y):
                continue
            q = P(x, y)
            if q.isCity() or q.getOwner() >= 0 or q.getNumUnits() > 0 or (x, y) in ring:
                continue
            near = [1 for ddx in range(-2, 3) for ddy in range(-2, 3) if (x + ddx, y + ddy) in ring]
            if near:
                site = (x, y)
                break
        if site:
            break
    ip = cand and cand[0] or -1
    if ip >= 0 and site:
        pp = GC.getPlayer(ip)
        pp.initCity(site[0], site[1])
        city = P(site[0], site[1]).getPlotCity()
        city.changeCulture(ip, 5000, True)
        owned = [xy for xy in ring.keys() if P(xy[0], xy[1]).getOwner() == ip]
        sighted = [xy for xy in owned if P(xy[0], xy[1]).hzHasExtraSight(t0)]
        ST["E1"] = (ip, site)
        say("E1: player %d (%s) city at %s; ring plots it owns now %d, of them with team 0's sight flag %d; met %d; visible to team 0 %d" % (
            ip, asc(pp.getCivilizationShortDescription(0)), site, len(owned), len(sighted), GC.getTeam(t0).isHasMet(pp.getTeam()),
            len([1 for xy in owned if P(xy[0], xy[1]).isVisible(t0, False)])))
    else:
        say("E1: no candidate AI %s or site %s" % (cand, site))
else:
    ip, site = ST["E1"]
    pp = GC.getPlayer(ip)
    G = GC.getGame()
    msgs = []
    for i in range(max(0, G.getNumReplayMessages() - 40), G.getNumReplayMessages()):
        t = asc(G.getReplayMessageText(i))
        if t.lower().find(asc(pp.getCivilizationShortDescription(0)).lower()) >= 0 or t.lower().find("met") >= 0 or t.lower().find("contact") >= 0:
            msgs.append("t%d: %s" % (G.getReplayMessageTurn(i), t[:120]))
    say("E1 after a turn (turn %d): team 0 has met player %d: %d; replay lines %s" % (G.getGameTurn(), ip,
        GC.getTeam(t0).isHasMet(pp.getTeam()), msgs[-4:]))
