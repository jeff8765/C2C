# W3 part d: ground units over the ring and into the Sun; a field laid by the player beside city B; the quarries
pl = GC.getPlayer(0)
X = ST["X"]
GROUND = ("UNIT_HZ_HABITAT_DEFENCE_CORPS", "UNIT_PLANETARY_INFANTRY")


def step(sU, frm, to):
    w = cohortAt(frm[0], frm[1], sU)
    m0 = w.movesLeft()
    w.getGroup().pushMission(MissionTypes.MISSION_MOVE_TO, to[0], to[1], 0, False, True, MissionAITypes.NO_MISSIONAI,
        P(frm[0], frm[1]), w)
    res = "%s %s/%s: at %s spent %d of %d" % (to, tn(P(to[0], to[1]).getFeatureType(), "Feature")[8:] or "-",
        tn(P(to[0], to[1]).getTerrainType(), "Terrain")[8:], (w.getX(), w.getY()), m0 - w.movesLeft(), m0)
    w.kill(False, -1)
    return res


mv = []
for sU in GROUND:
    row = []
    for xy in nine(X[0], X[1]):
        if xy != X:
            row.append(step(sU, X, xy))
    mv.append("%s (moves %d) from field %s:\n  %s" % (sU, GC.getUnitInfo(T(sU)).getMoves(), X, "\n  ".join(row)))
say("GROUND STEPS:\n" + "\n".join(mv))
# baseline: into the Sun from a ring plot beside it (no veil yet)
r = HzSunward._peek()
sunset = dict([(s, 1) for s in ST["sun"]])
edge = None
for i in r["ring"]:
    xy = HzSunward._xy(i)
    if cheb(xy, ST["A"]) < 4 or cheb(xy, ST["B"]) < 4:
        continue
    for q in nine(xy[0], xy[1]):
        if q in sunset:
            edge = (xy, q)
            break
    if edge:
        break
ST["edge"] = edge
rows = []
for sU in GROUND + ("UNIT_HZ_SW_COLLECTOR_COHORT", "UNIT_HZ_SWARM_RIGGER"):
    rows.append(step(sU, edge[0], edge[1]))
say("INTO THE SUN (unveiled) from %s:\n  %s" % (edge[0], "\n  ".join(rows)))
# a field laid by the player's own order on a berth beside city B (engine write by the build; the module must not
# write there afterwards - _setLook refuses a plot beside a city)
B = ST["B"]
nb = [xy for xy in nine(B[0], B[1]) if P(xy[0], xy[1]).getFeatureType() == FT("BERTH")]
Q = nb[0]
u = cohortAt(Q[0], Q[1])
q = P(Q[0], Q[1])
say("BESIDE CITY B: berth %s; Cohort may build %d" % (pS(*Q), u.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD),
    T("BUILD_HZ_SW_LAY_FIELD"), -1, q, False)))
order(u, "BUILD_HZ_SW_LAY_FIELD", Q[0], Q[1])
say("  after the order: %s; fieldLog last %s; %s" % (pS(*Q), HzSunward.fieldLog[-1:], recS()))
watch("B9", nine(B[0], B[1]))		# from now on (the engine's own write by the order is the baseline)
ST["Q"] = Q
