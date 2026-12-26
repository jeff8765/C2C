# Round 10 "Strata": the catalogue's help dump of the INSTALLED round 10 (r10-bench, 2026-11-17).  Python 2.4, runs IN
# the game through the bench hook.  Same row format as round 9's firmament_dump.py / dump_r8.py, so a merge script of
# merge_dump_r9.py's shape can read it:
#   kind TAB Type TAB name TAB text        (text: the game's own help string, "\r" dropped, newlines written as \n)
#
#   python bench.py run r10_dump turns=2 timeout=1500 autorun=0 quickstart=1 WorldSize=WORLDSIZE_SMALL screenwidth=1600
#          screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded"
#          "ctl:scenario=<HZ>\bench\scenarios\strata_dump.py"     (+ the guarded mouse server for the hover pictures)
#
# Output: <bench>\out\r10_dump\help_dump_more_r10.tsv (the run's own out folder) with the kinds
#   improvement  CyGameTextMgr().getImprovementHelp(i, True) for every improvement the GAME reports isSecondaryLayer()
#                (the complementary types) and for the primaries whose round-10 lines matter: Vertical Farm, Farm, Mine,
#                Solar Fuel Array, Mercury Solar Array and every RETAG / RETUNE type of content\r10\CONTENT_R10.tsv
#   build        CvBuildInfo.getHelp() for every build whose getImprovement() is one of those improvements (this DLL
#                exposes no CyGameTextMgr build help to Python; the widget text of a build is made in the DLL only)
#   option       GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS: getDescription() as name, getHelp() as text
# The plot hover text (CvGameTextMgr::setPlotHelp) is NOT exposed to Python by this DLL: the scenario sets up the three
# stacked plots, logs their layers, and asks the guarded mouse server (engine\probe\run\mouseserver.py) to hover over
# each, with a picture (dump_hover_*.png) - the text is then only in the picture.
# Log lines: "CATALOG DUMP <kind>: n items, k with a raw TXT_KEY", "R10DUMP ..." and "CATALOG DUMP done".
import os
import time
from CvPythonExtensions import *

_GC = CyGlobalContext()
_TM = CyGameTextMgr()
PRIMARIES = ["IMPROVEMENT_VERTICAL_FARM", "IMPROVEMENT_FARM", "IMPROVEMENT_MINE", "IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY",
	"IMPROVEMENT_MERCURY_SOLAR_ARRAY"]
PT_CENTRE = (0.494, 0.433)
STACKS = [
	("mine_turbine_solar", "hills", "IMPROVEMENT_MINE", ["IMPROVEMENT_MODERN_WINDMILL", "IMPROVEMENT_HZ_TANDEM_SOLAR_PARK"]),
	("vfarm_solar", "land", "IMPROVEMENT_VERTICAL_FARM", ["IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK"]),
	("farm_shelterbelt", "land", "IMPROVEMENT_FARM", ["IMPROVEMENT_HZ_SHELTERBELT"]),
]
SITES = {}


def T(s):
	return _GC.getInfoTypeForString(s)


def nm(e):
	if e is None or e < 0:
		return "-"
	return _GC.getImprovementInfo(e).getType().replace("IMPROVEMENT_", "")


def esc(t):
	return t.replace(u"\r", u"").replace(u"\n", u"\\n")


def retagTypes():
	p = os.path.normpath(os.path.join(os.path.dirname(cfg["scenario"]), "..", "..", "content", "r10", "CONTENT_R10.tsv"))
	out = []
	try:
		for line in open(p, "r").readlines()[1:]:
			f = line.rstrip("\r\n").split("\t")
			if len(f) > 2 and (f[2].startswith("RETAG") or f[2].startswith("RETUNE")):
				out.append(f[0])
	except IOError:
		log("R10DUMP no %s" % p)
	return out


def write(f, kind, ty, name, txt, cnt):
	f.write((u"%s\t%s\t%s\t%s" % (kind, ty, name, esc(txt))).encode("utf-8") + "\n")
	cnt[0] += 1
	if txt.find(u"TXT_KEY") >= 0:
		cnt[1] += 1


def dumpRows():
	path = os.path.join(outdir, "help_dump_more_r10.tsv")
	f = open(path, "w")
	t0 = time.clock()
	# improvements: the game's own complementary list + the primaries
	comp = []
	for i in xrange(_GC.getNumImprovementInfos()):
		if _GC.getImprovementInfo(i).isSecondaryLayer():
			comp.append(i)
	prim = []
	missing = []
	for ty in PRIMARIES + retagTypes():
		i = T(ty)
		if i < 0:
			missing.append(ty)
		elif i not in comp and i not in prim:
			prim.append(i)
	cnt = [0, 0]
	for i in comp + prim:
		info = _GC.getImprovementInfo(i)
		write(f, "improvement", info.getType(), info.getDescription(), _TM.getImprovementHelp(i, True), cnt)
	log("CATALOG DUMP improvement: %d items (%d complementary from isSecondaryLayer, %d primaries), %d with a raw TXT_KEY; Types not in the game: %s"
		% (cnt[0], len(comp), len(prim), cnt[1], missing or "none"))
	# builds that make one of them
	want = {}
	for i in comp + prim:
		want[i] = 1
	cnt = [0, 0]
	for b in xrange(_GC.getNumBuildInfos()):
		info = _GC.getBuildInfo(b)
		if want.has_key(info.getImprovement()):
			write(f, "build", info.getType(), info.getDescription(), info.getHelp(), cnt)
	log("CATALOG DUMP build: %d items, %d with a raw TXT_KEY (CvBuildInfo.getHelp)" % (cnt[0], cnt[1]))
	# the game option
	cnt = [0, 0]
	o = T("GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS")
	if o >= 0:
		oi = _GC.getGameOptionInfo(o)
		write(f, "option", oi.getType(), oi.getDescription(), oi.getHelp(), cnt)
		log("CATALOG DUMP option: index %d, default %s, this game %s" % (o, oi.getDefault(), CyGame().isOption(o)))
	f.close()
	log("CATALOG DUMP done in %.1f s, file %s" % (time.clock() - t0, path))


