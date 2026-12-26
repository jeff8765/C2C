# Review checks of batch LV (r15-rev-py, 2026-12-06): runs the fake engine of test_lv.py (its part before section A,
# executed here unchanged) and then the reviewer's own attempts to break HzVoyages.py. Same runner:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <LV>\_work\py_check\run_py24.ps1
#       -Script <LV>\_work\py_check\test_lv_review.py -Dir <LV> -Out <LV>\_work\py_check\out_review_py24.txt
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]
_f = open(HZ_DIR + '/_work/py_check/test_lv.py', 'rb')
_src = _f.read().replace('\r\n', '\n')
_f.close()
_cut = _src.index('# ================================================================== A.')
exec(compile(_src[:_cut], 'test_lv.py (fake engine)', 'exec'))
ORIG_RESULT_FILE = HZ_OUT

# Book registry with the real HzHistory semantics (HzHistory.py 2367-2369)
hh.FACT_SOURCES = []


def _regFacts(fn):
	if fn not in hh.FACT_SOURCES:
		hh.FACT_SOURCES.append(fn)
hh.registerFacts = _regFacts


class EM2:
	def __init__(self):
		self.h = []

	def addEventHandler(self, ev, fn):
		self.h.append(ev)


def stOf(iPlayer, sKey):
	return rec()["p"][iPlayer]["ships"][sKey]

# ---------------------------------------------------------------- R1 a part without "tech" (wrong record)
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
c1 = addCity(1, pop=60, capital=True)
addCity(2, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 6
W.teams[1].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}
run(1)
del rec()["p"][1]["tech"]				# a hand-damaged part: no "tech" key (the validator accepts it)
for t in range(2, 40):
	run(t)
check("R1 a part without 'tech' (accepted by the validator): the rivals' step still works, no error",
	HV.launchLog == [(19, 1, "LALANDE_21185")] and not errs(), (HV.launchLog, errs()))

# ---------------------------------------------------------------- R2 unknown star key and missing optional keys
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
STORE[(D.RECORD_MOD, D.RECORD_KEY)] = {"v": 1, "t0": 1, "old": [], "p": {0: {"civ": "CIVILIZATION_A",
	"ships": {"VEGA": {"L": 1, "T": 5, "D": 1, "st": 0}}}}}
for t in range(2, 45):
	run(t)								# VEGA at Normal: daughter-world word 1 + 5 + 35 + 1 = 42
r = rec()
check("R2 an entry for a star this game does not have, a record without 'gone' / 'tm' / 'due': kept, never shown, "
	"no error", "bad" not in r and r["p"][0]["ships"]["VEGA"]["st"] == 4 and not HV.ledger(0) and not errs(),
	(r, errs()))

# ---------------------------------------------------------------- R3 one star's hall in two teams' cities
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.teams[0].met = {1: 1}
W.teams[1].met = {0: 1}
giveHall(0, "ALPHA_CENTAURI", 1)
W.players[1].capital.b[HALL("ALPHA_CENTAURI")] = W.yearOf(1)		# the same star's hall in a second team's city
run(2)
del W.msgs[:]
for t in range(3, 30):
	run(t)
n0 = len(msgsOf(0, "TXT_KEY_HZ_LV_NEWS_OWN_1"))
n1 = len(msgsOf(1, "TXT_KEY_HZ_LV_NEWS_OWN_1"))
check("R3 two teams hold a hall of the same star (WorldBuilder): ONE ledger entry (the first finder's), one own "
	"message, the other team gets the world line only", 1 not in [k for k in rec()["p"].keys()
	if rec()["p"][k]["ships"]] and n0 == 1 and n1 == 0 and msgsOf(1, "TXT_KEY_HZ_LV_NEWS_WORLD_1") and not errs(),
	(n0, n1, errs()))

# ---------------------------------------------------------------- R4 a reused slot whose new civilization never pulses
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.players[0].human = True
W.teams[0].met = {1: 1}
giveHall(1, "ALPHA_CENTAURI", 1)		# L 1, T 25, D 1: landfall news 27
run(2)
W.players[1].civ = 8					# a new civilization in slot 1, without Generation Ships: no pulse of its own
W.players[1].capital.b = {}
del W.msgs[:]
for t in range(3, 31):
	run(t, players=[0, 2])
