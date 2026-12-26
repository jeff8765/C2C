# Review LG (r11-rev-lg, 2026-11-28): tests the author's proof (c) did not make. Reuses the fake engine of
# py_check/test_lg.py (its harness part is executed, not its checks) and runs UNCHANGED under the game's python24.dll
# and under Python 3:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\LG\_work\py_check\run_py24.ps1
#       -Script <HZ>\staging\LG\_work\review_tests_lg.py -Dir <HZ> -Out <result file>
#   python review_tests_lg.py <HZ> <result file> [pre]
# With "pre" (Python 3 only) the module and the wrappers are the author's versions kept in _work/pre_review, to show
# which checks FAIL before the review's fixes. Under Python 3 the generator checks (gen_lg.py) run too.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]
	HZ_PRE = len(sys.argv) > 3 and sys.argv[3] == "pre"
else:
	HZ_PRE = False


def _readText(path):
	f = open(path, 'rb')
	data = f.read()
	f.close()
	if not isinstance(data, str):
		data = data.decode('latin-1')
	return data.replace('\r\n', '\n')

_SRC = _readText(HZ_DIR + '/staging/LG/_work/py_check/test_lg.py')
_HEAD = _SRC[:_SRC.find("# ------------------------------------------------------------------ 1. Ages of Glory")]
_i = _SRC.find("\nclass Area:")
_HELP = _SRC[_i:_SRC.find("\n# --- round 7's set no longer holds")]
exec(compile(_HEAD, "test_lg.py (harness)", "exec"))
exec(compile(_HELP, "test_lg.py (map helpers)", "exec"))
del RESULTS[:]

WRAP_PATH = LG_DIR + "/Python/wrappers_LG.py"
if HZ_PRE:
	G = load("HzGrandeur", LG_DIR + "/_work/pre_review/HzGrandeur.py.pre-review")
	G._say = SAID.append
	WRAP_PATH = LG_DIR + "/_work/pre_review/wrappers_LG.py.pre-review"


class Collect:
	def __init__(self):
		self.lines = []

	def write(self, s):
		self.lines.append(s)


def placedOn(pred):
	out = []
	for pl in W.placements:
		if pred(W.map.plot(pl[0], pl[1])):
			out.append(pl)
	return out

# ------------------------------------------------------------------ R1 the story pacer fails SAFE
setupAges()
G.resetCaches()
TD.STORIES = {"EVENTTRIGGER_HZ_EA_E01_IN_TABLE": (1, 0)}
W.triggers = [Info("EVENTTRIGGER_HZ_EA_E01_IN_TABLE"), Info("EVENTTRIGGER_HZ_EB_E09_EVERY_BREATH")]
fires = [[], []]
for t in range(2000, 2048):
	W.game.turn = t
	for i in (0, 1):
		if G.storyTurn(args(0, i)):
			fires[i].append(t)
check("R1a a story in the table fires on its one slot per 48 turns", fires[0] == [2018], str(fires[0]))		# 2018 % 48 == 2: rank 0 -> slot 8 x 0 + 2
check("R1b a story that calls hzGrandeurStoryTurn but is NOT in the table (gen_lg dropped it: EB E09 'Every Breath' "
	"today) never fires - pre-review: True on every turn, i.e. on the first turn it can (%d of 48)" % len(fires[1]),
	fires[1] == [], str(fires[1][:3]))
check("R1c ... and its Type is logged once", len([e for e in G._errors if "EVERY_BREATH" in e]) == 1, str(G._errors))
d = Data()
check("R1d a failing pacer answers False (pre-review: True = every story of the era window at once)",
	G.storyTurn([d]) is False)
TD.STORIES = {}

# ------------------------------------------------------------------ R2 the wrappers: safe defaults AND a trace
ns = {}
exec(compile(_readText(WRAP_PATH), "wrappers_LG.py", "exec"), ns)
saved = sys.modules.get("HzGrandeur")
sys.modules["HzGrandeur"] = None			# "import HzGrandeur" fails (a module that does not load)
err = Collect()
oldErr = sys.stderr
sys.stderr = err
try:
	d = Data()
	d.ePlayer = 0
	d.eTrigger = 0
	r1 = ns["hzGrandeurStoryTurn"]([d])
	r2 = ns["hzGrandeurStoryTurn"]([d])
	r3 = ns["hzGrandeurPulse"]([d])
	r4 = ns["hzGrandeurCanAsk"]([d])
	r5 = ns["hzGrandeurAskHelp"]([0, d])
finally:
	sys.stderr = oldErr
	sys.modules["HzGrandeur"] = saved
check("R2a module missing: the story wrapper answers False (pre-review: True - every round-11 story unpaced)",
	r1 is False and r2 is False, str((r1, r2)))
