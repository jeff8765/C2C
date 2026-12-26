# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C2+ on a COPY of a C0 Ice Age save (Giant C2C_Sol, Snail,
# 18 civs, turn 3; DT DM FD YA DX on the test stage) (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md).
#   decision 30 (a city keeps its land road): a small Holocene island joined to the mainland by shelf is found with DT's
#     own reading (final land area at T5 < CITY_AREA_FLOOR, live land area larger); a city of player 0 is founded on it
#     (initCity); then the thaw is driven T1..T5 (every technology of the key column given to player 0's team when the
#     previous state is over, as C3); checks: the "land road" message once, rec["road"], the city's land area at the
#     end (>= 40), no plot next to any city drowned, no Shelf Plain left, keptLeft 0
#   review M2 / decision 31 (units never hold land): a worker of player 0 and a barbarian on two neighbouring shelf plots
#     that drown in T1, a barbarian stack of 3 beside the worker, a unit of player 0 on the shelf plot farthest from any
#     final land; the test units' moves are used up at their owners' turn begin (they stay put); every DT _evacuate call
#     is logged (units before / after); per turn: the test units (alive, plot), any plot where units of two teams at war
#     stand together, drownings next to a city
# C3+ (same run): DT's record size (cPickle protocol 2 / 0) at the start, at the mid save and after T5; ctl:scn_midsave = a
# save in the middle of T2's pulse (pos >= n/2); at T5's end every plot's (plot type, terrain) is written to
# ctl:scn_snapfile and its digest logged. ctl:scn_mode=resume (a reload of the mid save): the drive goes on from the
# record's state the same way (test units not held: their hold ends with T1), same end lines - parity of the two ends.
# ctl:scn_save at T5's end. Lines "R13P".
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"stage": 0, "idx": 0, "cols": [6, 9, 12, 15, 18], "ids": ["T1", "T2", "T3", "T4", "T5"], "city": None, "test": [],
	"pt": None, "msg": 0, "plog": 0, "viol": 0, "drowned": 0, "risen": 0, "t5": None, "barb": None, "evac": 0}
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]


