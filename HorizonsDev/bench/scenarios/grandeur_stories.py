# Scenario for the bench hook (Python 2.4, tabs): round 11 "Grandeur" - BENCH_BRIEF_R11 B4, the 60 stories of batches
# EA EB EC (one costless choice each, iWeight -1, paced by LG's hzGrandeurStoryTurn).  r11-bench, 2026-11-28.
# Lines "R11 OK <test>" / "R11 FAIL <test>" / "R11 <test>".  New game, autorun=1 (player 0 is an AI: an event is applied
# at once, no popup; the popup itself is for a picture run).
#   S1  the pacer, called as the engine calls it, for every story on every game turn 1..96: True exactly when
#       turn % 48 == (8 x rank + 2) % 48 (HzGrandeurData.STORIES); no two stories of one era share a slot
#   S2  every story in the engine: its event as in the XML (one), popup text / news line / choice text resolve (no raw
#       key), the event picture is a file on disk, iWeight -1, bPickCity, PythonCanDo hzGrandeurStoryTurn
#   S3  every story fired by the engine's own code (CyPlayer.trigger) for player 0, technologies granted up to the
#       story's own (column order), the city made big enough (iMinPopulation) and given the terrain it asks for:
#       one turn OFF its slot nothing fires, ON its slot it fires; its one choice is applied once and what the XML
#       states is found in the city / the treasury (gold range, happiness, health, happy turns, free specialists);
#       no Python exception (HzGrandeur._errors, PythonErr.log)
# ctl keys: scn_lists (r11_lists.tsv for the techs' columns), scn_tests (S1,S2,S3)
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
MOD = os.path.dirname(os.path.dirname(os.path.dirname(_D)))
SY = {"tests": cfg.get("scn_tests", "S1,S2,S3").split(","), "rows": {}, "tord": [], "tpos": 0, "fired": 0}
BATCHES = ("EA", "EB", "EC")


class Holder:
	pass


def storyRows():
	"""[(trigger Type, batch, {fields})] of the T rows of EA EB EC in r11_lists.tsv (make_r11_lists.py, from the staged
	XML); SY["events"] = {event Type: fields} of their E rows"""
	path = cfg.get("scn_lists", os.path.join(_D, "r11_lists.tsv"))
	out = []
	evs = {}
	for line in open(path, "r").readlines():
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) < 3 or parts[2] not in BATCHES:
			continue
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		if parts[0] == "T":
			out.append((parts[1], parts[2], d))
		elif parts[0] == "E":
			evs[parts[1]] = d
	SY["events"] = evs
	return out


def L(d, k):
	return [x for x in d.get(k, "").split(",") if x]

def techX(ty):
	i = T(ty)
	if i < 0:
		return 999
	return GC.getTechInfo(i).getGridX()


def techOrder():
	o = []
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if not ti.isDisable() and ti.getType() != "TECH_DUMMY":
			o.append((ti.getGridX(), i))
	o.sort()
	SY["tord"] = o


def grantTo(iP, x):
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	o = SY["tord"]
	while SY["tpos"] < len(o) and o[SY["tpos"]][0] < x:
		i = o[SY["tpos"]][1]
		if not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
		SY["tpos"] += 1


def slotOf(ty):
	import HzGrandeur
	e = HzGrandeur.D.STORIES.get(ty)
	if e is None:
		return None
	return (8 * e[1] + 2) % 48


# ------------------------------------------------------------------------------------------------------------ S1
def s1():
	import CvRandomEventInterface
	import HzGrandeur
	fn = getattr(CvRandomEventInterface, "hzGrandeurStoryTurn", None)
	st = HzGrandeur.D.STORIES
	check("S1", fn is not None and len(st) == 60, "CvRandomEventInterface.hzGrandeurStoryTurn exists: %s; HzGrandeurData.STORIES: %d (want 60)" % (fn is not None, len(st)))
	if fn is None:
		return
	G = GC.getGame()
	t0 = G.getGameTurn()
	wrong = []
	nWrong = 0
	n = 0
	try:
		for t in xrange(1, 97):
			G.setGameTurn(t)
			for ty in st.keys():
				h = Holder()
				h.eTrigger = T(ty)
				r = fn((h,))
				n += 1
				exp = (t % 48) == slotOf(ty)
				if bool(r) != exp:
					nWrong += 1
					if len(wrong) < 8:
						wrong.append("%s turn %d: %s" % (ty, t, r))
	finally:
		G.setGameTurn(t0)
	byEraSlot = {}
	for ty in st.keys():
		k = (st[ty][0], slotOf(ty))
		byEraSlot.setdefault(k, []).append(ty)
	clash = [(k, v) for k, v in byEraSlot.items() if len(v) > 1]
	eras = {}
	for ty in st.keys():
		eras[st[ty][0]] = eras.get(st[ty][0], 0) + 1
	check("S1", nWrong == 0 and G.getGameTurn() == t0, "the pacer over turns 1..96 (%d calls): True exactly on each story's slot (wrong %d %s); game turn put back %d" % (n, nWrong, wrong, t0))
	check("S1", not clash, "no two stories of one era share a slot (clashes %s); stories per era %s" % (clash[:4], sorted(eras.items())))