check("R2b ... pulse False, canAsk False, help empty", r3 is False and r4 is False and r5 == u"")
txt = "".join(err.lines)
check("R2c ... and the failure leaves ONE trace per wrapper in PythonErr.log (pre-review: none at all)",
	txt.count("hzGrandeurStoryTurn") == 1 and txt.count("hzGrandeurPulse") == 1, repr(txt[:200]))

# ------------------------------------------------------------------ R3 C2C's AI autoplay is not "a game without a human"
setupMap()
runTurns(100, 6)							# the reading is done (both passes)
W.players[0].human = False					# AI autoplay: CvPlayer::setHumanDisabled(true) -> isHuman False
W.players[0].disabled = True
runTurns(106, 6)
st = STORE[("Horizons", "grandeur")]["pr"]
check("R3a autoplay for six turns: NO 'no human seat' answer (pre-review: ask = 2, the question skipped for good)",
	"ask" not in st, str(st.get("ask")))
check("R3b ... nothing placed before the human answered (pre-review: %d deposits)" % len(W.placements),
	not W.placements, str(W.placements[:2]))
check("R3c ... the human's guarantees stay open (pre-review: closed for good when the guarantee loop found no human)",
	not st.get("gall"), str(st.get("gall")))
W.players[0].human = True
W.players[0].disabled = False
G._waitTurn = -1
W.game.turn = 112
check("R3d autoplay over: the human is asked", G.canAsk(args(0)))

# ------------------------------------------------------------------ R4 round 10: a complementary improvement alone
Plot.hasAnyImprovement = lambda self: self.impr >= 0 or getattr(self, "layer", False)
setupMap()
nLayer = 0
for p in W.map.p:
	if not p.water and p.impr < 0 and p.city is None and p.x % 2 == 0:
		p.layer = True						# e.g. a watchtower or a wind turbine on a plot without a primary
		nLayer = nLayer + 1
runTurns(100, 6)
W.game.turn = 105
answerYes()
runTurns(106, 250)
bad = placedOn(lambda p: getattr(p, "layer", False))
check("R4 %d plots carry only a complementary improvement: no deposit on one of them (%d deposits; pre-review: %d on "
	"them)" % (nLayer, len(W.placements), len(bad)), W.placements and not bad, str(bad[:3]))
del Plot.hasAnyImprovement

# ------------------------------------------------------------------ R5 the guarantee keeps its ground after the uniform pool ran dry
found = None
for seed in range(1, 30):
	setupMap(seed=seed)
	W.bonuses[0].urange = 30				# X: own range 33 - after one copy per area every uniform draw fails spacing
	W.bonuses[0].randapp = 5000			# ... and a count of 50 that can never be reached: the pool runs dry
	TD.PROSPECT = (("BONUS_HZ_X", "human"),)
	G.resetCaches()
	runTurns(100, 3)
	W.game.turn = 102
	answerYes()
	runTurns(103, 80)
	st = STORE[("Horizons", "grandeur")]["pr"]
	had = 0
	for p in W.map.p:
		if p.bonus == 0 and p.owner == 0 and humanRadius((p.x, p.y)):
			had = 1
	if st["done"] == 1 and not had:
		found = seed
		break
if found is None:
	check("R5 (setup) a seed whose copies all lie outside the human's radius", False)
else:
	n = len(W.placements)
	W.teams[0].techs[3] = 1					# the reveal moment
	runTurns(183, 2)
	st = STORE[("Horizons", "grandeur")]["pr"]
	g = [e for e in G.prospectLog if e[4] == "guarantee"]
	check("R5 (seed %d) the uniform copies are done and every draw near them failed the spacing; at the reveal moment "
		"the human still gets his guarantee copy in his work radius (pre-review: the failed draws had emptied the "
		"ground, so the guarantee was settled with no copy)" % found, len(g) == 1 and humanRadius((g[0][2], g[0][3])) and
		len(W.placements) == n + 1, str((g, st.get("g"))))

# ------------------------------------------------------------------ R6 "not now" then a reload: no map reading
setupMap()
runTurns(100, 6)
W.game.turn = 105
G.doDecline(ev(1))
saved = deepcopy(STORE[("Horizons", "grandeur")])
G.resetCaches()
STORE[("Horizons", "grandeur")] = deepcopy(saved)
c0 = CALLS[0]
runTurns(106, 1)
st = STORE[("Horizons", "grandeur")]["pr"]
check("R6 declined, then a reload before the next pulse: settled at once, the map is NOT read again (%d engine calls; "
	"pre-review: a 14-turn reading of the whole map first)" % (CALLS[0] - c0), G._scan is None and st["done"] == 1 and
	st["gall"] == 1 and not W.placements)

