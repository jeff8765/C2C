# shotlib.py - pictures from inside the game for bench scenarios (Python 2.4, runs in the game).
#
# The hook (Assets\Python\Contrib\HorizonsBench.py) execfile()s this file into the namespace of every scenario, so a
# scenario can simply call the functions below.  It lives outside Assets\Python on purpose: the game reloads its
# Python when a file under Assets\Python changes, this one can be edited between runs without any risk.
#
# Everything is QUEUED: a scenario lists steps in onStart() (or later), and the queue is worked off on the game's
# own update event, one step at a time, without ever blocking the game thread:
#
#     look(x, y, zoom)          camera to a plot (and zoom)          interface("hide"|"show"|"hideall"|"minimap")
#     wait(seconds)             let the scene draw                   shot("name")  -> out\<run>\shots\name.png
#     pedia("building", "BUILDING_X") / pedia_close()                splash("BUILDING_X", city) / splash_close()
#     city_screen(city) / city_close()                                do(fn, arg, ...)   any call, in queue order
#     then_finish("reason")     end the run (DONE) when the queue gets there
#
# shot() writes a request file into the shots folder; bench.py (outside the game) grabs the game window, checks the
# picture (not uniform / not identical to the previous one) and answers with a result file.  The queue waits for the
# answer (at most SHOT_TIMEOUT seconds) and logs one line per picture:
#     SHOT <name> OK <stats>   |   SHOT <name> BAD <why>   |   SHOT <name> MISSED (no answer from bench.py)
import os as _os
import time as _time
from CvPythonExtensions import *

SHOT_SETTLE = 1.5       # seconds to wait before every picture (the engine draws a moved camera over several frames)
SHOT_TIMEOUT = 45.0     # seconds to wait for bench.py's answer (a failing picture tries every method: up to ~20 s)

_SQ = []
_SS = {"seq": 0, "wait": 0.0, "pending": None, "ok": 0, "bad": 0, "missed": 0, "names": {}}


def _shotsDir():
	d = _os.path.join(outdir, "shots")
	if not _os.path.isdir(d):
		_os.makedirs(d)
	return d


def _q(kind, *args):
	_SQ.append((kind, args))


# ----------------------------------------------------------------------------------------------------- queue steps
def wait(seconds):
	_q("wait", float(seconds))


def do(fn, *args):
	"""Queue any call; it runs when the queue reaches it (exceptions are logged as HOOKERROR, the queue goes on)."""
	_q("call", fn, args)


def shot(name, differ=True, settle=None):
	"""Queue a picture of the game window: out\\<run>\\shots\\<name>.png.  differ=False when the picture may look
	like the previous one (it is then not rejected for that)."""
	if settle is None:
		settle = SHOT_SETTLE
	if settle > 0:
		wait(settle)
	_q("shot", name, differ)


def note(text):
	_q("call", log, (text,))


def then_finish(reason="pictures done"):
	_q("finish", reason)


def look(x, y, zoom=None):
	do(lookNow, x, y, zoom)


def zoom(z):
	do(zoomNow, z)


def interface(mode):
	do(interfaceNow, mode)


def pedia(kind, typeName):
	do(pediaNow, kind, typeName)


def pedia_close():
	do(pediaCloseNow)


def splash(typeName, city=None, movieType=0):
	do(splashNow, typeName, city, movieType)


def splash_close():
	do(splashCloseNow)


def city_screen(city):
	do(cityNow, city)


def city_close():
	do(cityCloseNow)


# --------------------------------------------------------------------------------------------- immediate actions
def _T(s):
	return CyGlobalContext().getInfoTypeForString(s)


def lookNow(x, y, z=None):
	cam = CyCamera()
	plot = CyMap().plot(x, y)
	try:
		cam.JustLookAtPlot(plot)
	except:
		# 2026-11-13: JustLookAtPlot raised "unidentifiable C++ exception" in a run; JustLookAt takes the point
		log("SHOTCAM JustLookAtPlot failed - using JustLookAt(plot.getPoint())")
		cam.JustLookAt(plot.getPoint())
	if z is not None:
		cam.SetZoom(float(z))
	log("SHOTCAM look at (%d,%d) zoom %.3f" % (x, y, cam.GetZoom()))


def zoomNow(z):
	CyCamera().SetZoom(float(z))
	log("SHOTCAM zoom %.3f" % CyCamera().GetZoom())


_IFMODES = {"show": "INTERFACE_SHOW", "hide": "INTERFACE_HIDE", "hideall": "INTERFACE_HIDE_ALL",
	"minimap": "INTERFACE_MINIMAP_ONLY", "advanced": "INTERFACE_ADVANCED_START"}


def interfaceNow(mode):
	CyInterface().setShowInterface(getattr(InterfaceVisibility, _IFMODES[mode]))