r = rec()
rows = HV.ledger(1)
check("R4 a reused slot whose new civilization never pulses: the orphan step retires the old part ('gone', orphan), "
	"its landfall is world news to those who met it, the new civilization's team gets no Word of Landfall from it, "
	"its tab does not call it 'own'", 1 not in r["p"] and r["gone"] and r["gone"][0]["ships"]["ALPHA_CENTAURI"]["o"]
	and r["gone"][0]["ships"]["ALPHA_CENTAURI"]["st"] == 1 and msgsOf(0, "TXT_KEY_HZ_LV_NEWS_WORLD_1") and
	HV._ruleLandfall(1, W.players[1], 1, W.teams[1], 0) is False and rows and rows[0]["rel"] != "own" and
	HV._teamShips(r, 1) == 0 and not errs(), (r, rows, errs()))

# ---------------------------------------------------------------- R5 capital lost, no other city
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "LALANDE_21185", 1)		# L 1: landfall news 22
run(2)
W.players[0].cityList = []
W.players[0].capital = None			# alive (units left), no city at all
del W.bcalls[:]
for t in range(3, 23):
	run(t)
paid = [x for x in W.research if x[3] == 0]
check("R5 word of landfall while the owner has no city: the message comes, the burst is paid, no marker anywhere, "
	"no error", msgsOf(0, "TXT_KEY_HZ_LV_NEWS_OWN_1") and paid and not [x for x in W.bcalls if x[0] == 0] and
	stOf(0, "LALANDE_21185")["st"] == 1 and not errs(), (W.bcalls, paid, errs()))
cN = addCity(0, capital=True, name="Refounded")
run(24)								# (24 + 0) % 4 == 0: keep turn
check("R6 ... a new capital later: the keep step gives the stage's marker there", cN.hasBuilding(MK("LALANDE_21185", 1)))

# ---------------------------------------------------------------- R7 an AI vassal of a human (a team of its own)
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, pop=10000, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 7
for row in D.SHIPS:
	W.teams[1].techs[T(row[5])] = 1
others = ["BARNARDS_STAR", "EPSILON_ERIDANI", "ROSS_128", "TAU_CETI", "TEEGARDENS_STAR", "GLIESE_1061"]
for k in others:
	W.created[U(k)] = 1					# 6 stars free; the human (no hall) needs 4
worst = 99
for t in range(1, 120):
	run(t)
	m = HV.freeStars() - HV.humanNeed()
	if m < worst:
		worst = m
check("R7 an AI vassal of a human is a team of its own (the module asks nothing about vassals): it launches under the "
	"reserve rule - 2 ships, 4 stars stay for the human", len(HV.launchLog) == 2 and HV.freeStars() == 4 and worst >= 0,
	(HV.launchLog, worst))

# ---------------------------------------------------------------- R8 a human and an AI on one team
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
addCity(1, pop=10000, capital=True)
addCity(2, capital=True)
W.players[0].human = True
W.players[1].team = 0
W.players[1].gold = 10 ** 7
for row in D.SHIPS:
	W.teams[0].techs[T(row[5])] = 1
giveHall(0, "ALPHA_CENTAURI", 1)		# landfall news 27
for t in range(2, 40):
	run(t)
check("R8 a human and an AI on one team: the AI never launches; the team's Word of Landfall (asked for either "
	"player) is true from the human ship's word (27)", not HV.launchLog and
	HV._ruleLandfall(1, W.players[1], 0, W.teams[0], 0) is True and not [x for x in W.bcalls if x[0] == 1],
	(HV.launchLog, W.bcalls))

# ---------------------------------------------------------------- R9 the reserve rule with two human teams
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
addCity(2, pop=10000, capital=True)
W.players[0].human = True
W.players[1].human = True
W.players[2].gold = 10 ** 7
for row in D.SHIPS:
	W.teams[2].techs[T(row[5])] = 1
for k in others + ["LUYTENS_STAR"]:
	W.created[U(k)] = 1					# 5 stars free; each human team needs 4 (together 8)
for t in range(1, 120):
	run(t)
check("R9 two human teams each needing 4, 5 stars free: the AI takes ONE (4 left: each team alone could still reach "
	"four, together they cannot) - DECISIONS 4.1 read literally (max, not sum); coordinator to confirm",
	len(HV.launchLog) == 1 and HV.freeStars() == 4, HV.launchLog)