# ------------------------------------------------------------------ R7 a team mate is not told "our golden age"
setupAges()
W.game.turn = 10
give(0, "BUILDING_CAP_A")
pulse(0)
m3 = msgsFor(3)
check("R7 the builder's team mate (no golden age of its own) gets the proclamation without 'A golden age of 8 turns "
	"begins' (pre-review: the builder's line)", len(m3) == 1 and m3[0][1].find("TXT_KEY_HZ_LG_AGE_GOLDEN") < 0 and
	W.players[3].ga == 0, str(m3))

# ------------------------------------------------------------------ R8 another game loaded at a LATER turn
setupMap()
runTurns(100, 6)
old = G._scan
G._waitTurn = -1
check("R8 (setup) the reading of game 1 is done and the question possible", old is not None and old["done"] and
	G.canAsk(args(0)))
STORE[("Horizons", "grandeur")] = deepcopy(STORE[("Horizons", "grandeur")])	# BugData unpickles a new record
for p in W.map.p:
	if p.impr < 0 and p.city is None and not p.water:
		p.impr = 1							# game 2: the same size, every land plot improved
W.game.turn = 300
pulse(0)
check("R8a the session's reading of game 1 is not used for game 2 (pre-review: it was - its plots, areas, ground)",
	G._scan is not old and not G._scan["done"])
check("R8b ... so the question waits for game 2's own reading (pre-review: asked on game 1's view)",
	not G.canAsk(args(0)))

# ------------------------------------------------------------------ R9 cost: many guarantees due in one turn
setupMap()
TD.PROSPECT = (("BONUS_HZ_X", "human"), ("BONUS_HZ_Y", "human"), ("BONUS_HZ_Z", "human"), ("BONUS_HZ_Q", "human"))
G.resetCaches()
W.teams[0].techs[3] = 1
k = 0
for x in range(5, 19, 3):
	for y in range(2, 24, 3):
		if W.map.plot(x, y).city is None:
			c = City(0, x, y, "Extra%d" % k)
			c.worked = {}
			W.players[0].cs.append(c)
			W.map.plot(x, y).city = c
			W.map.plot(x, y).impr = -1
			for dx in range(-2, 3):
				for dy in range(-2, 3):
					W.map.plot(x + dx, y + dy).owner = 0
			k = k + 1
runTurns(100, 6)
G._waitTurn = -1
W.game.turn = 105
check("R9 (setup) the question answered yes", answerYes())
for i, xy in ((0, (6, 3)), (1, (24, 22)), (2, (26, 25)), (8, (7, 6))):
	W.map.plot(xy[0], xy[1]).bonus = i		# each resource now stands in his radius (discovery): all settle at once
nRadius = len(G._workRadius(G._scan, W.players[0]))
c0 = CALLS[0]
W.game.turn = 106
pulse(0)
cost = CALLS[0] - c0
st = STORE[("Horizons", "grandeur")]["pr"]
check("R9 (cost measurement) %d cities, a work radius of %d plots, four guarantees settled in one turn: %d engine calls "
	"(bound 4 x radius + 3000; the radius is read ONCE per player and turn - pre-review read it again for every resource "
	"due, up to the whole radius each)" % (len(W.players[0].cs), nRadius, cost),
	cost <= 4 * nRadius + 3000 and len([x for x in st["g"] if x.startswith("0 ")]) >= 4, str(st["g"]))

# ------------------------------------------------------------------ R11 the question's gate (integration, DECISIONS_R11 21)
# the surveyors' question comes while AT LEAST ONE of WM's resources has no copy on the map (before: two thirds missing)
setupMap()
runTurns(100, 6)							# the reading is done (both passes)
G._waitTurn = -1
W.game.turn = 106
# the fake's map resources of the set: X Y Z W V U Q (indices 0-5 and 8; V stands at (12, 12) since setupMap)
for i, xy in ((0, (5, 5)), (1, (25, 5)), (2, (5, 27)), (3, (2, 2)), (5, (14, 14))):
	W.map.plot(xy[0], xy[1]).bonus = i
check("R11a six of the seven stand, only Q has no copy: the human is still asked (pre-integration: no question - two "
	"thirds had to be missing)", G.canAsk(args(0)))
W.map.plot(16, 16).bonus = 8
check("R11b all seven stand: no question", not G.canAsk(args(0)))

# ------------------------------------------------------------------ R10 the generator refuses (Python 3 only)


