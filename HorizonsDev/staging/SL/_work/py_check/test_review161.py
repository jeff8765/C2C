# Review 16.1 (r16-rev-py, grow\REVIEW_161.md): HzGrow.py of batch SL under python 2.4, two parts.
#   Part 1: the painter's own test (grow\layout\py24\test_grow_py24.py, read only, its 65 checks) run against the STAGED
#           HzGrow.py / HzSolLayout.py instead of the copies in grow\layout (only its module path is changed in memory).
#   Part 2: the review's cases G1-G4 (HzGrow.py) on the same fake engine.
# Run: run_py24.ps1 -Script <this> -Dir <grow\staging\SL> -Out <out>. -Dir <grow\layout> runs the same cases against the
# painter's original copies (the review's cases G1-G4 must FAIL there: the mutant check of the review).
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

STAGE = HZ_DIR.replace('\\', '/')
PY = STAGE + '/Python/Contrib'
try:
	open(PY + '/HzGrow.py').close()
except IOError:
	PY = STAGE						# grow\layout: the modules sit in the folder itself
GROW = STAGE + '/../..'
if STAGE.endswith('/layout'):
	GROW = STAGE + '/..'
LAYOUT_TEST = GROW + '/layout/py24/test_grow_py24.py'

src = open(LAYOUT_TEST).read().replace('\r\n', '\n')
a = "LAYOUT = HZ_DIR\nsys.path.insert(0, LAYOUT)\n"
# no staging folder on sys.path: the painter's case 4 "missing" must not find the real HzGrowRemap there
b = "LAYOUT = LAYOUT_DIR\nsys.path.insert(0, LAYOUT_DIR + '/py24')\n"
cut = "# ------------------------------------------------------------------ the report"
if src.count(a) != 1 or src.count(cut) != 1:
	raise RuntimeError("the painter's test changed: %d / %d" % (src.count(a), src.count(cut)))
imp1 = "import HzSolLayout as L\nimport HzGrow as G\n"
if src.count(imp1) != 1:
	raise RuntimeError("the painter's test changed its imports")
# the modules are executed from their source (an import would leave .pyc files in the staging folder)
src = src.replace(a, b).replace(imp1, "L = LOADMOD('HzSolLayout')\nG = LOADMOD('HzGrow')\n").split(cut)[0]


def LOADMOD(name):
	path = PY + '/' + name + '.py'
	m = type(sys)(name)
	m.__file__ = path
	sys.modules[name] = m
	exec compile(open(path).read().replace('\r\n', '\n'), path, "exec") in m.__dict__
	return m

g = {"__name__": "__review__", "HZ_DIR": GROW + '/layout', "HZ_OUT": HZ_OUT, "LAYOUT_DIR": GROW + '/layout',
	"STAGE_PY": PY, "LOADMOD": LOADMOD}
exec compile(src, LAYOUT_TEST, "exec") in g
nPart1 = len(g["RESULTS"])

# ------------------------------------------------------------------ part 2: the review's cases
RESULTS = g["RESULTS"]
check = g["check"]
WORLD = g["WORLD"]
newWorld = g["newWorld"]
load = g["load"]
rec = g["rec"]
resetRemap = g["resetRemap"]
REMAP = g["REMAP"]
sdSetGlobal = g["sdSetGlobal"]
T = g["T"]
F = g["F"]
G = g["G"]
rm = g["rm"]
plan = g["plan"]
room = g["room"]
W = g["W"]
CyGlobalContext = g["CyGlobalContext"]
TerrainInfo = g["TerrainInfo"]
planIdx = {}
for t in plan:
	planIdx[t[0]] = t
rings = room.rings()
sunPlot = 70 * W + 169

check("R0 the module under test is the one asked for", G.__file__.replace('\\', '/').startswith(PY), G.__file__)

# G1: the refusal only before the painting began
newWorld()
resetRemap()
WORLD.units[sunPlot] = 1
load()
st1 = rec().get("st")
del WORLD.units[sunPlot]
ringPlot = [i for i in rings.keys() if i in planIdx][0]
sdSetGlobal("Horizons", "sunward", {"v": 1, "f": {ringPlot: [0, 200]}, "q": {}})	# a field laid on the NEW Sun's ring
WORLD.messages = []
load()
r = rec()
check("G1 a pending pass (a unit on a new-Sun plot) with fields on the NEW Sun at the next load: the pending plot is "
	"painted, state done - not 'refused', no refusal message",
	st1 == "pend" and r.get("st") == "done" and WORLD.ter[sunPlot] == T("TERRAIN_SUN") and
	[m for m in WORLD.messages if m.find("NOT laid out") >= 0] == [], (st1, r.get("st"), WORLD.messages))
sdSetGlobal("Horizons", "sunward", None)

# G2: afterPaint not ok keeps the pass open; the next load runs afterPaint again and closes it
AFTER = {"res": [("sunward", 0, True, ""), ("deeptime", 0, False, "test: not re-frozen")]}


def afterPaintR():
	REMAP["after"] += 1
	return AFTER["res"]