# ---------------------------------------------------------------- R10 speed percent 10 and 1000
SPEEDS.append(('P10', 10))
SPEEDS.append(('P1000', 1000))
ok10 = HV.travelTurns(250, 10) == 3 and HV.delayTurns(437, 10) == 1 and HV.stageOffsets(10) == [0, 2, 4, 6] and \
	HV._feastTurns(10) == 2 and HV._scaled(D.AI_LAG, 10) == 1 and HV._scaled(D.AI_GAP, 10) == 1
ok1000 = HV.travelTurns(250, 1000) == 250 and HV.delayTurns(437, 1000) == 5 and \
	HV.stageOffsets(1000) == [0, 80, 200, 350] and HV._feastTurns(1000) == 200 and HV.delayTurns(4070, 1000) == 41
fresh()
reset(nPlayers=2, speed=9)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "ALPHA_CENTAURI", 1)		# speed 10: T 3, D 1, S 0/2/4/6 -> news 5, 7, 9, 11
got = []
for t in range(2, 14):
	run(t)
for x in HV.newsLog:
	got.append((x[0], x[3]))
check("R10 speed percent 10 and 1000: T, D, stage offsets, feast, AI lag and gap keep their minimums; at 10 percent "
	"a ship's four words come on turns 5, 7, 9, 11", ok10 and ok1000 and got == [(5, 1), (7, 2), (9, 3), (11, 4)] and
	not errs(), (ok10, ok1000, got))

# ---------------------------------------------------------------- R11 removed and installed again: the Fleet promise
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.players[0].human = True
run(5)									# active, nobody owns The Fleet Is Away
W.players[1].capital.b[B(D.FLEET_AWAY)] = 1		# team 1 reaches it on turn 10 while round 15 is removed
fresh()									# installed again; next pulse turn 21
run(21)
W.players[2].capital.b[B(D.FLEET_AWAY)] = 1		# team 2 reaches it while round 15 is installed
run(22)
run(23)
del ORIG_CALLS[:]
r1 = HV._ruleLandfall(1, W.players[1], 1, W.teams[1], B(D.FLEET_AWAY))
r2 = HV._ruleLandfall(2, W.players[2], 2, W.teams[2], B(D.FLEET_AWAY))
check("R11 a team that came to own The Fleet Is Away while round 15 was removed keeps round 8's timer (it joins "
	"'old' at the first pulse after the gap); a team that reaches it while installed does not",
	rec()["old"] == [1] and r1 == "orig" and r2 is False and not errs(), (rec()["old"], r1, r2))

# ---------------------------------------------------------------- R12 the module loaded twice: one Book source
fresh()
HV.HzVoyages(EM2())
fresh()									# a Python reload: a second copy, its class built again
HV.HzVoyages(EM2())
names = [fn for fn in hh.FACT_SOURCES if getattr(fn, "__name__", "") == "voyagesFacts"]
check("R12 the module loaded twice and its class built twice: ONE Book source in HzHistory's registry (the newest), "
	"the hook holds the newest rule", len(names) == 1 and names[0] is HV.voyagesFacts and
	sys.modules["HzCrescendo"]._RULES["landfall"] is HV._ruleLandfall and not errs(), (len(names), errs()))

# ---------------------------------------------------------------- R13 HzCrescendo and HzHistory absent
sys.modules["HzCrescendo"] = None
sys.modules["HzHistory"] = None
fresh()
reset(nPlayers=2, speed=2)
sys.modules["HzCrescendo"] = None
addCity(0, capital=True)
addCity(1, capital=True)
HV.HzVoyages(EM2())
giveHall(0, "LALANDE_21185", 1)
for t in range(2, 24):
	run(t)
check("R13 HzCrescendo and HzHistory absent: the class builds, the ledger runs (landfall on 22), NOTHING is logged",
	stOf(0, "LALANDE_21185")["st"] == 1 and not errs() and HV._ORIG[0] is None, errs())
sys.modules["HzHistory"] = hh

# ---------------------------------------------------------------- R14 every marker already present / markers missing
fresh()
reset(nPlayers=2, speed=2)
cap = addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "LALANDE_21185", 1)
run(2)
other = addCity(0, name="Other")
for n in range(1, 5):
	cap.b[MK("LALANDE_21185", n)] = 1
	other.b[MK("LALANDE_21185", n)] = 1