def genChecks():
	import os, shutil, io
	sys.dont_write_bytecode = True
	work = LG_DIR + "/_work"
	if work not in sys.path:
		sys.path.insert(0, work)
	import gen_lg as GL
	scratch = os.path.join(os.path.dirname(os.path.abspath(HZ_OUT)), "review_gen_lg")
	if os.path.isdir(scratch):
		shutil.rmtree(scratch)
	stg = os.path.join(scratch, "staging")
	os.makedirs(os.path.join(stg, "EA", "Modules", "Horizons"))
	f = open(os.path.join(stg, "EA", "stories_EA.tsv"), "w")
	f.write("trigger\tera\trank\tthread\ttech\nEVENTTRIGGER_HZ_EA_E01_A\t01\t0\tRW\tT\nEVENTTRIGGER_HZ_EA_E09_B\t09\t2\tRM\tT\n")
	f.close()
	L = ['<Civ4EventTriggerInfos xmlns="x-schema:C2C_CIV4EventSchema.xml"><EventTriggerInfos>']
	for t in ("EVENTTRIGGER_HZ_EA_E01_A", "EVENTTRIGGER_HZ_EA_E09_B", "EVENTTRIGGER_HZ_EA_E05_NO_ROW"):
		L.append('<EventTriggerInfo><Type>%s</Type><iWeight>-1</iWeight><PythonCanDo>hzGrandeurStoryTurn</PythonCanDo>'
			'</EventTriggerInfo>' % t)
	L.append('</EventTriggerInfos></Civ4EventTriggerInfos>')
	f = open(os.path.join(stg, "EA", "Modules", "Horizons", "Horizons_EA_CIV4EventTriggerInfos.xml"), "w")
	f.write("\n".join(L))
	f.close()
	os.makedirs(os.path.join(stg, "EB", "Modules", "Horizons"))
	f = open(os.path.join(stg, "EB", "Modules", "Horizons", "Horizons_EB_CIV4EventTriggerInfos.xml"), "w")
	f.write('<Civ4EventTriggerInfos><EventTriggerInfos><EventTriggerInfo><Type>EVENTTRIGGER_HZ_EB_E02_X</Type>'
		'<PythonCanDo>hzGrandeurStoryTurn</PythonCanDo></EventTriggerInfo></EventTriggerInfos></Civ4EventTriggerInfos>')
	f.close()
	keep = (GL.STAGING, GL.OUT_DATA, GL.OUT_TRIG, GL.OUT_EVT, GL.OUT_TXT, GL.OUT_LOG)
	GL.STAGING = stg
	GL.OUT_DATA = os.path.join(scratch, "out", "HzGrandeurData.py")
	GL.OUT_TRIG = os.path.join(scratch, "out", "trig.xml")
	GL.OUT_EVT = os.path.join(scratch, "out", "evt.xml")
	GL.OUT_TXT = os.path.join(scratch, "out", "txt.xml")
	GL.OUT_LOG = os.path.join(scratch, "gen_lg.log")
	del GL.REPORT[:]
	del GL.PROBLEMS[:]
	oldOut = sys.stdout
	sys.stdout = io.StringIO()
	try:
		rc = GL.main([])
	finally:
		sys.stdout = oldOut
		GL.STAGING, GL.OUT_DATA, GL.OUT_TRIG, GL.OUT_EVT, GL.OUT_TXT, GL.OUT_LOG = keep
	probs = list(GL.PROBLEMS)
	check("R10a gen_lg: a row with another batch's rank is a PROBLEM naming the row", [p for p in probs if
		"EVENTTRIGGER_HZ_EA_E09_B" in p and "rank 2" in p], str(probs))
	check("R10b gen_lg: a staged trigger that calls hzGrandeurStoryTurn but has no row is a PROBLEM naming it "
		"(pre-review: silently absent from the table)", [p for p in probs if "EVENTTRIGGER_HZ_EA_E05_NO_ROW" in p], str(probs))
	check("R10c gen_lg: a batch with hooked triggers but no stories TSV is a PROBLEM", [p for p in probs if
		"EVENTTRIGGER_HZ_EB_E02_X" in p], str(probs))
	check("R10d gen_lg REFUSES: exit 2, nothing written (pre-review: exit 1 but the table written without the rows)",
		rc == 2 and not os.path.exists(os.path.join(scratch, "out")), "rc %r" % rc)
	shutil.rmtree(scratch)

if sys.version_info[0] >= 3:
	if HZ_PRE:
		check("R10 (generator checks are run against the CURRENT gen_lg.py only)", True)
	else:
		genChecks()

nFail = len([r for r in RESULTS if not r[1]])
lines = ["interpreter: Python %s%s" % (sys.version.split()[0], (HZ_PRE and " - PRE-REVIEW module and wrappers") or "")]
for name, ok, detail in RESULTS:
	s = "PASS  "
	if not ok:
		s = "FAIL  "
	s = s + name
	if not ok and detail:
		s = s + "   [" + detail[:300] + "]"
	lines.append(s)
lines.append("RESULT: %d checks, %d failed" % (len(RESULTS), nFail))
out = open(HZ_OUT, "w")
out.write("\n".join(lines) + "\n")
out.close()
