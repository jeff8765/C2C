# W3 part c: the units left on the ring, a Cohort on a field, the Sun plot, movement, a city on a berth
pl = GC.getPlayer(0)
iC = T("UNIT_HZ_SW_COLLECTOR_COHORT")
left = []
for w in pl.units():
    if w.getUnitType() in (iC, T("UNIT_HZ_SWARM_RIGGER")):
        left.append((w, (w.getX(), w.getY())))
say("units of mine left: %s" % [(tn(w.getUnitType(), "Unit")[5:], xy, tn(P(xy[0], xy[1]).getFeatureType(), "Feature")[8:]) for w, xy in left])
bF = T("BUILD_HZ_SW_LAY_FIELD")
for w, xy in left:
    if w.getUnitType() == iC and P(xy[0], xy[1]).getFeatureType() != FT("BERTH"):
        q = P(xy[0], xy[1])
        say("CANBUILD field by the idle Cohort on %s: group %d (visible %d) plot %d" % (pS(*xy),
            w.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), bF, -1, q, False),
            w.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), bF, -1, q, True), q.canBuild(bF, 0, False)))
        n0 = q.getNumUnits()
        order(w, "BUILD_HZ_SW_LAY_FIELD", xy[0], xy[1])
        say("  ordered anyway: alive %d, plot %s, units on plot %d -> %d, fieldLog last %s" % (alive(w), pS(*xy), n0,
            q.getNumUnits(), HzSunward.fieldLog[-1:]))
# the Sun plot (no veil yet)
S = ST["sun"][len(ST["sun"]) // 2]
pSun = P(S[0], S[1])


def imp(q):
    try:
        return int(q.isImpassable())
    except:
        return -9


rows = []
for sU in ("UNIT_HZ_SW_COLLECTOR_COHORT", "UNIT_HZ_SWARM_RIGGER", "UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", "UNIT_HZ_BELT_PROSPECTOR"):
    w = cohortAt(S[0], S[1], sU)
    rows.append("%s placed at %s" % (sU[8:], (w.getX(), w.getY())))
    w.kill(False, -1)
say("SUN unveiled %s: plot impassable %d; %s" % (S, imp(pSun), "; ".join(rows)))
# movement: one real step from a field onto berths / fields / other plots
X = ST["X"]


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
for sU in ("UNIT_HZ_SW_COLLECTOR_COHORT", "UNIT_HZ_BELT_PROSPECTOR", "UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", "UNIT_HZ_SWARM_RIGGER"):
    row = []
    for xy in nine(X[0], X[1]):
        if xy != X:
            row.append(step(sU, X, xy))
    mv.append("%s (moves %d) from field %s:\n  %s" % (sU[8:], GC.getUnitInfo(T(sU)).getMoves(), X, "\n  ".join(row)))
say("MOVE STEPS:\n" + "\n".join(mv))
# a city on berth B (founded after the berths): its plot, the place count, its nine watched from now on
B = ST["B"]
r = HzSunward._peek()
n0 = r["n"]
say("B before: %s canFound %d; n %d" % (pS(*B), pl.canFound(B[0], B[1]), n0))
pl.initCity(B[0], B[1])
say("B after initCity: %s; its nine %s" % (pS(*B), [pS(a, b) for a, b in nine(B[0], B[1])]))
watch("B9", nine(B[0], B[1]))
nb = len([i for i in r['ring'] if i in r['f'] or PI(i).getFeatureType() == FT('BERTH')])
say('places by the recount rule now (my count, record untouched): %d (record n %d)' % (nb, r['n']))