run(22)
held = [n for n in range(1, 5) if W.players[0].getBuildingCount(MK("LALANDE_21185", n))]
check("R14 every marker of the star already standing in two cities when the landfall word comes: afterwards only "
	"S1, only in the capital", held == [1] and cap.hasBuilding(MK("LALANDE_21185", 1)) and
	W.players[0].getBuildingCount(MK("LALANDE_21185", 1)) == 1 and not errs(), (held, errs()))
fresh()
reset(nPlayers=2, speed=2)
for n in range(1, 5):
	W.buildingInfos[MK("TAU_CETI", n)] = Info("BUILDING_LEFT_OUT_%d" % n)		# batch LK not installed for this star
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "TAU_CETI", 1)				# L 1, T 40, D 2: news 43
run(2)
del W.bcalls[:]
for t in range(3, 44):
	run(t)
check("R15 the star's markers missing from the game: the word still comes (button: the hall), no building call, "
	"no error", msgsOf(0, "TXT_KEY_HZ_LV_NEWS_OWN_1") and not W.bcalls and not errs(), (W.bcalls, errs()))

# ---------------------------------------------------------------- R16 turn 0
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
giveHall(0, "ALPHA_CENTAURI", 0)
giveHall(2, "LALANDE_21185", 0)
run(0)
e0 = stOf(0, "ALPHA_CENTAURI")
W.players[2].alive = False
run(1)
check("R16 turn 0: activation t0 0, launch turn 0; an owner gone on turn 1 is an orphan ('o' truthy); no error",
	rec()["t0"] == 0 and e0["L"] == 0 and stOf(2, "LALANDE_21185").get("o") == 1 and not errs(), (rec(), errs()))

# ---------------------------------------------------------------- R17 an engine failure mid-stage keeps the bursts
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "ALPHA_CENTAURI", 1)		# landfall news 1 + 25 + 1 = 27
giveHall(0, "LALANDE_21185", 6)			# landfall news 6 + 20 + 1 = 27
run(7)
for t in range(8, 27):
	run(t)
RAISE["changeHappinessTimer"] = RuntimeError
run(27)
del RAISE["changeHappinessTimer"]
paid = [x[2] for x in W.research if x[3] == 0]
check("R17 the feast call fails on a turn two ships make landfall: both stages handled, both bursts paid "
	"(2 x 10,000), the failure logged once", stOf(0, "ALPHA_CENTAURI")["st"] == 1 and
	stOf(0, "LALANDE_21185")["st"] == 1 and paid == [20000] and errs() == ["stage marker / feast"], (paid, errs()))
RAISE["changeResearchProgress"] = RuntimeError
pr = {"due": 100}
try:
	HV._pay(pr, 0, W.players[0], 0)
except:
	pass
del RAISE["changeResearchProgress"]
check("R18 a failed research payment keeps the research owed", pr["due"] == 100, pr)

# ---------------------------------------------------------------- R19 a rival launch whose effects fail half-way
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
addCity(1, pop=60, capital=True)
addCity(2, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 6
W.teams[1].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}
RAISE["changeCulture"] = RuntimeError
for t in range(1, 22):
	run(t)
del RAISE["changeCulture"]
kills = [x for x in W.kills if x[1] == 1]
check("R19 a rival launch whose culture call fails: the ledger entry is written, the ship is still consumed, the "
	"failure logged once, nothing escapes the pulse", rec()["p"][1]["ships"].get("LALANDE_21185", {}).get("ai") == 1
	and kills == [(U("LALANDE_21185"), 1, True, -1)] and errs() == ["rivals: the launch's effects"], (kills, errs()))

# ---------------------------------------------------------------- R20 an owner destroyed and revived (same civilization)
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.teams[0].met = {1: 1}
giveHall(1, "ALPHA_CENTAURI", 1)		# landfall news 27
run(2)
W.players[1].alive = False
run(5)
W.players[1].alive = True				# revived in its slot as the same civilization
del W.bcalls[:]
for t in range(6, 30):
	run(t)
e = stOf(1, "ALPHA_CENTAURI")
check("R20 an owner destroyed and revived as the same civilization: its orphan ship still reaches landfall (world "
	"news), no marker for it", e.get("o") == 5 and e["st"] == 1 and msgsOf(0, "TXT_KEY_HZ_LV_NEWS_WORLD_1") and
	not [x for x in W.bcalls if x[0] == 1] and not errs(), (e, errs()))

# ---------------------------------------------------------------- R21 world news for an owner without a team id
del W.msgs[:]
HV._worldNews(1, -1, u"x")
check("R21 world news for a part without a team id: replay line only, no isHasMet(-1)", not W.msgs and not errs(),
	errs())