# ------------------------------------------------------------------------------------------------------------ S2
def s2():
	tr = CyTranslator()
	bads = []
	n = 0
	for ty, b, d in SY["rows"]:
		i = T(ty)
		if i < 0:
			bads.append("%s not in the game" % ty)
			continue
		n += 1
		info = GC.getEventTriggerInfo(i)
		evs = L(d, "events")
		if len(evs) != 1:
			bads.append("%s: %d events in the XML" % (ty, len(evs)))
		e0 = info.getEvent(0)
		if e0 < 0 or GC.getEventInfo(e0).getType() != evs[0]:
			bads.append("%s: first event in the engine %s, XML %s" % (ty, e0 >= 0 and GC.getEventInfo(e0).getType(), evs[:1]))
		keys = []
		for k in ("text", "news"):
			keys.extend([x for x in L(d, k) if x.startswith("TXT_KEY")])
		ev = SY["events"].get(evs and evs[0] or "", {})
		if ev.get("desc"):
			keys.append(ev["desc"])
		if len(keys) < 3:
			bads.append("%s: %d text keys (want popup, news, choice)" % (ty, len(keys)))
		for k in keys:
			if not isText(tr.getText(k, ())):
				bads.append("%s: %s does not resolve" % (ty, k))
		art = d.get("art", "")
		if not art or not os.path.isfile(os.path.join(MOD, "Assets", art.replace("/", os.sep))):
			bads.append("%s: picture %s not on disk" % (ty, art))
		if d.get("weight") != "-1" or d.get("pick") != "1" or d.get("python") != "hzGrandeurStoryTurn":
			bads.append("%s: iWeight %s bPickCity %s PythonCanDo %s" % (ty, d.get("weight"), d.get("pick"), d.get("python")))
		if ev.get("other"):
			bads.append("%s: event tags the test does not measure: %s" % (ty, ev.get("other")))
		costs = [k for k in ("gold", "culture", "happy", "health") if ev.get(k, "0").startswith("-")]
		if costs:
			bads.append("%s: the one choice costs %s" % (ty, costs))
	check("S2", not bads and n == 60, "%d stories: one event each, popup / news / choice texts resolve, the picture is on disk, paced, costless %s" % (n, bads[:10]))


# ------------------------------------------------------------------------------------------------------------ S3
def homeCity():
	pl = GC.getPlayer(0)
	c = pl.getCapitalCity()
	if c is None or c.getID() < 0:
		p = cityPlot(startCities())
		c = newCity(pl, 0, p.getX(), p.getY(), 20, True)
	c.setPopulation(20)
	c.changeExtraHappiness(60)
	c.changeExtraHealth(60)
	pl.setGold(5000)
	SY["city"] = c.getID()
	return c


def snap(c, pl):
	s = {"gold": pl.getGold(), "happy": c.getExtraHappiness(), "health": c.getExtraHealth(), "timer": c.getHappinessTimer()}
	for k in xrange(GC.getNumSpecialistInfos()):
		s["sp%d" % k] = c.getFreeSpecialistCount(k)
	return s


def num(d, k):
	try:
		return int(d.get(k, "0"))
	except:
		return 0