def note(s):
	log("R13P " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def DT():
	import HzDeepTime
	return HzDeepTime


def rec():
	import SdToolKit
	return SdToolKit.sdGetGlobal("Horizons", "deeptime")


def P(x, y):
	m = GC.getMap()
	if x < 0 or y < 0 or x >= m.getGridWidth() or y >= m.getGridHeight():
		return None
	return m.plot(x, y)


def tn(t):
	if t < 0:
		return "-"
	return GC.getTerrainInfo(t).getType().replace("TERRAIN_", "")


def txt(t):
	try:
		if isinstance(t, unicode):
			return t.encode("ascii", "replace")
		return str(t)
	except:
		return repr(t)


def cityPlots():
	out = {}
	M = GC.getMap()
	W = M.getGridWidth()
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for c in pl.cities():
			out[c.getY() * W + c.getX()] = 1
	return out


def snap():
	M = GC.getMap()
	return [int(M.plotByIndex(i).getPlotType()) for i in xrange(M.numPlots())]


def shelfCount():
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	n = 0
	for i in xrange(M.numPlots()):
		if M.plotByIndex(i).getTerrainType() == iS:
			n += 1
	return n


def barbPlayer():
	try:
		return GC.getBARBARIAN_PLAYER()
	except:
		pass
	iB = T("CIVILIZATION_BARBARIAN")
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and pl.getCivilizationType() == iB:
			return i
	return None


def atWar(a, b):
	ta = GC.getPlayer(a).getTeam()
	tb = GC.getPlayer(b).getTeam()
	return ta != tb and GC.getTeam(ta).isAtWar(tb)


def hostileShared():
	M = GC.getMap()
	out = []
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		n = p.getNumUnits()
		if n < 2:
			continue
		owners = {}
		for k in xrange(n):
			owners[p.getUnit(k).getOwner()] = 1
		ow = owners.keys()
		if len(ow) < 2:
			continue
		for a in ow:
			for b in ow:
				if a < b and atWar(a, b):
					out.append("(%d,%d) P%d+P%d" % (p.getX(), p.getY(), a, b))
	return out


def wrapEvac():
	H = DT()
	orig = H._evacuate

	def evacLogged(r, p, i, toWater):
		before = []
		for k in xrange(p.getNumUnits()):
			u = p.getUnit(k)
			before.append((u.getOwner(), u.getID(), GC.getUnitInfo(u.getUnitType()).getType().replace("UNIT_", "")))
		res = orig(r, p, i, toWater)
		if before:
			after = []
			for o, uid, ty in before:
				u = GC.getPlayer(o).getUnit(uid)
				if u is None or u.isDead():
					after.append("P%d %s %d GONE" % (o, ty, uid))
				else:
					d = max(abs(u.getX() - p.getX()), abs(u.getY() - p.getY()))
					after.append("P%d %s %d -> (%d,%d) dist %d" % (o, ty, uid, u.getX(), u.getY(), d))
			note("EVACUATE turn %d plot (%d,%d) toWater %s: returned %s; %s" % (GC.getGame().getGameTurn(), p.getX(), p.getY(), toWater, res, "; ".join(after)))
		SV["evac"] += 1
		return res
	H._evacuate = evacLogged


def unitType(names):
	for n in names:
		k = T(n)
		if k >= 0:
			return k, n
	return -1, None


def findIsland(r, H):
	SF = H._world(r, H._dialsOf(r, "T5"))
	zone = H._ctx["zone"]
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	cities = cityPlots()
	W = M.getGridWidth()
	memo = {}
	seen = {}
	cands = []
	for j in xrange(M.numPlots()):
		if not zone[j] or j in seen:
			continue
		p = M.plotByIndex(j)
		if p.isWater() or p.isPeak() or p.getTerrainType() == iS:
			continue
		if not H._finalLand(r, SF, j, memo):
			continue
		comp = H._finalArea(r, SF, j, memo, 40)
		for q in comp:
			seen[q] = 1
		if len(comp) >= 40 or len(comp) < SV.get("minIsland", 4):
			continue
		live = p.area().getNumTiles()
		if live <= 40:
			continue
		# a plot of the island to found on: not shelf, not peak, no city within 3
		best = None
		for q in comp:
			pq = M.plotByIndex(q)
			if pq.isWater() or pq.isPeak() or pq.getTerrainType() == iS or pq.isCity():
				continue
			x, y = pq.getX(), pq.getY()
			near = 0
			for c in cities.keys():
				if max(abs(c % W - x), abs(c // W - y)) <= 3:
					near = 1
					break
			if not near:
				best = pq
				break
		if best is not None:
			cands.append((len(comp), live, best.getX(), best.getY()))
	note("ISLANDS (final land area < 40 at T5, live land area > 40, foundable plot): %d: %s" % (len(cands), " ".join(["size %d live %d (%d,%d)" % c for c in cands[:15]])))
	return cands


def makeIsland(r, H):
	# no small Holocene island joined by shelf on this map: make one IN DT's RECORD (said in the paper): a 3 x 3 block of
	# dry stored shelf plots at least 3 plots from any Holocene land loses its stored (water) baseline, so the rules
	# read it as land that stays; its Shelf Plain becomes PLAINS (what decision 27's net does with a shelf plot without a
	# stored baseline); the shelf around it still drowns -> a 9-plot final island joined to the mainland today
	M = GC.getMap()
	W = M.getGridWidth()
	base = r.get("base", {})
	iS = T("TERRAIN_HZ_SHELF")
	iPl = T("TERRAIN_PLAINS")

	def dryShelf(j):
		b = base.get(j)
		return b is not None and len(b) > 6 and b[6] > 0 and b[0] == 3 and not M.plotByIndex(j).isWater()

	def holoLand(j):
		b = base.get(j)
		if b is not None:
			return b[0] != 3
		return not M.plotByIndex(j).isWater()
	cities = cityPlots()
	pick = None
	# largest block first: half-size h (3 x 3 = 1, 1 plot = 0) with no Holocene land / city within h + clear
	for h, clear in ((1, 2), (1, 1), (0, 1)):
		for c in base.keys():
			if not dryShelf(c):
				continue
			x, y = c % W, c // W
			ok = 1
			for dx in xrange(-h, h + 1):
				for dy in xrange(-h, h + 1):
					q = P(x + dx, y + dy)
					if q is None or not dryShelf(q.getY() * W + q.getX()):
						ok = 0
			if not ok:
				continue
			for dx in xrange(-h - clear, h + clear + 1):
				for dy in xrange(-h - clear, h + clear + 1):
					q = P(x + dx, y + dy)
					if q is not None and (holoLand(q.getY() * W + q.getX()) or q.isCity()):
						ok = 0
			if ok:
				pick = (x, y, h, clear)
				break
		if pick is not None:
			break
	if pick is None:
		note("ISLAND none could be made (no dry shelf block clear of Holocene land)")
		return []
	x, y, h, clear = pick
	for dx in xrange(-h, h + 1):
		for dy in xrange(-h, h + 1):
			j = (y + dy) * W + x + dx
			del base[j]
			for k in ("known", "hold", "fx"):
				if j in r.get(k, {}):
					del r[k][j]
			q = M.plotByIndex(j)
			if q.getTerrainType() == iS:
				q.setTerrainType(iPl, True, True)
	import SdToolKit
	SdToolKit.sdSetGlobal("Horizons", "deeptime", r)
	H.resetCaches()
	H._rules()
	SV["minIsland"] = 1
	note("ISLAND MADE in DT's record at (%d,%d): %d plots (block half-size %d, no Holocene land within %d more) lost their stored water baseline, Shelf Plain -> PLAINS; DT caches reset" % (x, y, (2 * h + 1) * (2 * h + 1), h, clear))
	return findIsland(rec(), H)


def setupM2(r, H):
	M = GC.getMap()
	W = M.getGridWidth()
	S1 = H._world(r, H._dialsOf(r, "T1"))
	SF = H._world(r, H._dialsOf(r, "T5"))
	R = H._rules()
	base = r.get("base", {})
	cities = cityPlots()
	road = r.get("road", {})

	def drownsT1(i):
		b = base.get(i)
		if b is None or len(b) < 7 or b[6] <= 0:
			return False
		p = M.plotByIndex(i)
		if p.isWater() or p.isCity() or p.getNumUnits() > 0 or i in road:
			return False
		for c in cities.keys():
			if max(abs(c % W - p.getX()), abs(c // W - p.getY())) <= 3:
				return False
		return R.target(H._ctx, S1, i)[0] == 3

	pair = None
	for i in base.keys():
		if not drownsT1(i):
			continue
		p = M.plotByIndex(i)
		for ex, ey in RING:
			q = P(p.getX() + ex, p.getY() + ey)
			if q is None:
				continue
			j = q.getY() * W + q.getX()
			if not drownsT1(j):
				continue
			# a third plot beside the worker's for the enemy stack (land, empty)
			for fx, fy in RING:
				s = P(p.getX() + fx, p.getY() + fy)
				if s is None or s.isWater() or s.getNumUnits() > 0 or s.isCity() or (s.getX() == q.getX() and s.getY() == q.getY()):
					continue
				pair = (p, q, s)
				break
			if pair:
				break
		if pair:
			break
	iB = SV["barb"]
	if pair is None:
		note("M2 no two neighbouring shelf plots that drown in T1")
	else:
		a, b, s = pair
		kW, nW = unitType(["UNIT_GATHERER", "UNIT_WORKER"])
		kC, nC = unitType(["UNIT_CLUBMAN", "UNIT_WARRIOR"])
		w = GC.getPlayer(0).initUnit(kW, a.getX(), a.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		SV["test"].append((0, w.getID(), "worker", a.getX(), a.getY()))
		bu = GC.getPlayer(iB).initUnit(kC, b.getX(), b.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		SV["test"].append((iB, bu.getID(), "barbarian", b.getX(), b.getY()))
		for k in xrange(3):
			e = GC.getPlayer(iB).initUnit(kC, s.getX(), s.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			SV["test"].append((iB, e.getID(), "enemy-stack", s.getX(), s.getY()))
		note("M2 worker (%s) of P0 at (%d,%d), barbarian %s of P%d at (%d,%d) (both drown in T1), barbarian stack of 3 at (%d,%d) %s (drowns in T1 %s)" % (nW,
			a.getX(), a.getY(), nC, iB, b.getX(), b.getY(), s.getX(), s.getY(), tn(s.getTerrainType()), drownsT1(s.getY() * W + s.getX())))
	# the spit: a dry stored shelf plot whose final state is water, farthest from final land (rings up to 8)
	best = None
	bd = -1
	memo = {}
	for i, b in base.items():
		if len(b) < 7 or b[6] <= 0:
			continue
		p = M.plotByIndex(i)
		if p.isWater() or p.isCity() or p.getNumUnits() > 0 or i in road:
			continue
		if R.target(H._ctx, SF, i)[0] != 3:
			continue
		x, y = p.getX(), p.getY()
		d = 9
		for rr in xrange(1, 9):
			hit = 0
			for dx in xrange(-rr, rr + 1):
				for dy in xrange(-rr, rr + 1):
					if max(abs(dx), abs(dy)) != rr:
						continue
					q = P(x + dx, y + dy)
					if q is None:
						continue
					j = q.getY() * W + q.getX()
					if H._ctx["zone"][j] and R.target(H._ctx, SF, j)[0] != 3:
						hit = 1
						break
				if hit:
					break
			if hit:
				d = rr
				break
		if d > bd:
			bd = d
			best = p
		if bd >= 9:
			break
	if best is not None:
		kC, nC = unitType(["UNIT_CLUBMAN", "UNIT_WARRIOR"])
		u = GC.getPlayer(0).initUnit(kC, best.getX(), best.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		SV["test"].append((0, u.getID(), "spit", best.getX(), best.getY()))
		live = 0
		for ex, ey in RING:
			q = P(best.getX() + ex, best.getY() + ey)
			if q is not None and not q.isWater():
				live += 1
		note("M2 spit: %s of P0 at (%d,%d) (dry shelf, water at T5, nearest final land %s plots away; %d live land neighbours now)" % (nC, best.getX(), best.getY(),
			bd >= 9 and "> 8" or str(bd), live))


def checkTest(tag):
	out = []
	for o, uid, kind, x0, y0 in SV["test"]:
		u = GC.getPlayer(o).getUnit(uid)
		if u is None or u.isDead():
			out.append("%s P%d %d LOST" % (kind, o, uid))
			continue
		p = u.plot()
		share = []
		for k in xrange(p.getNumUnits()):
			v = p.getUnit(k)
			if v.getOwner() != o and atWar(o, v.getOwner()):
				share.append("P%d" % v.getOwner())
		out.append("%s P%d at (%d,%d)%s %s%s" % (kind, u.getOwner(), u.getX(), u.getY(), (u.getX(), u.getY()) != (x0, y0) and " MOVED" or "",
			p.isWater() and "water" or "land", share and (" SHARES WITH " + ",".join(share)) or ""))
	note("TEST UNITS %s: %s" % (tag, "; ".join(out)))


def holdTest(iPlayer):
	for o, uid, kind, x0, y0 in SV["test"]:
		if o != iPlayer:
			continue
		u = GC.getPlayer(o).getUnit(uid)
		if u is not None and not u.isDead():
			try:
				u.finishMoves()
			except:
				pass


def cityLine(tag):
	if SV["city"] is None:
		return
	x, y = SV["city"]
	p = P(x, y)
	wet = []
	for ex, ey in RING:
		q = P(x + ex, y + ey)
		if q is not None and q.isWater():
			wet.append("(%d,%d)" % (q.getX(), q.getY()))
	owner = -1
	if p.isCity():
		owner = p.getPlotCity().getOwner()
	note("CITY %s: (%d,%d) owner %d, land area %d plots, water neighbours %s" % (tag, x, y, owner, p.area().getNumTiles(), wet and " ".join(wet) or "none"))


def recSize(tag):
	try:
		import cPickle
		r = rec()
		note("RECORD SIZE %s turn %d: cPickle protocol 2 %d bytes, protocol 0 %d bytes; base %d hold %d fx %d road %d pulse %s" % (tag, GC.getGame().getGameTurn(),
			len(cPickle.dumps(r, 2)), len(cPickle.dumps(r, 0)), len(r.get("base", {})), len(r.get("hold", {})), len(r.get("fx", {})), len(r.get("road", {})),
			r.get("pulse") and ("%s walk %d cut %d" % (r["pulse"].get("id"), len(r["pulse"].get("walk", []) or []), len(r["pulse"].get("cut", []) or []))) or "-"))
	except:
		fail("R13P recSize")


def endSnap():
	M = GC.getMap()
	h = 0
	rows = []
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		a = int(p.getPlotType())
		b = p.getTerrainType()
		h = (h * 31 + a * 1000 + b) & 0x7FFFFFFF
		rows.append("%d %d %d" % (i, a, b))
	note("END MAP DIGEST (plot type + terrain of every plot) %d" % h)
	if cfg.get("scn_snapfile"):
		try:
			f = open(cfg["scn_snapfile"], "w")
			f.write(chr(10).join(rows))
			f.close()
			note("snapshot written %s" % cfg["scn_snapfile"])
		except:
			fail("R13P snapfile")


def grant(col):
	t = GC.getTeam(GC.getPlayer(0).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if GC.getTechInfo(i).getGridX() == col and not t.isHasTech(i):
			t.setHasTech(i, True, 0, False, False)
			n += 1
	note("GRANT turn %d: %d technologies of column %d to P0's team" % (GC.getGame().getGameTurn(), n, col))


def onStart():
	G = GC.getGame()
	H = DT()
	r = rec()
	SV["barb"] = barbPlayer()
	note("START turn %d, record ice=%s ep=%s ph=%s ans=%s lead=%s base=%d road=%d; Shelf Plain %d; barbarian player %s" % (G.getGameTurn(), r.get("ice"),
		r.get("ep"), r.get("ph"), r.get("ans"), r.get("lead"), len(r.get("base", {})), len(r.get("road", {})), shelfCount(), SV["barb"]))
	H._rules()
	if H._world(r, H._dialsOf(r, "T5")) is None:
		note("DT context not ready")
	SV["msg"] = len(H.msgLog)
	recSize("start")
	if cfg.get("scn_mode") == "resume":
		ph = r.get("ph")
		if ph in SV["ids"]:
			SV["idx"] = SV["ids"].index(ph) + 1
		if cfg.get("scn_city"):
			a = cfg["scn_city"].split("x")
			SV["city"] = (int(a[0]), int(a[1]))
		SV["midsaved"] = 1
		SV["pt"] = snap()
		SV["plog"] = len(H.pulseLog)
		SV["stage"] = 1
		note("RESUME at turn %d: ph %s pulse %s, next grant index %d" % (G.getGameTurn(), ph, r.get("pulse") and r["pulse"].get("id"), SV["idx"]))
		cityLine("resume")
		return
	cands = findIsland(r, H)
	if not cands and cfg.get("scn_makeisland") == "1":
		cands = makeIsland(r, H)
		r = rec()
	if cands:
		cands.sort()
		size, live, x, y = cands[len(cands) // 2]
		c = GC.getPlayer(0).initCity(x, y)
		SV["city"] = (x, y)
		r = rec()
		note("CITY founded %s of P0 at (%d,%d) %s on a final island of %d plots (live land area %d); rec road now %d plots" % (c.getName(), x, y,
			tn(P(x, y).getTerrainType()), size, live, len(r.get("road", {}))))
		cityLine("founded")
	try:
		setupM2(r, H)
	except:
		fail("R13P M2 setup")
	try:
		wrapEvac()
	except:
		fail("R13P wrap")
	checkTest("start")
	SV["pt"] = snap()
	SV["plog"] = len(H.pulseLog)
	SV["stage"] = 1


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)
	if SV["stage"] == 1 and SV["idx"] <= 1:
		holdTest(iPlayer)


def perTurn(iTurn):
	H = DT()
	r = rec()
	for m in H.msgLog[SV["msg"]:]:
		note("MSG turn %d to P%d: %s" % (m[0], m[1], txt(m[2])))
	SV["msg"] = len(H.msgLog)
	for e in H.pulseLog[SV["plog"]:]:
		note("PULSE %s" % (e,))
	SV["plog"] = len(H.pulseLog)
	new = snap()
	old = SV["pt"]
	cities = cityPlots()
	M = GC.getMap()
	W = M.getGridWidth()
	nd = nr = 0
	viol = []
	for i in xrange(len(new)):
		if old[i] == new[i]:
			continue
		if new[i] == 3 and old[i] != 3:
			nd += 1
			x = i % W
			y = i // W
			for ex, ey in RING:
				if ((y + ey) * W + x + ex) in cities:
					viol.append("(%d,%d)" % (x, y))
					break
		elif old[i] == 3 and new[i] != 3:
			nr += 1
	SV["pt"] = new
	SV["drowned"] += nd
	SV["risen"] += nr
	SV["viol"] += len(viol)
	P0 = r.get("pulse")
	ps = "-"
	if P0:
		ps = "%s pos %d/%d" % (P0.get("id"), P0.get("pos"), P0.get("n"))
	hs = []
	if nd or nr:
		hs = hostileShared()
	note("TURN %d ep %s ph %s q %s pulse %s; road %d plots; %d to water, %d to land%s%s" % (iTurn, r.get("ep"), r.get("ph"), r.get("q"), ps, len(r.get("road", {})),
		nd, nr, viol and ("; DROWNED NEXT TO A CITY: " + " ".join(viol)) or "", hs and ("; HOSTILE UNITS SHARE: " + " ".join(hs[:10])) or ""))
	if nd or nr:
		checkTest("turn %d" % iTurn)
		cityLine("turn %d" % iTurn)
	if P0 and P0.get("id") == "T2" and not SV.get("midsaved") and P0.get("pos", 0) * 2 >= max(1, P0.get("n", 1)) and cfg.get("scn_midsave"):
		SV["midsaved"] = 1
		recSize("mid-thaw (T2 pulse)")
		try:
			GC.getGame().saveGame(cfg["scn_midsave"])
			note("MIDSAVE turn %d pulse T2 pos %d/%d: %s" % (iTurn, P0.get("pos"), P0.get("n"), cfg["scn_midsave"]))
		except:
			fail("R13P midsave")


def onTurn(iTurn):
	if SV["stage"] == 0:
		return
	try:
		perTurn(iTurn)
	except:
		fail("R13P perTurn")
	r = rec()
	if SV["stage"] == 1:
		k = SV["idx"]
		if k < len(SV["cols"]):
			prev = "T0"
			if k > 0:
				prev = SV["ids"][k - 1]
			if r.get("pulse") is None and not r.get("q") and r.get("ph") == prev:
				grant(SV["cols"][k])
				SV["idx"] = k + 1
		elif r.get("pulse") is None and not r.get("q") and r.get("ph") == "T5":
			SV["t5"] = iTurn
			H = DT()
			nroad = 0
			for m in H.msgLog:
				if "road" in txt(m[2]):
					nroad += 1
			note("T5 COMPLETE at turn %d: kept %s keptLeft %s; Shelf Plain left %d; drowned %d risen %d; drownings next to a city %d; road messages in msgLog %d; _evacuate calls %d; areas %d" % (
				iTurn, r.get("kept") is not None, r.get("keptLeft"), shelfCount(), SV["drowned"], SV["risen"], SV["viol"], nroad, SV["evac"], GC.getMap().getNumAreas()))
			cityLine("T5 complete")
			checkTest("T5 complete")
			hs = hostileShared()
			note("hostile units sharing a plot at the end: %d %s" % (len(hs), " ".join(hs[:10])))
			recSize("after T5")
			endSnap()
			if cfg.get("scn_save"):
				try:
					GC.getGame().saveGame(cfg["scn_save"])
					note("SAVED %s" % cfg["scn_save"])
				except:
					fail("R13P save")
			SV["stage"] = 3
			finish("R13P done")
