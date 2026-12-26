# Scenario for the bench hook (Python 2.4): round 10 "Strata", step E1 - layer state of a loaded game, for the save
# tests (b) and (c) of R10\ENGINE_CORE1_BUILD.md section 7.  PREPARED, NOT RUN by its author.
# Run with bench\ab.py ... ctl:scenario=<this file> ctl:scn_mode=... "stop=^E1 DONE"; the hook predefines log, cfg,
# fail, finish, outdir.  Lines: "E1 OK ..." / "E1 FAIL ..." / "E1 ..." (information).
#   scn_mode=dump    (default) write plots_old.tsv (old API only: works under rebuilt7g too) and, if the DLL has the
#                    layer API, layers.tsv; log their md5; log the game option; then end.
#   scn_mode=write   rebuilt8 only: put test improvements into complementary places of scn_n owned plots (TEST /
#                    DEBUG writer CyPlot.changeImprovementInLayer, no rules), dump, save to scn_savefile, end.
#   scn_mode=read    rebuilt8 only: dump; with scn_ref=<layers.tsv of the write run> compare it byte for byte, and with
#                    scn_refold=<plots_old.tsv of the write run> the old-API file too.
#   scn_types        comma list of improvement Types for the places (default IMPROVEMENT_WATERMILL,
#                    IMPROVEMENT_ARCHEOLOGICAL_SITE); scn_n plots (default 12: the first half get one place, the rest two)
from CvPythonExtensions import *
import os
import md5
GC = CyGlobalContext()


def cfgInt(key, default):
	try:
		return int(cfg.get(key, default))
	except:
		return default


