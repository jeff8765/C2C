# W3 part a: build legality, the Cohort consumed, a second Cohort, movement costs, cities on berth / field
G = GC.getGame()
pl = GC.getPlayer(0)
r = HzSunward._peek()
say("turn %d autoplay %d human %d; %s" % (G.getGameTurn(), G.getAIAutoPlay(0), pl.isHuman(), recS()))
say("automated can build: quarry %d field %d" % (pl.isAutomatedCanBuild(T("BUILD_HZ_SW_OPEN_QUARRY")),
    pl.isAutomatedCanBuild(T("BUILD_HZ_SW_LAY_FIELD"))))
sun = ST["sun"]
berths = []
bare = []
for i in r["ring"]:
    x, y = HzSunward._xy(i)
    p = P(x, y)
    if p.getFeatureType() == FT("BERTH"):
        berths.append((x, y))
    elif p.getFeatureType() < 0 and not p.isCity():
        bare.append((x, y))
say("ring %d: berths %d, bare ring plots %d %s" % (len(r["ring"]), len(berths), len(bare), bare[:8]))
A = ST["A"]
# berth X far from city A; Y another; B (for a city) a third
far = [b for b in berths if cheb(b, A) >= 6]
X = far[0]
Y = far[len(far) // 3]
B = far[2 * len(far) // 3]
Z = bare[0]
S = sun[len(sun) // 2]
ST["X"] = X
ST["Y"] = Y
ST["B"] = B
say("X %s / Y %s / B %s / Z %s / S %s" % (pS(*X), pS(*Y), pS(*B), pS(*Z), pS(*S)))
bF = T("BUILD_HZ_SW_LAY_FIELD")
for w in list(pl.units()):
    if w.getUnitType() == T("UNIT_HZ_SW_COLLECTOR_COHORT"):
        w.kill(False, -1)
u = cohortAt(X[0], X[1])


def cb(u, xy, b=bF):
    q = P(xy[0], xy[1])
    return "unit-group %d (visible %d) plot %d" % (u.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), b, -1, q, False), u.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), b, -1, q, True), q.canBuild(b, 0, False))


say("CANBUILD field on berth X: %s" % cb(u, X))
u2 = cohortAt(Z[0], Z[1])
say("CANBUILD field on bare ring plot Z: %s" % cb(u2, Z))
u3 = cohortAt(S[0], S[1])
say("CANBUILD field on Sun plot S: %s (unit there %d)" % (cb(u3, S), alive(u3) and u3.getX() == S[0]))
# Y inside another team's borders (player 1's territory by setOwner, put back afterwards)
pY = P(Y[0], Y[1])
pY.setOwner(1)
u4 = cohortAt(Y[0], Y[1])
say("CANBUILD field on berth Y owned by player 1 (team %d, at war %d): %s; unit at %s" % (GC.getPlayer(1).getTeam(),
    GC.getTeam(0).isAtWar(GC.getPlayer(1).getTeam()), cb(u4, Y), (u4.getX(), u4.getY())))
pY.setOwner(-1)
say("Y owner back to %d: %s" % (pY.getOwner(), cb(u4, Y)))
for k in (u2, u3, u4):
    try:
        k.kill(False, -1)
    except:
        pass
# the real order on X: two Cohorts on the berth, each given MISSION_BUILD
ev0 = len(EV)
fl0 = len(HzSunward.fieldLog)
u5 = cohortAt(X[0], X[1])
order(u, "BUILD_HZ_SW_LAY_FIELD", X[0], X[1])
after1 = pS(*X)
a1 = (alive(u), alive(u5))
order(u5, "BUILD_HZ_SW_LAY_FIELD", X[0], X[1])
say("ORDER 1 on X -> %s; first alive %d second alive %d" % (after1, a1[0], a1[1]))
say("ORDER 2 (second Cohort) -> %s; second alive %d, its mission %s, activity %s" % (pS(*X), alive(u5),
    alive(u5) and u5.getGroup().getMissionType(0) or "-", alive(u5) and u5.getGroup().getActivityType() or "-"))
say("events %s; fieldLog %s" % (EV[ev0:], HzSunward.fieldLog[fl0:]))
say("record: %s" % recS())
cap = capital()
say("capital markers %s" % markers(cap))
ST["u5"] = u5.getID()
# a field: no second field, no city
say("CANBUILD field on the field X (second Cohort): %s" % (alive(u5) and cb(u5, X) or "unit gone"))
say("CANFOUND on field X %d; on berth B %d; on berth Y %d" % (pl.canFound(X[0], X[1]), pl.canFound(B[0], B[1]),
    pl.canFound(Y[0], Y[1])))
# movement: one real step from X onto a berth, a field and a bare / other plot - moves spent
def step(sU, frm, to):
    w = cohortAt(frm[0], frm[1], sU)
    m0 = w.movesLeft()
    w.getGroup().pushMission(MissionTypes.MISSION_MOVE_TO, to[0], to[1], 0, False, True, MissionAITypes.NO_MISSIONAI, P(frm[0], frm[1]), w)
    res = "%s->%s %s: at %s spent %d of %d" % (frm, to, tn(P(to[0], to[1]).getFeatureType(), "Feature")[8:] or "-", (w.getX(), w.getY()), m0 - w.movesLeft(), m0)
    w.kill(False, -1)
    return res


mv = []
for sU in ("UNIT_HZ_SW_COLLECTOR_COHORT", "UNIT_HZ_BELT_PROSPECTOR", "UNIT_HZ_ORBITAL_ASSEMBLY_SWARM"):
    ui = GC.getUnitInfo(T(sU))
    row = []
    for xy in nine(X[0], X[1]):
        if xy != X:
            row.append(step(sU, X, xy))
    mv.append("%s (ignoreTerrainCost %d, canMoveImpassable %d, moves %d):\n  %s" % (sU, ui.isIgnoreTerrainCost(), ui.isCanMoveImpassable(), ui.getMoves(), "\n  ".join(row)))
say("MOVE STEPS from X:\n" + "\n".join(mv))