def verify(ev, b, a):
	P = []
	S = []
	sc = 100
	if ev.get("speed") == "1":
		sc = GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent()
	g, rg = num(ev, "gold"), num(ev, "rgold")
	lo, hi = min(g * sc / 100, (g + rg) * sc / 100), max(g * sc / 100, (g + rg) * sc / 100)
	dg = a["gold"] - b["gold"]
	if not (lo <= dg <= hi):
		P.append("gold %+d, XML %d..%d" % (dg, lo, hi))
	elif dg:
		S.append("gold %+d" % dg)
	used = {"gold": 1}
	for label, key, want in (("happiness", "happy", [num(ev, "happy")]), ("health", "health", [num(ev, "health")]),
			("happy turns", "timer", [num(ev, "hturns"), num(ev, "hturns") * sc / 100])):
		used[key] = 1
		got = a[key] - b[key]
		if got not in want:
			P.append("%s %+d, XML %s" % (label, got, want))
		elif got:
			S.append("%s %+d" % (label, got))
	for s in L(ev, "spec"):
		sty, sn = s.split(":")
		si = T(sty)
		used["sp%d" % si] = 1
		got = a["sp%d" % si] - b["sp%d" % si]
		if got != int(sn):
			P.append("free %s %+d, XML %s" % (sty, got, sn))
		else:
			S.append("free %s %+d" % (sty.replace("SPECIALIST_", "").lower(), got))
	for key in b.keys():
		if not used.has_key(key) and a[key] != b[key]:
			P.append("%s also moved %+d" % (key, a[key] - b[key]))
	return P, S


def terrainFor(c, d):
	ts = L(d, "terr")
	if not ts:
		return ""
	need = num(d, "nplots") or 1
	t = T(ts[0])
	MAP = GC.getMap()
	n = 0
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if (dx or dy) and n < need:
				q = MAP.plot(c.getX() + dx, c.getY() + dy)
				if q is not None and not q.isCity():
					if q.getTerrainType() != t:
						q.setTerrainType(t, True, True)
					n += 1
	return "%d plots of %s" % (n, ts[0])


def fire(row):
	ty, b, d = row
	i = T(ty)
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	c = pl.getCity(SY["city"])
	techs = L(d, "and") + L(d, "tech")[:1]
	x = max([techX(t) for t in techs] or [0])
	grantTo(0, x)
	for t in techs:
		if T(t) >= 0 and not team.isHasTech(T(t)):
			team.setHasTech(T(t), True, 0, False, False)
	obs = L(d, "obs")
	known = [o for o in obs if T(o) >= 0 and team.isHasTech(T(o))]
	if known:
		bad("S3", "%s [%s]: an ObsoleteTech is known as soon as every column before its own technology (column %d) is: %s" % (ty, b, x, known))
		return
	if c.getPopulation() < num(d, "minpop"):
		c.setPopulation(num(d, "minpop"))
	prep = terrainFor(c, d)
	evs = L(d, "events")
	e = T(evs[0])
	slot = slotOf(ty)
	G = GC.getGame()
	t0 = G.getGameTurn()
	ev = SY["events"].get(evs[0], {})
	try:
		G.setGameTurn(48 + ((slot + 1) % 48))
		pl.resetEventOccured(e)
		pl.trigger(i)
		off = pl.getEventOccured(e) is not None
		G.setGameTurn(48 + slot)
		pl.resetEventOccured(e)
		b0 = snap(c, pl)
		pl.trigger(i)
		a0 = snap(c, pl)
		on = pl.getEventOccured(e) is not None
	finally:
		G.setGameTurn(t0)
	SY["fired"] += int(on)
	P, S = [], []
	if on:
		P, S = verify(ev, b0, a0)
	check("S3", on and not off and not P, "%s [%s] column %d slot %d%s: off the slot fired %s, on the slot fired %s; %s %s" % (
		ty.replace("EVENTTRIGGER_HZ_", ""), b, x, slot, prep and " (" + prep + ")" or "", off, on, ", ".join(S) or "nothing to measure", P))


def s3():
	homeCity()
	techOrder()
	order = []
	for row in SY["rows"]:
		techs = L(row[2], "and") + L(row[2], "tech")[:1]
		order.append((max([techX(t) for t in techs] or [0]), row[0], row))
	order.sort()
	t0 = time.clock()
	for x, ty, row in order:
		run("S3", fire, row)
	note("S3", "%d of %d stories fired on their slot in %.1f s" % (SY["fired"], len(order), time.clock() - t0))
	import HzGrandeur
	check("S3", HzGrandeur._errors == [], "HzGrandeur: no entry point failed during the story tests (%s)" % HzGrandeur._errors)


def onStart():
	try:
		SY["rows"] = storyRows()
		note("START", "%d story triggers, %d events read from the XML" % (len(SY["rows"]), len(SY["events"])))
	except:
		fail("grandeur_stories rows")
		finish("no rows")
		return
	if "S1" in SY["tests"]:
		run("S1", s1)
	if "S2" in SY["tests"]:
		run("S2", s2)
	if "S3" in SY["tests"]:
		run("S3", s3)
	run("LOG", pyErrCheck, "END")
	summary()
	log("R11 STORIES DONE")
	finish("grandeur_stories")