def wfile(name, lines):
	p = os.path.join(outdir, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def rfile(p):
	f = open(p, "r")
	t = f.read()
	f.close()
	return t


def hasLayerApi():
	return hasattr(CyPlot, "getNumAdditionalImprovements")


def optionState():
	try:
		e = GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS
	except:
		return "unknown to this DLL"
	if int(e) >= GC.getNumGameOptionInfos():
		return "index %d, not in the XML (%d options): reads OFF" % (int(e), GC.getNumGameOptionInfos())
	return "index %d = %d" % (int(e), int(CyGame().isOption(e)))


def dump(tag):
	m = GC.getMap()
	old = []
	rows = []
	api = hasLayerApi()
	nTeams = GC.getMAX_TEAMS()
	for i in range(m.numPlots()):
		p = m.plotByIndex(i)
		old.append("%d\t%d\t%d\t%d\t%d\t%d\t%d" % (p.getX(), p.getY(), p.getImprovementType(), p.getRouteType(), p.getOwner(), p.getBonusType(-1), p.getFeatureType()))
		if not api:
			continue
		mem = []
		for t in range(nTeams):
			a = p.getRevealedAdditionalImprovementType(0, t)
			b = p.getRevealedAdditionalImprovementType(1, t)
			if a != -1 or b != -1:
				mem.append("%d:%d/%d/%d" % (t, p.getRevealedPrimaryImprovementType(t), a, b))
		if p.getNumAdditionalImprovements() > 0 or mem:
			rows.append("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%s" % (p.getX(), p.getY(), p.getImprovementType(),
				p.getAdditionalImprovementType(0), p.getAdditionalImprovementType(1),
				p.getAdditionalImprovementUpgradeProgress(0), p.getAdditionalImprovementUpgradeProgress(1),
				p.getNumAdditionalImprovements(), p.getLandUseMarks(), p.getLandUseRefusals(), " ".join(mem)))
	po = wfile("plots_old.tsv", old)
	log("E1 %s PLOTS %d md5=%s (%s)" % (tag, len(old), md5.new("\n".join(old) + "\n").hexdigest(), po))
	if api:
		pl = wfile("layers.tsv", rows)
		log("E1 %s LAYERS rows=%d md5=%s (%s)" % (tag, len(rows), md5.new("\n".join(rows) + "\n").hexdigest(), pl))
		bad = 0
		for i in range(m.numPlots()):
			p = m.plotByIndex(i)
			if p.getNumAdditionalImprovements() == 0 and p.getAdditionalImprovementType(0) != -1:
				bad += 1
			if p.getAdditionalImprovementType(0) == -1 and p.getAdditionalImprovementType(1) != -1:
				bad += 1
		if bad:
			log("E1 FAIL %s packing: %d plots with a hole below an occupied place" % (tag, bad))
		else:
			log("E1 OK %s packing" % tag)
	else:
		log("E1 %s LAYERS (this DLL has no layer API)" % tag)
	log("E1 %s OPTION %s" % (tag, optionState()))


def place():
	types = [GC.getInfoTypeForString(s) for s in cfg.get("scn_types", "IMPROVEMENT_WATERMILL,IMPROVEMENT_ARCHEOLOGICAL_SITE").split(",") if s]
	types = [t for t in types if t >= 0]
	if len(types) < 2:
		log("E1 FAIL write: need two improvement Types in scn_types")
		return 0
	n = cfgInt("scn_n", 12)
	m = GC.getMap()
	done = 0
	for i in range(m.numPlots()):
		if done >= n:
			break
		p = m.plotByIndex(i)
		if p.isWater() or p.isCity() or p.getOwner() < 0 or p.isPeak():
			continue
		if p.getImprovementType() in types:
			continue
		want = 1
		if done >= n / 2:
			want = 2
		ok = 1
		for k in range(want):
			if not p.changeImprovementInLayer(1 + k, types[k]):
				ok = 0
		note = ""
		if not ok:
			note = " (REFUSED)"
		log("E1 placed (%d,%d) owner %d primary %d: %s -> %d places%s" % (p.getX(), p.getY(), p.getOwner(), p.getImprovementType(),
			",".join([GC.getImprovementInfo(types[k]).getType() for k in range(want)]), p.getNumAdditionalImprovements(), note))
		done += 1
	# one removal from the bottom of a full tile, so that the save holds a repacked slot
	for i in range(m.numPlots()):
		p = m.plotByIndex(i)
		if p.getNumAdditionalImprovements() == 2:
			first = p.getAdditionalImprovementType(0)
			p.removeAdditionalImprovementType(first)
			log("E1 removed %d from (%d,%d): now %d / %d" % (first, p.getX(), p.getY(), p.getAdditionalImprovementType(0), p.getAdditionalImprovementType(1)))
			break
	return done


def compare(name, ref):
	if not ref:
		return
	a = rfile(ref)
	b = rfile(os.path.join(outdir, name))
	if a == b:
		log("E1 OK roundtrip %s identical to %s" % (name, ref))
		return
	la = a.splitlines()
	lb = b.splitlines()
	for i in range(min(len(la), len(lb))):
		if la[i] != lb[i]:
			log("E1 FAIL roundtrip %s line %d: %s | %s" % (name, i + 1, la[i], lb[i]))
			return
	log("E1 FAIL roundtrip %s: %d against %d lines" % (name, len(la), len(lb)))


def onStart():
	mode = cfg.get("scn_mode", "dump")
	log("E1 START mode %s, layer API %s" % (mode, hasLayerApi() and "yes" or "no"))
	if mode == "write":
		if not hasLayerApi():
			log("E1 FAIL write needs a rebuilt8 DLL")
		else:
			log("E1 write: %d plots" % place())
			dump("WRITE")
			sp = cfg.get("scn_savefile")
			if sp:
				GC.getGame().saveGame(sp)
				log("E1 SAVED %s" % sp)
			else:
				log("E1 FAIL write: no scn_savefile")
	elif mode == "read":
		dump("READ")
		compare("layers.tsv", cfg.get("scn_ref"))
		compare("plots_old.tsv", cfg.get("scn_refold"))
	else:
		dump("DUMP")
	log("E1 DONE")
	finish("e1 " + mode)