keep = rm.afterPaint
rm.afterPaint = afterPaintR
newWorld()
resetRemap()
load()
r = rec()
n0 = WORLD.nWrites
m0 = len(WORLD.messages)
check("G2 afterPaint with an entry not ok: state 'pend' with no plot pending, the copies kept, one message",
	r.get("st") == "pend" and r.get("pend") == [] and len(r.get("copy") or {}) == 98 and m0 == 1,
	(r.get("st"), r.get("pend"), m0))
AFTER["res"] = [("sunward", 0, True, ""), ("deeptime", 12, True, "")]
load()
r = rec()
check("G2 ... the next load: afterPaint again, nothing written, state done, no second message",
	r.get("st") == "done" and REMAP["after"] == 2 and WORLD.nWrites == n0 and len(WORLD.messages) == m0,
	(r.get("st"), REMAP["after"], WORLD.nWrites - n0, WORLD.messages))
AFTER["res"] = None
newWorld()
resetRemap()
load()
check("G2 an afterPaint that returns no list (an older HzGrowRemap) counts as ok: done", rec().get("st") == "done")
rm.afterPaint = keep

# G3: a retry leaves a plot that carries the swarm's feature since the first pass


def _numF(self):
	return len(WORLD.features)


def _infoF(self, f):
	return TerrainInfo(WORLD.features[f])

CyGlobalContext.getNumFeatureInfos = _numF
CyGlobalContext.getFeatureInfo = _infoF
newWorld()
WORLD.features = WORLD.features + ["FEATURE_HZ_SW_FILMS_A"]
iSw = len(WORLD.features) - 1
resetRemap()
WORLD.units[ringPlot] = 1
load()
st1 = rec().get("st")
del WORLD.units[ringPlot]
WORLD.feat[ringPlot] = iSw
w0 = WORLD.writes.get(ringPlot, 0)
load()
r = rec()
check("G3 a pending ring plot that carries a swarm field at the retry: left as it is (not written), state done, "
	"kept in the record", st1 == "pend" and WORLD.feat[ringPlot] == iSw and WORLD.writes.get(ringPlot, 0) == w0 and
	r.get("st") == "done" and ringPlot in (r.get("kept") or []), (st1, WORLD.feat[ringPlot], r.get("st"), r.get("kept")))
del CyGlobalContext.getNumFeatureInfos
del CyGlobalContext.getFeatureInfo

# G4: a copy waits while its source cannot be cleared - no body, natural wonder or resource twice
cal = 43 * W + 167
src = planIdx[cal][4]
badSrc = [t for t in plan if t[1] in ("venus", "mercury") and not t[4] in planIdx]
check("G4 every copy's source plot is itself a plan plot (the old disc it is cleared from)", badSrc == [], badSrc[:3])
newWorld()
resetRemap()
iCal = F("FEATURE_PLATY_HZ_NW_CALORIS")
WORLD.units[src] = 1					# a unit stands on the old Caloris
load()
r = rec()
nCal = len([i for i in range(W * 164) if WORLD.feat[i] == iCal])
check("G4 the source of Caloris under a unit: the copy and the source both pending, the copy not written, Caloris "
	"once on the map", r.get("st") == "pend" and cal in r.get("pend") and src in r.get("pend") and
	WORLD.writes.get(cal, 0) == 0 and nCal == 1, (r.get("st"), WORLD.writes.get(cal, 0), nCal))
del WORLD.units[src]
load()
r = rec()
nCal = len([i for i in range(W * 164) if WORLD.feat[i] == iCal])
check("G4 ... the unit gone: the next load copies it and clears the source - Caloris once, at (167, 43)",
	r.get("st") == "done" and WORLD.feat[cal] == iCal and WORLD.feat[src] == -1 and nCal == 1,
	(r.get("st"), WORLD.feat[cal], WORLD.feat[src], nCal))
newWorld()
resetRemap()
WORLD.units[cal] = 1					# the TARGET under a unit: the source is cleared at once, the copy follows
load()
r1 = rec()
del WORLD.units[cal]
load()
r = rec()
nCal = len([i for i in range(W * 164) if WORLD.feat[i] == iCal])
check("G4 the target under a unit: pending alone, the source cleared in the first pass, the copy from the record at the "
	"retry - Caloris once", r1.get("st") == "pend" and r1.get("pend") == [cal] and r.get("st") == "done" and
	WORLD.feat[cal] == iCal and nCal == 1, (r1.get("pend"), r.get("st"), nCal))

# ------------------------------------------------------------------ report
sys.stdout = g["REAL_OUT"]
nFail = len([x for x in RESULTS if not x[1]])
lines = ["%s  %s  %s" % ((x[1] and "ok  ") or "FAIL", x[0], (not x[1] and x[2]) or "") for x in RESULTS]
lines.append("part 1 (the painter's test on %s): %d checks; part 2 (review): %d checks" % (PY, nPart1, len(RESULTS) - nPart1))
lines.append("%d checks, %d failed" % (len(RESULTS), nFail))
f = open(HZ_OUT, "w")
f.write("python " + sys.version.split(" ")[0] + "\n" + "\n".join(lines) + "\n")
f.write("\n--- stderr (first 30 lines) ---\n" + "".join(g["ERR"].lines[:30]))
f.close()
print "\n".join(lines[-2:])