def landNear(cx, cy, hills):
	MAP = _GC.getMap()
	taken = [SITES[k] for k in SITES.keys()]
	for r in (2, 3, 1):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if max(abs(dx), abs(dy)) != r:
					continue
				p = MAP.plot(cx + dx, cy + dy)
				if p.isNone() or p.isWater() or p.isPeak() or p.isCity() or (p.getX(), p.getY()) in taken:
					continue
				if p.getNumUnits() > 0:
					continue
				ok = 1
				for (x, y) in taken:
					if max(abs(x - p.getX()), abs(y - p.getY())) < 2:
						ok = 0
				if ok:
					return p
	return None


def setupStacks():
	pl = _GC.getPlayer(CyGame().getActivePlayer())
	c = pl.getCapitalCity()
	if c is None or c.isNone():
		# a quickstart game at turn 0 has no city yet (first run 2026-11-17 16:33: "no capital"): found one where the
		# first unit stands (the settler), as the picture scenario does
		for u in pl.units():
			pl.initCity(u.getX(), u.getY())
			break
		c = pl.getCapitalCity()
		log("R10DUMP no capital at the start - city founded by script: %s" % (c is not None and not c.isNone()))
	if c is None or c.isNone():
		log("R10DUMP no capital - no stacked plots")
		return
	for key, kind, prim, comps in STACKS:
		p = landNear(c.getX(), c.getY(), kind == "hills")
		if p is None:
			log("R10DUMP %s: no free plot" % key)
			continue
		SITES[key] = (p.getX(), p.getY())
		if p.getFeatureType() >= 0:
			p.setFeatureType(-1, -1)
		p.clearImprovements()
		if kind == "hills":
			p.setPlotType(PlotTypes.PLOT_HILLS, True, True)
		else:
			p.setPlotType(PlotTypes.PLOT_LAND, True, True)
		p.setOwner(pl.getID(), True, True)
		p.setImprovementType(T(prim))
		refs = []
		for ty in comps:
			refs.append("%s refusal %d" % (ty.replace("IMPROVEMENT_", ""), p.getPlacementRefusal(T(ty))))
			p.setImprovementType(T(ty))
		got = [p.getAdditionalImprovementType(k) for k in range(2)]
		log("R10DUMP plot %s (%d,%d): %s + [%s, %s] (%s)" % (key, p.getX(), p.getY(), nm(p.getImprovementType()), nm(got[0]), nm(got[1]), "; ".join(refs)))


def _mouseStep(kind, fx, fy, key):
	d = os.path.join(outdir, "mouse")
	if not MHOLD.has_key(key):
		if not os.path.isdir(d):
			os.makedirs(d)
		MSEQ[0] += 1
		base = os.path.join(d, "%03d" % MSEQ[0])
		f = open(base + ".tmp", "w")
		f.write("%s %.4f %.4f\n" % (kind, fx, fy))
		f.close()
		os.rename(base + ".tmp", base + ".req")
		MHOLD[key] = (time.clock() + 20.0, base + ".res")
	tEnd, res = MHOLD[key]
	if os.path.isfile(res):
		txt = open(res).read().strip()
		if txt:
			log("R10DUMP MOUSE %s %s: %s" % (key, kind, txt))
			return
	if time.clock() > tEnd:
		log("R10DUMP MOUSE %s: no answer within 20 s" % key)
		return
	_SQ.insert(0, ("call", (_mouseStep, (kind, fx, fy, key))))


MSEQ = [0]
MHOLD = {}


def onStart():
	try:
		GAME = CyGame()
		iP = GAME.getActivePlayer()
		GAME.setAIAutoPlay(iP, 1)		# popups of the setup are dropped
		dumpRows()
		setupStacks()
		GAME.setAIAutoPlay(iP, 0)
	except:
		fail("strata_dump")
		then_finish("strata_dump failed")
		return
	interface("show")
	wait(3)
	for key, kind, prim, comps in STACKS:
		if not SITES.has_key(key):
			continue
		x, y = SITES[key]
		look(x, y, 0.12)
		wait(3)
		do(_mouseStep, "move", 0.5, 0.95, "park_%s" % key)
		wait(1)
		do(_mouseStep, "move", PT_CENTRE[0], PT_CENTRE[1], "hover_%s" % key)
		wait(3)
		shot("dump_hover_%s" % key, differ=False)
	do(_mouseStep, "move", 0.5, 0.95, "park_end")
	then_finish("strata_dump done")
