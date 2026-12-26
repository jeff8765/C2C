# Review 16.1 (r16-rev-py, grow\REVIEW_161.md): HzGrowRemap.py of batch SL under python 2.4.
# Runs r16-py's own test grow\py\_work\py_check\test_rm.py (read only, its 81 checks) with two changes made in memory:
# its fake plot gets getImprovementType() (the review's rule-11 fix R1 asks the plot for it; every real CyPlot has it),
# and its fixture is read from where it lies (it looked next to the output). Then the review's cases R1.
# Run: run_py24.ps1 -Script <this> -Dir <grow\staging\SL> -Out <out>.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

STAGE = HZ_DIR.replace('\\', '/')
PYCHECK = STAGE + '/../../py/_work/py_check'
TEST = PYCHECK + '/test_rm.py'
src = open(TEST).read().replace('\r\n', '\n')
REPS = [
	("	def isNone(self):\n		return False\n\n	def setFeatureType(self, f, v):\n		self.feat = f\n",
	 "	def isNone(self):\n		return False\n\n	def setFeatureType(self, f, v):\n		self.feat = f\n\n"
	 "	def getImprovementType(self):\n		return getattr(self, 'impr', -1)\n"),
	('F = load("fixture_records", HERE + "/fixture_records.py")',
	 'F = load("fixture_records", PYCHECK + "/fixture_records.py")'),
]
for a, b in REPS:
	if src.count(a) != 1:
		raise RuntimeError("test_rm.py changed: %r found %d times" % (a[:40], src.count(a)))
	src = src.replace(a, b)
cut = "# ------------------------------------------------------------------ report"
if src.count(cut) != 1:
	raise RuntimeError("test_rm.py changed: no report section")
src = src.split(cut)[0]
g = {"__name__": "__review__", "HZ_DIR": STAGE, "HZ_OUT": HZ_OUT, "PYCHECK": PYCHECK}
exec compile(src, TEST, "exec") in g
RESULTS = g["RESULTS"]
check = g["check"]
nPart1 = len(RESULTS)
M = g["M"]


class P:
	def __init__(self, x, y, owner=-1, impr=-1, units=0, city=False):
		self.x = x
		self.y = y
		self.owner = owner
		self.impr = impr
		self.units = units
		self.city = city

	def isCity(self):
		return self.city

	def getOwner(self):
		return self.owner

	def getImprovementType(self):
		return self.impr

	def getNumUnits(self):
		return self.units

	def getX(self):
		return self.x

	def getY(self):
		return self.y

	def isNone(self):
		return False


class Mp:
	def __init__(self, cities):
		self.cities = cities

	def plot(self, x, y):
		return P(x, y, city=(x, y) in self.cities)

m0 = Mp([])
check("R1 rule 11 in HzGrowRemap._freeForUs: a free plot is free", M._freeForUs(m0, P(5, 5)))
check("R1 ... an improved plot is NOT free (the review's fix)", not M._freeForUs(m0, P(5, 5, impr=3)))
check("R1 ... owned, a unit, a city, beside a city: not free", not M._freeForUs(m0, P(5, 5, owner=0)) and
	not M._freeForUs(m0, P(5, 5, units=1)) and not M._freeForUs(m0, P(5, 5, city=True)) and
	not M._freeForUs(Mp([(6, 6)]), P(5, 5)))

# R2: a store that fails half-way through the list leaves no converted record without its flag
fresh = g["fresh"]
STORE = g["STORE"]
sdMod = sys.modules["SdToolKit"]
realSet = sdMod.sdSetGlobal
FAILSET = {"key": "sunward"}


def failingSet(mod, key, value):
	if key == FAILSET["key"]:
		raise RuntimeError("fake failure storing " + key)
	realSet(mod, key, value)

fresh()
OW = g["OW"]
OH = g["OH"]
NW = g["NW"]
ww0 = g["deepcopy"](STORE["worldwright"])
sdMod.sdSetGlobal = failingSet
res = M.remapAll(OW, OH, NW)
sdMod.sdSetGlobal = realSet
own = STORE.get("growremap") or {}
done = own.get("done") or {}
check("R2 the store of 'sunward' fails: remapAll reports it, and every record stored before it has its flag stored too",
	[r for r in res if not r[2]] != [] and "deeptime" in done and "worldwright" in done and not "sunward" in done,
	(res, done.keys()))
ww1 = g["deepcopy"](STORE["worldwright"])
res2 = M.remapAll(OW, OH, NW)
check("R2 ... the next load converts only 'sunward': Earthworks' record is not converted a second time",
	g["allOk"](res2) and STORE["worldwright"] == ww1 and ww1 != ww0 and "sunward" in STORE["growremap"]["done"],
	res2)

sys.stdout = sys.__stdout__
sys.stderr = sys.__stderr__
nOk = len([x for x in RESULTS if x[1]])
lines = []
for name, ok, detail in RESULTS:
	if ok:
		lines.append("ok   " + name)
	else:
		lines.append("FAIL " + name + " :: " + detail[:600])
lines.append("")
lines.append("part 1 (test_rm.py): %d checks; part 2 (review): %d checks" % (nPart1, len(RESULTS) - nPart1))
lines.append("%d of %d checks passed" % (nOk, len(RESULTS)))
f = open(HZ_OUT, "w")
f.write("\n".join(lines) + "\n")
f.write("\n--- module stderr (last 10 lines) ---\n" + "\n".join("".join(g["ERR"].lines).split("\n")[-10:]))
f.close()