# ---------------------------------------------------------------- R24 a star whose ship a human is building
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, pop=60, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 6
W.teams[1].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}		# Lalande 21185 is the only star the AI could take
W.teams[0].making = {U("LALANDE_21185"): 1}					# ... and the human has its seedship in production
for t in range(1, 60):
	run(t)
l1 = list(HV.launchLog)
W.teams[0].making = {}
for t in range(60, 80):
	run(t)
check("R24 an AI never takes a star whose ship a human team is building (no launch in 60 turns); once the human "
	"drops it, the AI may (launch on its next cadence turn)", not l1 and [x[2] for x in HV.launchLog] ==
	["LALANDE_21185"] and not errs(), (l1, HV.launchLog, errs()))

# ---------------------------------------------------------------- R22 / R23 cost: 40 player slots, 18 civilizations


def slots(n):
	def getMAX(self):
		CALLS[0] = CALLS[0] + 1
		return n

	def getPlayer(self, i):
		CALLS[0] = CALLS[0] + 1
		if i < 0 or i >= n:
			raise IndexError("player %d" % i)
		return W.players[i]

	def getTeam(self, i):
		CALLS[0] = CALLS[0] + 1
		if i < 0 or i >= n:
			raise IndexError("team %d" % i)
		return W.teams[i]
	GCClass.getMAX_PC_PLAYERS = getMAX
	GCClass.getPlayer = getPlayer
	GCClass.getTeam = getTeam


def world40(nAlive):
	reset(nPlayers=8, speed=2)
	for i in range(8, 40):
		W.teams.append(Team(i))
		W.players.append(Player(i, i, i % 8))
	for i in range(40):
		W.players[i].civ = i % 8
		W.players[i].alive = i < nAlive
		if i < nAlive:
			addCity(i, pop=10000, capital=True)
			for k in range(5):
				addCity(i)
			W.players[i].gold = 10 ** 8
			for row in D.SHIPS:
				W.teams[i].techs[T(row[5])] = 1
			for j in range(nAlive):
				if j != i:
					W.teams[i].met[j] = 1
	W.players[0].human = True


def run40(t):
	W.turn = t
	for i in range(40):
		if W.players[i].alive:
			HV.pulse((TD(i),))


def costTurns(t0, n):
	worst = 0
	tot = 0
	for t in range(t0, t0 + n):
		c = CALLS[0]
		run40(t)
		d = CALLS[0] - c
		tot += d
		if d > worst:
			worst = d
	return worst, tot // n

slots(40)
fresh()
world40(18)
k = 0
for row in D.SHIPS:
	giveHall(1 + k % 17, row[0], 1)			# all twelve stars launched by AIs
	k += 1
run40(2)
run40(3)
wA, mA = costTurns(4, 8)
fresh()
world40(18)
k = 0
for row in D.SHIPS[:8]:
	giveHall(1 + k % 17, row[0], 1)			# 8 launched, 4 free, the human has none: the reserve blocks every AI
	k += 1
for t in range(2, 24):
	run40(t)								# past AI_LAG: every AI on its launch turn now runs the whole test
wB, mB = costTurns(24, 8)
check("R22 cost, 40 slots / 18 civilizations / all twelve ships in ledgers: worst turn %d engine calls, mean %d" % (wA,
	mA), wA < 1500 and not errs(), errs())
check("R23 cost, the heaviest rivals' case (4 stars free, the reserve blocks 17 AIs with every technology, gold and "
	"citizens): worst turn %d engine calls, mean %d" % (wB, mB), wB < 2500 and not HV.launchLog and not errs(),
	(HV.launchLog, errs()))

# ------------------------------------------------------------------ result
lines = []
nFail = 0
for name, ok, detail in RESULTS:
	if ok:
		lines.append("PASS  " + name)
	else:
		nFail = nFail + 1
		lines.append("FAIL  " + name + "   [" + detail[:600] + "]")
lines.append("interpreter: Python %s" % sys.version.split()[0])
lines.append("RESULT: %d checks, %d failed" % (len(RESULTS), nFail))
out = open(ORIG_RESULT_FILE, "w")
out.write("\n".join(lines) + "\n")
out.write("\n--- stderr of the module (first 40 lines) ---\n" + "".join(ERR.lines[:40]))
out.close()