_PEDIA = {"building": "pediaJumpToBuilding", "unit": "pediaJumpToUnit", "tech": "pediaJumpToTech",
	"feature": "pediaJumpToFeature", "terrain": "pediaJumpToTerrain", "improvement": "pediaJumpToImprovement",
	"bonus": "pediaJumpToBonus", "civic": "pediaJumpToCivic", "civ": "pediaJumpToCiv", "leader": "pediaJumpToLeader",
	"project": "pediaJumpToProject", "promotion": "pediaJumpToPromotion", "religion": "pediaJumpToReligion",
	"specialist": "pediaJumpToSpecialist", "corporation": "pediaJumpToCorporation", "route": "pediaJumpToRoute"}


def pediaNow(kind, typeName):
	import CvScreensInterface
	if kind == "concept":
		# concepts: typeName is the CONCEPT_ type; the new (C2C) concepts live in the NEW list
		i = _T(typeName)
		CvScreensInterface.pediaShowHistorical((CivilopediaPageTypes.CIVILOPEDIA_PAGE_CONCEPT_NEW, i))
	else:
		i = _T(typeName)
		if i < 0:
			log("SHOTERR pedia: unknown type %s" % typeName)
			return
		getattr(CvScreensInterface, _PEDIA[kind])((i,))
	log("SHOTUI pedia %s %s (%d)" % (kind, typeName, i))


def pediaCloseNow():
	import CvScreenEnums
	CyGInterfaceScreen("PediaMainScreen", CvScreenEnums.PEDIA).hideScreen()


def splashNow(typeName, city=None, movieType=0):
	import CvScreensInterface
	i = _T(typeName)
	iCity = -1
	if city is not None:
		iCity = city.getID()
	nomov = CyUserProfile().getGraphicOption(GraphicOptionTypes.GRAPHICOPTION_NO_MOVIES)
	CvScreensInterface.showWonderMovie((i, iCity, movieType))
	log("SHOTUI splash %s (%d) city %d; profile option 'no movies' = %s" % (typeName, i, iCity, nomov))


def splashCloseNow():
	import CvScreenEnums
	CyGInterfaceScreen("WonderMovieScreen", CvScreenEnums.WONDER_MOVIE_SCREEN).hideScreen()


def cityNow(city):
	CyInterface().selectCity(city, False)
	log("SHOTUI city screen %s: isCityScreenUp %s" % (city.getName(), CyInterface().isCityScreenUp()))


def cityCloseNow():
	CyInterface().clearSelectedCities()
	log("SHOTUI city screen closed: isCityScreenUp %s" % CyInterface().isCityScreenUp())


def revealAll(iTeam=None):
	"""Reveal the whole map to a team (default: the active player's) - terrain stays under the fog of war."""
	GC = CyGlobalContext()
	if iTeam is None:
		iTeam = GC.getPlayer(GC.getGame().getActivePlayer()).getTeam()
	CyMap().setRevealedPlots(iTeam, True, False)


# --------------------------------------------------------------------------------------------------- the scheduler
def _shotsBusy():
	return len(_SQ) > 0 or _SS["pending"] is not None


def _shotsUpdate():
	# time.clock(), not time.time(): the game often runs with the processor's floating point unit in single
	# precision (Direct3D sets it), and then time.time() moves in steps of 128 seconds - every wait ended at once and
	# a picture that bench.py answered after 1.5 s was logged as MISSED (round 7, runs r7p_city and r7p_splash: the
	# "clock check" lines).  time.clock() is the performance counter, seconds since its first call.
	now = _time.clock()
	if now < _SS["wait"]:
		return
	p = _SS["pending"]
	if p is not None:
		name, res, deadline = p
		if _os.path.isfile(res):
			try:
				txt = open(res).read().strip()
			except:
				return          # still being written
			if not txt:
				return
			_SS["pending"] = None
			if txt.startswith("OK"):
				_SS["ok"] += 1
			else:
				_SS["bad"] += 1
			log("SHOT %s %s" % (name, txt))
		elif now > deadline:
			_SS["pending"] = None
			_SS["missed"] += 1
			log("SHOT %s MISSED (no answer from bench.py within %.0f s)" % (name, SHOT_TIMEOUT))
		else:
			return
	if not _SQ:
		return
	kind, a = _SQ.pop(0)
	if kind == "wait":
		_SS["wait"] = now + a[0]
	elif kind == "call":
		try:
			a[0](*a[1])
		except:
			fail("shot queue call %s" % getattr(a[0], "__name__", a[0]))
	elif kind == "shot":
		name, differ = a
		n = _SS["names"].get(name, 0)
		_SS["names"][name] = n + 1
		if n:
			name = "%s_%d" % (name, n + 1)
		_SS["seq"] += 1
		d = _shotsDir()
		base = _os.path.join(d, "%03d_%s" % (_SS["seq"], name))
		f = open(base + ".tmp", "w")
		f.write("name=%s\ndiffer=%d\ntime=%.2f\n" % (name, int(bool(differ)), now))
		f.close()
		_os.rename(base + ".tmp", base + ".req")
		_SS["pending"] = (name, base + ".res", now + SHOT_TIMEOUT)
	elif kind == "finish":
		log("SHOTS ok=%d bad=%d missed=%d" % (_SS["ok"], _SS["bad"], _SS["missed"]))
		finish(a[0])
