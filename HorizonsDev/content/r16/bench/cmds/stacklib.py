def stack(sUnit, xy, sBuild, nMax=80):
    p = P(xy[0], xy[1])
    s0 = pstate(xy[0], xy[1])
    b = T(sBuild)
    n = 0
    ids0 = []
    first = None
    while n < nMax:
        u = cohortAt(xy[0], xy[1], sUnit)
        if first is None:
            first = u.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), b, -1, p, False)
        ids0.append(u)
        n += 1
        order(u, sBuild, xy[0], xy[1])
        if pstate(xy[0], xy[1])[:3] != s0[:3]:
            break
    left = len([u for u in ids0 if alive(u)])
    for u in ids0:
        if alive(u):
            u.kill(False, -1)
    return "%s by %d x %s (first could %d; %d were left alive, removed): %s" % (sBuild, n, sUnit[5:], first, left, pS(*xy))
