# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C5 - the player's running game (a COPY of newest, turn
# 1887, map v3 = no Ice Age) with DT DM FD YA DX on the test stage, every seat on AI autoplay (player 0 re-set at its turn
# start) (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md). Without the stage the same scenario is the baseline
# (no DT: only the map digest and the turn lines).
#   at load (DT not active yet: it activates at the first event of the session): map digest (plot type + terrain of
#   every plot), DT record yes / no
#   every turn: plot type / terrain changes against the turn before - per changed plot: was it a city, did it carry an
#   improvement before, is it next to a city and turned water; DT's messages and pulse lines; the question
#   (HzDeepTime.canAsk returning True / answer calls counted, wrapped in memory)
#   ctl:scn_mode=living  the question is answered by whoever answers it (autoplay); at turn+3 ONE technology of column
#                        33 (L3's key; the save's leader is at 32) goes to player 0's team; when L3 has begun and its
#                        pulse is over (or L3 is past), ONE technology of column 38 (L4); the run ends ctl:scn_after
#                        turns after L4's pulse (or at ctl:scn_max turns)
#   ctl:scn_mode=still   at load DT's answer() is called with EVENT_HZ_DT_STILL before the question can come; the same
#                        grants; ctl:scn_max turns; every plot change is counted (must be 0)
#   ctl:scn_mode=base    no grants, ctl:scn_max turns (the baseline without the stage)
# Lines "R13S".
from CvPythonExtensions import *
GC = CyGlobalContext()
SV = {"t0": None, "snap": None, "asks": 0, "answers": 0, "msg": 0, "plog": 0, "g33": None, "g38": None, "l4end": None, "chg": 0,
	"bad": 0, "done": 0}
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]


def note(s):
	log("R13S " + s)


def DT():
	import HzDeepTime
	return HzDeepTime


def rec():
	try:
		import SdToolKit
		return SdToolKit.sdGetGlobal("Horizons", "deeptime")
	except:
		return None


def snapshot():
	M = GC.getMap()
	out = []
	h = 0
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		a = int(p.getPlotType())
		b = p.getTerrainType()
		out.append((a, b, p.getImprovementType(), p.isCity()))
		h = (h * 31 + a * 1000 + b) & 0x7FFFFFFF
	return out, h


def cityAt(M, W, x, y):
	q = M.plot(x, y)
	return q is not None and q.isCity()


def txt(t):
	try:
		if isinstance(t, unicode):
			return t.encode("ascii", "replace")
		return str(t)
	except:
		return repr(t)


def wrapQ():
	H = DT()
	oc = H.canAsk
	oa = H.answer

	def canAsk2(argsList):
		r = oc(argsList)
		if r:
			SV["asks"] += 1
			note("QUESTION canAsk True turn %d player %s (asked so far %d)" % (GC.getGame().getGameTurn(), argsList[0].ePlayer, SV["asks"]))
		return r

	def answer2(argsList):
		SV["answers"] += 1
		note("ANSWER call turn %d event %s" % (GC.getGame().getGameTurn(), GC.getEventInfo(int(argsList[0])).getType()))
		return oa(argsList)
	H.canAsk = canAsk2
	H.answer = answer2


def grantOne(col):
	t = GC.getTeam(GC.getPlayer(0).getTeam())
	for i in xrange(GC.getNumTechInfos()):
		if GC.getTechInfo(i).getGridX() == col and not t.isHasTech(i):
			t.setHasTech(i, True, 0, False, False)
			note("GRANT turn %d: ONE technology of column %d: %s" % (GC.getGame().getGameTurn(), col, GC.getTechInfo(i).getType()))
			return
	note("GRANT turn %d: column %d - P0's team has every technology of it" % (GC.getGame().getGameTurn(), col))


