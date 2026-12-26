# Shared helpers of the round-8 "Crescendo" bench scenarios (Python 2.4).  execfile'd into a scenario's namespace,
# which already holds the hook's log / cfg / fail / finish / outdir (bench\scenarios\crescendo_*.py; the tests and their
# results are described in bench\CRESCENDO_TESTS.md).
# Every check prints ONE line: "R8 OK <test> ..." | "R8 FAIL <test> ..."; "R8 <test> ..." is information.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
R8 = {"ok": 0, "fail": 0, "per": {}}


def T(s):
	return GC.getInfoTypeForString(s)


def _count(test, key):
	r = R8["per"].setdefault(test, [0, 0])
	if key == "ok":
		r[0] += 1
	else:
		r[1] += 1
	R8[key] += 1


def ok(test, msg):
	_count(test, "ok")
	log("R8 OK %s %s" % (test, msg))


def bad(test, msg):
	_count(test, "fail")
	log("R8 FAIL %s %s" % (test, msg))


def note(test, msg):
	log("R8 %s %s" % (test, msg))


def check(test, cond, msg):
	if cond:
		ok(test, msg)
	else:
		bad(test, msg)
	return cond


def run(t, fn, *args):
	"""run one test (or one part); an exception is reported and the next test goes on"""
	try:
		return fn(*args)
	except:
		fail("R8 %s %s" % (t, getattr(fn, "__name__", "")))
		bad(t, "exception in %s (traceback above)" % getattr(fn, "__name__", ""))
	return None


def summary():
	parts = ["%s %d/%d" % (t, v[0], v[0] + v[1]) for t, v in sorted(R8["per"].items())]
	log("R8 per test (ok/all): %s" % ", ".join(parts))
	log("R8 SUMMARY ok=%d fail=%d" % (R8["ok"], R8["fail"]))


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def wfile(name, lines):
	p = os.path.join(outdir, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def cfgInt(key, default):
	try:
		return int(cfg.get(key, default))
	except:
		return int(default)


def pcPlayers():
	"""ids of the living players that are no NPC"""
	out = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and not pl.isNPC():
			out.append(i)
	return out


def civName(pl):
	try:
		return GC.getCivilizationInfo(pl.getCivilizationType()).getType().replace("CIVILIZATION_", "")
	except:
		return "?"


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE(%d)" % i
	return GC.getTechInfo(i).getType()


def cname(c):
	if c < 0 or c >= GC.getNumCivicInfos():
		return "NONE(%d)" % c
	return GC.getCivicInfo(c).getType()


def logsDir():
	try:
		import SystemPaths
		return os.path.join(SystemPaths.userDir, "Logs")
	except:
		fail("SystemPaths")
		return None


def liveLog(name):
	d = logsDir()
	if d is None:
		return None
	p = os.path.join(d, name)
	if not os.path.isfile(p):
		return None
	try:
		return open(p).read()
	except:
		return None


def pyErrCheck(test):
	txt = liveLog("PythonErr.log")
	if txt is None:
		note(test, "PythonErr.log of the running game cannot be read here - see the copy in the run's logs folder")
		return
	lines = [l for l in txt.replace("\r", "").split("\n") if l.strip()]
	check(test, not lines, "PythonErr.log of the running game is empty (%d lines) %s" % (len(lines), [l[:120] for l in lines[:6]]))


def keepAutoplay(iPlayer, n):
	"""a loaded save: the AI must stay at player 0's controls (the hook's autoplay is reset before player 0's next turn)"""
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, n)
