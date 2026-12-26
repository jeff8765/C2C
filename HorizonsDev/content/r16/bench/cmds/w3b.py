# W3 part b: the second Cohort under control (groups, a control unit elsewhere, an idle Cohort / a Rigger / a working
# Cohort on the berth), unit getters, the Sun plot
ui = GC.getUnitInfo(T("UNIT_HZ_SW_COLLECTOR_COHORT"))
say("unit info getters: %s" % [n for n in dir(ui) if n.find("Terrain") >= 0 or n.find("mpass") >= 0 or n.find("AllTerrain") >= 0])
r = HzSunward._peek()
berths = []
for i in r["ring"]:
    x, y = HzSunward._xy(i)
    if P(x, y).getFeatureType() == FT("BERTH") and cheb((x, y), ST["A"]) >= 6 and (x, y) not in (ST["Y"], ST["B"]):
        berths.append((x, y))
V = berths[5]
W_ = berths[10]
K = berths[15]
say("V %s W %s K %s" % (pS(*V), pS(*W_), pS(*K)))
far = (ST["A"][0] + 3, ST["A"][1])
# case 1: an idle Cohort beside a working one on V; a control Cohort elsewhere
a = cohortAt(V[0], V[1])
b = cohortAt(V[0], V[1])
ctl = cohortAt(far[0], far[1])
say("case 1 before: a %d b %d ctl %d alive %s; groups a %d b %d (sizes %d %d); plot units %d" % (a.getID(), b.getID(),
    ctl.getID(), (alive(a), alive(b), alive(ctl)), a.getGroup().getID(), b.getGroup().getID(),
    a.getGroup().getNumUnits(), b.getGroup().getNumUnits(), P(V[0], V[1]).getNumUnits()))
order(a, "BUILD_HZ_SW_LAY_FIELD", V[0], V[1])
say("case 1 after a's order: %s; alive a %d b %d ctl %d; plot units %d" % (pS(*V), alive(a), alive(b), alive(ctl),
    P(V[0], V[1]).getNumUnits()))
# case 2: a Rigger (another unit type) idle on W while a Cohort lays the field
rg = cohortAt(W_[0], W_[1], "UNIT_HZ_SWARM_RIGGER")
c = cohortAt(W_[0], W_[1])
order(c, "BUILD_HZ_SW_LAY_FIELD", W_[0], W_[1])
say("case 2 (idle Rigger + Cohort) after the order: %s; alive cohort %d rigger %d" % (pS(*W_), alive(c), alive(rg)))
# case 3: two Cohorts in ONE group (the player selects both and orders the build)
d = cohortAt(K[0], K[1])
e = cohortAt(K[0], K[1])
e.joinGroup(d.getGroup())
say("case 3 group sizes %d / same group %d" % (d.getGroup().getNumUnits(), int(d.getGroup().getID() == e.getGroup().getID())))
order(d, "BUILD_HZ_SW_LAY_FIELD", K[0], K[1])
say("case 3 after the group order: %s; alive d %d e %d" % (pS(*K), alive(d), alive(e)))
say("fieldLog last %s; %s" % (HzSunward.fieldLog[-4:], recS()))
for k in (ctl, rg, b, e):
    try:
        if alive(k):
            k.kill(False, -1)
    except:
        pass
# the Sun plot: who may stand there now (no veil yet)
S = ST["sun"][len(ST["sun"]) // 2]
pSun = P(S[0], S[1])
def imp(q):
    try:
        return int(q.isImpassable())
    except:
        try:
            return int(q.isImpassable(0))
        except:
            return -9


rows = []
for sU in ("UNIT_HZ_SW_COLLECTOR_COHORT", "UNIT_HZ_SWARM_RIGGER", "UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", "UNIT_HZ_BELT_PROSPECTOR"):
    w = cohortAt(S[0], S[1], sU)
    rows.append("%s placed at %s (Sun %s), impassable for it %d" % (sU, (w.getX(), w.getY()), S,
        imp(pSun)))
    w.kill(False, -1)
say("SUN unveiled: plot impassable %d; %s" % (imp(pSun), "; ".join(rows)))