def onStart():
	G = GC.getGame()
	mode = cfg.get("scn_mode", "living")
	SV["t0"] = G.getGameTurn()
	SV["snap"], h = snapshot()
	r = rec()
	staged = 1
	try:
		import HzDeepTime
	except:
		staged = 0
	note("START mode %s turn %d: map digest at load %d; DT module %s; DT record at load %s" % (mode, SV["t0"], h, staged and "present" or "absent",
		r and ("v=%s ice=%s ans=%s" % (r.get("v"), r.get("ice"), r.get("ans"))) or "none"))
	SV["h0"] = h
	if staged:
		try:
			wrapQ()
		except:
			fail("R13S wrapQ")
		SV["msg"] = len(DT().msgLog)
		SV["plog"] = len(DT().pulseLog)
		if mode == "still":
			try:
				e = GC.getInfoTypeForString("EVENT_HZ_DT_STILL")
				DT().answer((e, None))
				r = rec()
				note("STILL answered at load: record ans %s" % (r and r.get("ans")))
			except:
				fail("R13S still")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def perTurn(iTurn):
	M = GC.getMap()
	W = M.getGridWidth()
	new, h = snapshot()
	old = SV["snap"]
	n = imp = city = wet = 0
	ex = []
	for i in xrange(len(new)):
		a = old[i]
		b = new[i]
		if a[0] == b[0] and a[1] == b[1]:
			continue
		n += 1
		x = i % W
		y = i // W
		bad = []
		if a[3] or b[3]:
			city += 1
			bad.append("CITY")
		if a[2] >= 0:
			imp += 1
			bad.append("IMPROVED(%s)" % GC.getImprovementInfo(a[2]).getType())
		if b[0] == 3 and a[0] != 3:
			for ex2, ey2 in RING:
				if cityAt(M, W, x + ex2, y + ey2):
					wet += 1
					bad.append("NEXT TO A CITY TURNED WATER")
					break
		if bad or len(ex) < 6:
			ex.append("(%d,%d) pt%d %s -> pt%d %s %s" % (x, y, a[0], GC.getTerrainInfo(a[1]).getType().replace("TERRAIN_", ""), b[0],
				GC.getTerrainInfo(b[1]).getType().replace("TERRAIN_", ""), " ".join(bad)))
	SV["snap"] = new
	SV["chg"] += n
	SV["bad"] += imp + city + wet
	r = rec()
	ps = "-"
	if r and r.get("pulse"):
		ps = "%s pos %s/%s" % (r["pulse"].get("id"), r["pulse"].get("pos"), r["pulse"].get("n"))
	if n or iTurn - SV["t0"] <= 2:
		note("TURN %d: %d plots changed (improved before %d, city %d, next to a city turned water %d)%s; ep %s ph %s q %s pulse %s lead %s ans %s; digest %d" % (iTurn, n, imp, city,
			wet, ex and (": " + " | ".join(ex[:12])) or "", r and r.get("ep"), r and r.get("ph"), r and r.get("q"), ps, r and r.get("lead"), r and r.get("ans"), h))
	if r and r.get("pulse") and cfg.get("scn_midsave") and not SV.get("midsaved"):
		Pu = r["pulse"]
		if Pu.get("pos", 0) * 2 >= max(1, Pu.get("n", 1)) and Pu.get("n", 0) > 4:
			SV["midsaved"] = 1
			try:
				GC.getGame().saveGame(cfg["scn_midsave"])
				note("MIDSAVE turn %d pulse %s pos %s/%s: %s" % (iTurn, Pu.get("id"), Pu.get("pos"), Pu.get("n"), cfg["scn_midsave"]))
			except:
				fail("R13S midsave")
	try:
		H = DT()
		for m in H.msgLog[SV["msg"]:]:
			note("MSG turn %d to P%d: %s" % (m[0], m[1], txt(m[2])))
		SV["msg"] = len(H.msgLog)
		for e in H.pulseLog[SV["plog"]:]:
			note("PULSE %s" % (e,))
		SV["plog"] = len(H.pulseLog)
	except:
		pass
	return r


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	try:
		r = perTurn(iTurn)
	except:
		fail("R13S perTurn")
		r = rec()
	mode = cfg.get("scn_mode", "living")
	k = iTurn - SV["t0"]
	if mode in ("living", "still") and r is not None:
		if SV["g33"] is None and k >= 3:
			grantOne(33)
			SV["g33"] = iTurn
		elif SV["g33"] is not None and SV["g38"] is None:
			hist = [e[1] for e in r.get("hist", [])]
			l3done = ("L3" in hist or "L3" in r.get("past", []) or r.get("ep") in ("L3", "L2")) and r.get("pulse") is None and not r.get("q")
			if (l3done and iTurn - SV["g33"] > 30) or (mode == "still" and iTurn - SV["g33"] >= 30):
				grantOne(38)
				SV["g38"] = iTurn
		elif SV["g38"] is not None and SV["l4end"] is None and iTurn - SV["g38"] > 3 and r.get("pulse") is None and not r.get("q"):
			SV["l4end"] = iTurn
			note("L4 OVER (or nothing scheduled) at turn %d: ep %s ph %s hist %s" % (iTurn, r.get("ep"), r.get("ph"), r.get("hist")))
	end = k >= int(cfg.get("scn_max", "200"))
	if SV["l4end"] is not None and iTurn - SV["l4end"] >= int(cfg.get("scn_after", "10")):
		end = True
	if end:
		note("END turn %d after %d turns: plots changed %d, of them bad (improved / city / city neighbour drowned) %d; question asked %d, answer calls %d; record ans %s ep %s ph %s" % (
			iTurn, k, SV["chg"], SV["bad"], SV["asks"], SV["answers"], r and r.get("ans"), r and r.get("ep"), r and r.get("ph")))
		SV["done"] = 1
		finish("R13S done")
