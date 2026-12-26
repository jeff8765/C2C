# Review 16.1 (r16-rev-py, grow\REVIEW_161.md, R3): HzDeepTime._records() waits on a C2C_Sol map grown east whose Deep
# Time record HzGrowRemap has not converted - also a record WITHOUT the rules' header (the patch's own wait needs one).
# The blocks of the staged module are executed alone, as r16-py's test_dt.py does (N4). Python 2.4.
# Run: run_py24.ps1 -Script <this> -Dir <grow\staging\DT> -Out <out>.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

PY = HZ_DIR.replace('\\', '/') + '/Python/Contrib'
RESULTS = []


def check(name, ok, detail=""):
	RESULTS.append((name, bool(ok), str(detail)))

src = open(PY + '/HzDeepTime.py').read().replace('\r\n', '\n')
ns = {}
GEO = [(188, 164, False, False)]
SCRIPT = ["C2C_Sol"]
STORE = {}


class FakeMap:
	def getMapScriptName(self):
		return SCRIPT[0]


class FakeGC:
	def getMap(self):
		return FakeMap()

ns["GC"] = FakeGC()
ns["_geometry"] = lambda: GEO[0]
NOTES = []
ns["_note"] = lambda s: NOTES.append(s)
ns["_log"] = lambda s: NOTES.append("log " + s)


class _D:
	RECORD_MOD = "Horizons"
	RECORD_KEY = "deeptime"
ns["D"] = _D
sd = type(sys)("SdToolKit")
sd.sdGetGlobal = lambda m, k: STORE.get(k)
sys.modules["SdToolKit"] = sd
exec compile(src[src.index("def _hash(i):"):src.index("def _speedPercent():")], "HzDeepTime.py block", "exec") in ns
exec compile(src[src.index("def _records():"):src.index("def _store(rec):")], "HzDeepTime.py _records", "exec") in ns
check("D0 _gridWait sits in the _records block (r16-py's test_dt.py N4 cuts the module there)", "_gridWait" in ns)


def case(script, geo, rec, extra):
	SCRIPT[0] = script
	GEO[0] = geo
	ns["_gridMemo"][0] = None
	STORE.clear()
	STORE.update(extra)
	if rec is not None:
		STORE["deeptime"] = rec
	del NOTES[:]
	return ns["_records"]()

G188 = (188, 164, False, False)
r0 = {"v": 1, "ice": 1, "base": {"1:2": [3]}}
got = case("C2C_Sol", G188, r0, {"sunroom": {"st": "stopped"}})
check("D1 grown C2C_Sol map, a record without the rules' header, HzGrow stopped before the remap: None (waits), noted",
	got is None and len(NOTES) == 1 and NOTES[0].find("waiting") >= 0, (got, NOTES))
got = case("C2C_Sol", G188, r0, {"sunroom": {"st": "stopped"}, "growremap": {"done": {"deeptime": [5, 120]}}})
check("D2 ... the 'deeptime' remap flag set: the record", got is STORE["deeptime"], got)
got = case("C2C_Sol.py", G188, r0, {"sunroom": {"st": "new"}})
check("D3 a v5 game laid out by the map script (HzGrow 'new'): the record", got is STORE["deeptime"], got)
got = case("Pangaea", G188, r0, {})
check("D4 another script on a 188 x 164 grid: the record", got is STORE["deeptime"], got)
got = case("C2C_Sol", (164, 164, False, False), r0, {})
check("D5 the 164 x 164 map (never grown): the record, as before", got is STORE["deeptime"] and not NOTES, got)
got = case("C2C_Sol", G188, None, {})
check("D6 no Deep Time record on a grown map: {} as before (nothing to convert, nothing to wait for)", got == {}, got)
got = case("C2C_Sol", G188, {"v": 1, "hdr": "HzDT1H:W=164;H=164"}, {})
check("D7 a header narrower than the map, no HzGrow record: None (waits)", got is None, got)

nFail = len([x for x in RESULTS if not x[1]])
lines = ["%s  %s  %s" % ((x[1] and "ok  ") or "FAIL", x[0], (not x[1] and x[2]) or "") for x in RESULTS]
lines.append("%d checks, %d failed (python %s)" % (len(RESULTS), nFail, sys.version.split(" ")[0]))
f = open(HZ_OUT, "w")
f.write("\n".join(lines) + "\n")
f.close()
