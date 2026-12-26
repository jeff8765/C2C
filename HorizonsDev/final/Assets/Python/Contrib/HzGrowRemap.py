## HzGrowRemap.py - Horizons patch 16.1 "Sun Room", batch SL (r16-py): the plot-indexed records of a game whose map
## grew east (engine rebuilt19: 164 x 164 -> 188 x 164; every old plot keeps its (x, y), its INDEX y * W + x changes).
##
## Called by HzGrow.py only (it registers no event handler; contract grow\INTERFACE_GROW.md section 3):
##   remapAll(iOldW, iOldH, iNewW) -> [(record name, entries, ok, note)]   in HzGrow's OnLoad, before any other Horizons
##                                     module reads its record; never raises
##   audit()                       -> [(record name, checked, ok, note)]   reads only: the records against the live map
##   afterPaint()                  -> [(record name, entries, ok, note)]   after the painting (may be called again)
##
## THE RECORDS (every Horizons module and the core's stored data read - list in grow\py\NOTES_R.md):
##   deeptime    ("Horizons","deeptime"), HzDeepTime.py 18-33: base / known / fp / fx / hold {plot: ..}, road {plot:
##               [city plots]}, roadMsg {city plot: ..}, pulse: walk / cut / defer [item, item[2] = plot], wet / touched
##               [plots]; bl = ONE string over all W x H plots (re-encoded: the 24 new columns of each row get the live
##               map's values); hdr: W -> the new width, pluvial plot list remapped, "nw=" = the width the rules' plot
##               noise was made with (kept on the first growth; patched rules only, see grow\py\NOTES_R.md).
##   worldwright ("Horizons","worldwright"), HzWorldwright.py 17-24, 380-420, 1205-1290: "w" {counter: [key x 1000 +
##               builder]} with key = plot, or plot x 4 + side for the channel counters (method "channel" in
##               HzWorldwrightData.WORKS); "sol" "b" {body: [plots]} (a running scan cursor "cur" >= 0 restarts at 0).
##   sunward     ("Horizons","sunward"), HzSunward.py 541-546: sun / ring / qp [plots]; f / q {plot: [owner, turn]}. A
##               record with fields or quarries is remapped too (HzGrow then refuses to PAINT, INTERFACE section 3 step
##               3, and the swarm goes on around the old Sun under the new indices); afterPaint never resets such a one.
##   Nothing else in a save holds a plot index: crescendo, grandeur, voyages, HzHistory, EventSigns, StrategyOverlay,
##   Reminders, Revolution, AIAutoPlay, UnitCnt keep players, Types, turns or (x, y).
##
## SAFETY. Each record: (1) the new record is built on a COPY; (2) an independent check proves that every plot key and
## value of the new record names the same (x, y) as the old one, that nothing was lost or added, and that every other
## part is unchanged; (3) a live check against the grown map (Deep Time's frozen baseline, Sunward's Sun) must favour
## the new indices over the old ones; (4) only then the record is stored and its done flag set in this module's own
## record ("Horizons","growremap") - never twice. A record that fails any step is reported (ok False) and left exactly
## as it was. No exception leaves an entry point.
##
## Python 2.4 (no conditional expressions, no "with", no any() / all()).

import sys
from CvPythonExtensions import *

GC = CyGlobalContext()

VERSION = 1
RECORD_MOD = "Horizons"
RECORD_KEY = "growremap"
DT_KEY = "deeptime"
WW_KEY = "worldwright"
SW_KEY = "sunward"
RECORDS = ("deeptime", "worldwright", "sunward")	# the order of the work
CODE_BASE = 1000				# Earthworks: a stored work = key x CODE_BASE + builder (HzWorldwright.py 79)
EDGE_SIDES = 4					# Earthworks: a channel key = plot x 4 + side (HzWorldwright.py 17)
LIVE_MIN = 500					# the live baseline check decides only with at least this many land / water plots

_errors = []
lastReport = []					# the last result of each entry point (tests, bench): (entry, list)


class _Bad(Exception):
	pass


def _note(what):
	if what in _errors:
		return
	_errors.append(what)
	try:
		sys.stderr.write("HzGrowRemap: %s\n" % what)
	except:
		pass


def _log(where):
	try:
		t, v = sys.exc_info()[:2]
		what = "%s failed (%s: %s)" % (where, getattr(t, "__name__", t), v)
	except:
		what = "%s failed" % where
	_note(what)
	return what


def _say(line):
	try:
		sys.stdout.write("HzGrowRemap: %s\n" % line)
	except:
		pass


def _isInt(v):
	return (type(v) is int or type(v) is long)


def _turn():
	try:
		return GC.getGame().getGameTurn()
	except:
		return -1

# ---------------------------------------------------------------------------------------------------------- records


def _get(key):
	import SdToolKit
	return SdToolKit.sdGetGlobal(RECORD_MOD, key)


def _set(key, value):
	import SdToolKit
	SdToolKit.sdSetGlobal(RECORD_MOD, key, value)


def _own():
	rec = _get(RECORD_KEY)
	if not isinstance(rec, dict) or rec.get("v") != VERSION:
		rec = {"v": VERSION, "grid": None, "done": {}, "after": [], "swReset": 0}
	return rec


def _copy(v):
	"""A deep copy of plain data (dict, list, tuple, scalars)."""
	t = type(v)
	if t is dict:
		out = {}
		for k, x in v.items():
			out[k] = _copy(x)
		return out
	if t is list:
		return [_copy(x) for x in v]
	if t is tuple:
		return tuple([_copy(x) for x in v])
	return v


def _same(a, b):
	"""Deep equality that also tells a tuple from a list and an int from a bool."""
	if type(a) is not type(b):
		if _isInt(a) and _isInt(b):
			return a == b
		return False
	if type(a) is dict:
		if len(a) != len(b):
			return False
		for k in a.keys():
			if k not in b or not _same(a[k], b[k]):
				return False
		return True
	if type(a) is list or type(a) is tuple:
		if len(a) != len(b):
			return False
		for k in range(len(a)):
			if not _same(a[k], b[k]):
				return False
		return True
	return a == b

# ---------------------------------------------------------------------------------------------------------- the transform


class Grid:
	"""Old width / height and the new width. f(i): an old plot index to the new one (the same x, y)."""

	def __init__(self, iOldW, iOldH, iNewW):
		self.ow = iOldW
		self.oh = iOldH
		self.nw = iNewW
		self.n = iOldW * iOldH

	def f(self, i):
		if not _isInt(i) or i < 0 or i >= self.n:
			raise _Bad("plot index %r is not a plot of the %d x %d map" % (i, self.ow, self.oh))
		return (i // self.ow) * self.nw + i % self.ow

	def same(self, i, j):
		"""The independent check: old index i and new index j name the same (x, y)."""
		yo, xo = divmod(i, self.ow)
		yn, xn = divmod(j, self.nw)
		return xo == xn and yo == yn and 0 <= xn < self.ow and 0 <= yn < self.oh

	def fList(self, lst):
		if not isinstance(lst, list):
			raise _Bad("a plot list is a %s" % type(lst).__name__)
		return [self.f(i) for i in lst]

	def fKeys(self, d):
		if not isinstance(d, dict):
			raise _Bad("a plot ledger is a %s" % type(d).__name__)
		out = {}
		for k, v in d.items():
			out[self.f(k)] = _copy(v)
		return out


class _Checker:
	"""The audit of one record: every plot key / value of the old record and its image in the new one."""

	def __init__(self, G, name):
		self.G = G
		self.name = name
		self.n = 0

	def fail(self, what):
		raise _Bad("%s: audit - %s" % (self.name, what))

	def plot(self, i, j, where):
		if not _isInt(i) or not _isInt(j) or not self.G.same(i, j):
			self.fail("%s: %r -> %r is not the same (x, y)" % (where, i, j))
		self.n = self.n + 1

	def plotList(self, a, b, where):
		if type(a) is not list or type(b) is not list or len(a) != len(b):
			self.fail("%s: lists differ in kind or length" % where)
		for k in range(len(a)):
			self.plot(a[k], b[k], where)

	def ledger(self, a, b, where, valueCheck=None):
		"""a {old plot: v} against b {new plot: v'}: one entry each, the same (x, y), equal values (or valueCheck)."""
		if type(a) is not dict or type(b) is not dict or len(a) != len(b):
			self.fail("%s: ledgers differ in kind or size" % where)
		seen = {}
		for i, v in a.items():
			j = self.G.f(i)
			if j not in b or j in seen:
				self.fail("%s: plot %r has no single image" % (where, i))
			seen[j] = 1
			self.plot(i, j, where)
			if valueCheck is None:
				if not _same(v, b[j]):
					self.fail("%s: the value of plot %r changed" % (where, i))
			else:
				valueCheck(v, b[j], "%s[%r]" % (where, i))

	def rest(self, a, b, keys, where):
		"""Every key of a not in keys: unchanged in b; b has no key a lacks (except the ones named)."""
		for k in a.keys():
			if k in keys:
				continue
			if k not in b or not _same(a[k], b[k]):
				self.fail("%s: part %r changed" % (where, k))
		for k in b.keys():
			if k not in a and k not in keys:
				self.fail("%s: part %r appeared" % (where, k))

# ---------------------------------------------------------------------------------------------------------- Deep Time

_A64 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
_V64 = {}
for _k in range(64):
	_V64[_A64[_k]] = _k


def blDecode(s, n):
	"""HzDeepTime._blDecode (HzDeepTime.py 560-594), the same rules: (pt, river, ter, feat) or None."""
	pt = [0] * n
	river = [0] * n
	ter = [0] * n
	feat = [0] * n
	i = 0
	k = 0
	L = len(s)
	try:
		while k < L and i < n:
			tok = s[k:k + 5]
			k += 5
			run = 1
			if k < L and s[k] == "*":
				e = s.find(".", k)
				run = int(s[k + 1:e])
				k = e + 1
			a = _V64[tok[0]]
			t = _V64[tok[1]] * 64 + _V64[tok[2]] - 1
			f = _V64[tok[3]] * 64 + _V64[tok[4]] - 1
			for j in range(i, min(n, i + run)):
				pt[j] = a // 2
				river[j] = a % 2
				ter[j] = t
				feat[j] = f
			i += run
	except:
		return None
	if i != n or k != L:
		return None
	return (pt, river, ter, feat)


def blEncode(pt, river, ter, feat):
	"""HzDeepTime._blEncode (HzDeepTime.py 531-557), the same string."""
	A = _A64
	out = []
	prev = None
	run = 0
	for i in range(len(pt)):
		t = ter[i] + 1
		f = feat[i] + 1
		tok = A[pt[i] * 2 + river[i]] + A[t // 64] + A[t % 64] + A[f // 64] + A[f % 64]
		if tok == prev:
			run += 1
			continue
		if prev is not None:
			out.append(_blRun(prev, run))
		prev = tok
		run = 1
	if prev is not None:
		out.append(_blRun(prev, run))
	return "".join(out)


def _blRun(tok, run):
	if run == 1:
		return tok
	return "%s*%d." % (tok, run)


def blCount(s):
	"""The number of plots a baseline string covers (or -1)."""
	n = 0
	k = 0
	L = len(s)
	try:
		while k < L:
			k += 5
			run = 1
			if k < L and s[k] == "*":
				e = s.find(".", k)
				run = int(s[k + 1:e])
				k = e + 1
			n += run
	except:
		return -1
	return n


def _livePlot(M, x, y):
	p = M.plot(x, y)
	r = 0
	if p.isRiverSide():
		r = 1
	return (int(p.getPlotType()), r, p.getTerrainType(), p.getFeatureType())


def hdrParts(s):
	"""[(key, value string)] of Deep Time's header "HzDT1H:k=v;..." (HzDeepTimeRules.py 1091-1119), or None."""
	if not isinstance(s, str) or s[:7] != "HzDT1H:":
		return None
	out = []
	for part in s[7:].split(";"):
		if "=" not in part:
			raise _Bad("deeptime: header part %r" % part)
		k, v = part.split("=", 1)
		out.append((k, v))
	return out


def hdrJoin(parts):
	return "HzDT1H:" + ";".join(["%s=%s" % (k, v) for k, v in parts])


def _hdrInts(v):
	if not v:
		return []
	return [int(x) for x in v.split(",")]


def _remapHeader(s, G):
	parts = hdrParts(s)
	if parts is None:
		raise _Bad("deeptime: header %r is not Deep Time's" % (s,)[:80])
	out = []
	hasNw = False
	for k, v in parts:
		if k == "W":
			if int(v) != G.ow:
				raise _Bad("deeptime: header width %s, expected %d" % (v, G.ow))
			v = "%d" % G.nw
		elif k == "H":
			if int(v) != G.oh:
				raise _Bad("deeptime: header height %s, expected %d" % (v, G.oh))
		elif k == "pluvial":
			v = ",".join(["%d" % G.f(i) for i in _hdrInts(v)])
		elif k == "nw":
			hasNw = True			# a second growth would keep the first width: the rules' noise never moves
		out.append((k, v))
	if not hasNw:
		out.append(("nw", "%d" % G.ow))
	return hdrJoin(out)


def _remapItems(lst, G, where):
	"""Pulse items (tuple or list, item[2] = plot index): the same items with the plot remapped, kind kept."""
	if not isinstance(lst, list):
		raise _Bad("deeptime: %s is a %s" % (where, type(lst).__name__))
	out = []
	for it in lst:
		if type(it) is not tuple and type(it) is not list:
			raise _Bad("deeptime: %s item %r" % (where, it))
		if len(it) < 3:
			raise _Bad("deeptime: %s item too short" % where)
		v = list(_copy(it))
		v[2] = G.f(it[2])
		if type(it) is tuple:
			v = tuple(v)
		out.append(v)
	return out


_DT_PLOT_DICTS = ("base", "known", "fp", "fx", "hold", "roadMsg")
_DT_PULSE_ITEMS = ("walk", "cut", "defer")
_DT_PULSE_PLOTS = ("wet", "touched")


def remapDeepTime(rec, G, newCols):
	"""(new record, entries, note). newCols(): {(x, y): (pt, river, ter, feat)} of the new columns (read once)."""
	if rec.get("v") != 1:
		raise _Bad("deeptime: record version %r (this remap knows version 1)" % rec.get("v"))
	new = _copy(rec)
	n = 0
	for k in _DT_PLOT_DICTS:
		if k in rec:
			new[k] = G.fKeys(rec[k])
			n += len(rec[k])
	if "road" in rec:
		road = {}
		for k, v in rec["road"].items():
			road[G.f(k)] = G.fList(v)
			n += 1 + len(v)
		new["road"] = road
	P = rec.get("pulse")
	if P is not None:
		if not isinstance(P, dict):
			raise _Bad("deeptime: pulse is a %s" % type(P).__name__)
		for k in _DT_PULSE_ITEMS:
			if k in P:
				new["pulse"][k] = _remapItems(P[k], G, k)
				n += len(P[k])
		for k in _DT_PULSE_PLOTS:
			if k in P:
				new["pulse"][k] = G.fList(P[k])
				n += len(P[k])
	if rec.get("hdr"):
		new["hdr"] = _remapHeader(rec["hdr"], G)
	if rec.get("bl"):
		old = blDecode(rec["bl"], G.n)
		if old is None:
			raise _Bad("deeptime: the frozen baseline (%d plots) does not fit the %d x %d map" % (blCount(rec["bl"]),
				G.ow, G.oh))
		cols = newCols()
		pt = []
		river = []
		ter = []
		feat = []
		for y in range(G.oh):
			for x in range(G.nw):
				if x < G.ow:
					i = y * G.ow + x
					v = (old[0][i], old[1][i], old[2][i], old[3][i])
				else:
					v = cols[(x, y)]
				pt.append(v[0])
				river.append(v[1])
				ter.append(v[2])
				feat.append(v[3])
		new["bl"] = blEncode(pt, river, ter, feat)
		n += G.n
	return new, n, "deeptime remapped"


def auditDeepTime(old, new, G):
	"""The independent check of remapDeepTime. Number of plot references checked."""
	C = _Checker(G, "deeptime")
	touched = list(_DT_PLOT_DICTS) + ["road", "pulse", "hdr", "bl"]
	C.rest(old, new, touched, "record")
	for k in _DT_PLOT_DICTS:
		if (k in old) != (k in new):
			C.fail("part %s present in one only" % k)
		if k in old:
			C.ledger(old[k], new[k], k)
	if ("road" in old) != ("road" in new):
		C.fail("part road present in one only")
	if "road" in old:
		def roadValue(a, b, where):
			C.plotList(a, b, where)
		C.ledger(old["road"], new["road"], "road", roadValue)
	P = old.get("pulse")
	Q = new.get("pulse")
	if (P is None) != (Q is None):
		C.fail("pulse present in one only")
	if P is not None:
		C.rest(P, Q, list(_DT_PULSE_ITEMS) + list(_DT_PULSE_PLOTS), "pulse")
		for k in _DT_PULSE_ITEMS:
			if (k in P) != (k in Q):
				C.fail("pulse %s present in one only" % k)
			if k not in P:
				continue
			a = P[k]
			b = Q[k]
			if len(a) != len(b):
				C.fail("pulse %s length" % k)
			for m in range(len(a)):
				if type(a[m]) is not type(b[m]) or len(a[m]) != len(b[m]):
					C.fail("pulse %s item %d kind" % (k, m))
				C.plot(a[m][2], b[m][2], "pulse %s" % k)
				for z in range(len(a[m])):
					if z != 2 and not _same(a[m][z], b[m][z]):
						C.fail("pulse %s item %d field %d changed" % (k, m, z))
		for k in _DT_PULSE_PLOTS:
			if (k in P) != (k in Q):
				C.fail("pulse %s present in one only" % k)
			if k in P:
				C.plotList(P[k], Q[k], "pulse %s" % k)
	if old.get("hdr"):
		a = hdrParts(old["hdr"])
		b = hdrParts(new.get("hdr"))
		if b is None:
			C.fail("header lost")
		da = {}
		for k, v in a:
			da[k] = v
		db = {}
		for k, v in b:
			db[k] = v
		for k in da.keys():
			if k in ("W", "pluvial", "nw"):
				continue
			if db.get(k) != da[k]:
				C.fail("header %s changed" % k)
		if int(db.get("W", -1)) != G.nw or int(db.get("H", -1)) != G.oh:
			C.fail("header size")
		if db.get("nw") != da.get("nw", "%d" % G.ow):
			C.fail("header noise width")
		C.plotList(_hdrInts(da.get("pluvial", "")), _hdrInts(db.get("pluvial", "")), "header pluvial")
		for k in db.keys():
			if k not in da and k != "nw":
				C.fail("header part %s appeared" % k)
	if old.get("bl"):
		a = blDecode(old["bl"], G.n)
		b = blDecode(new.get("bl", ""), G.nw * G.oh)
		if a is None or b is None:
			C.fail("baseline does not decode")
		for i in range(G.n):
			y, x = divmod(i, G.ow)
			j = y * G.nw + x
			for z in range(4):
				if a[z][i] != b[z][j]:
					C.fail("baseline of plot (%d, %d) changed" % (x, y))
		C.n = C.n + G.n
	return C.n


def liveDeepTime(rec, G, M):
	"""Evidence from the grown map: the frozen baseline's plot type and terrain of every old plot against the live
	plot at the NEW index and at the OLD index read on the new map. (ok, note). Decisive only with enough plots."""
	b = blDecode(rec.get("bl", ""), G.n)
	if b is None:
		return True, "no baseline to compare"
	good = 0
	wrong = 0
	n = 0
	nAll = G.nw * G.oh
	for i in range(G.n):
		j = G.f(i)
		p = M.plotByIndex(j)
		n += 1
		if int(p.getPlotType()) == b[0][i] and p.getTerrainType() == b[2][i]:
			good += 1
		if i < nAll:
			q = M.plotByIndex(i)
			if int(q.getPlotType()) == b[0][i] and q.getTerrainType() == b[2][i]:
				wrong += 1
	note = "baseline against the live map: %d of %d plots agree at the new index, %d at the old one" % (good, n, wrong)
	if n >= LIVE_MIN and (good <= wrong or good * 2 < n):
		return False, note
	return True, note

# ---------------------------------------------------------------------------------------------------------- Earthworks


def _edgeCounters():
	"""The counters whose keys are plot x 4 + side (method "channel" in HzWorldwrightData.WORKS)."""
	out = {}
	try:
		import HzWorldwrightData
		for row in HzWorldwrightData.WORKS:
			if row[2] == "channel" and row[1]:
				out[row[1]] = 1
	except:
		out = {"CH": 1}
	if not out:
		out = {"CH": 1}
	return out


def _wwKey(key, bEdge, G):
	if bEdge:
		return G.f(key // EDGE_SIDES) * EDGE_SIDES + key % EDGE_SIDES
	return G.f(key)


def remapWorldwright(rec, G):
	new = _copy(rec)
	n = 0
	edges = _edgeCounters()
	w = rec.get("w")
	if w is not None:
		if not isinstance(w, dict):
			raise _Bad("worldwright: w is a %s" % type(w).__name__)
		nw = {}
		for kind, lst in w.items():
			if not isinstance(lst, list):
				raise _Bad("worldwright: w[%r] is a %s" % (kind, type(lst).__name__))
			bEdge = kind in edges
			out = []
			for code in lst:
				if not _isInt(code) or code < 0:
					raise _Bad("worldwright: work code %r" % (code,))
				out.append(_wwKey(code // CODE_BASE, bEdge, G) * CODE_BASE + code % CODE_BASE)
			nw[kind] = out
			n += len(lst)
		new["w"] = nw
	sol = rec.get("sol")
	if sol is not None:
		if not isinstance(sol, dict) or not isinstance(sol.get("b"), dict):
			raise _Bad("worldwright: sol has no body table")
		if _isInt(sol.get("cur")) and sol["cur"] >= 0:
			new["sol"]["b"] = {}				# a scan was under way: its cursor is a plot index - it starts again
			new["sol"]["cur"] = 0
		else:
			b = {}
			for body, lst in sol["b"].items():
				b[body] = G.fList(lst)
				n += len(lst)
			new["sol"]["b"] = b
	return new, n, "worldwright remapped"


def auditWorldwright(old, new, G):
	C = _Checker(G, "worldwright")
	C.rest(old, new, ("w", "sol"), "record")
	edges = _edgeCounters()
	if ("w" in old) != ("w" in new):
		C.fail("part w present in one only")
	if "w" in old:
		if len(old["w"]) != len(new["w"]):
			C.fail("counters differ")
		for kind, lst in old["w"].items():
			b = new["w"].get(kind)
			if b is None or len(b) != len(lst):
				C.fail("counter %r size" % (kind,))
			for m in range(len(lst)):
				if lst[m] % CODE_BASE != b[m] % CODE_BASE:
					C.fail("counter %r: a builder changed" % (kind,))
				ka = lst[m] // CODE_BASE
				kb = b[m] // CODE_BASE
				if kind in edges:
					if ka % EDGE_SIDES != kb % EDGE_SIDES:
						C.fail("counter %r: a river side changed" % (kind,))
					C.plot(ka // EDGE_SIDES, kb // EDGE_SIDES, "w %s" % kind)
				else:
					C.plot(ka, kb, "w %s" % kind)
	a = old.get("sol")
	b = new.get("sol")
	if (a is None) != (b is None):
		C.fail("sol present in one only")
	if a is not None:
		C.rest(a, b, ("b", "cur"), "sol")
		if _isInt(a.get("cur")) and a["cur"] >= 0:
			if b.get("cur") != 0 or b.get("b") != {}:
				C.fail("a running scan was not restarted")
		else:
			if b.get("cur") != a.get("cur") or len(a["b"]) != len(b["b"]):
				C.fail("sol bodies")
			for body, lst in a["b"].items():
				C.plotList(lst, b["b"].get(body), "sol %s" % body)
	return C.n

# ---------------------------------------------------------------------------------------------------------- Sunward

_SW_LISTS = ("sun", "ring", "qp")
_SW_LEDGERS = ("f", "q")			# {plot: [owner, turn]}


def remapSunward(rec, G):
	new = _copy(rec)
	n = 0
	for k in _SW_LEDGERS:
		if k in rec:
			new[k] = G.fKeys(rec[k])
			n += len(rec[k])
	for k in _SW_LISTS:
		if k in rec:
			new[k] = G.fList(rec[k])
			n += len(rec[k])
	if _isInt(rec.get("scan")) and rec["scan"] >= 0:
		new["scan"] = 0						# a search under way: its cursor is a plot index - it starts again
		new["sun"] = []
		new["qp"] = []
	return new, n, "sunward remapped (%d fields, %d quarries)" % (len(rec.get("f") or {}), len(rec.get("q") or {}))


def auditSunward(old, new, G):
	C = _Checker(G, "sunward")
	C.rest(old, new, list(_SW_LISTS) + list(_SW_LEDGERS) + ["scan"], "record")
	for k in _SW_LEDGERS:
		if (k in old) != (k in new):
			C.fail("%s present in one only" % k)
		if k in old:
			C.ledger(old[k], new[k], k)
	if _isInt(old.get("scan")) and old["scan"] >= 0:
		if new.get("scan") != 0 or new.get("sun") != [] or new.get("qp") != []:
			C.fail("a running search was not restarted")
		C.plotList(old.get("ring", []), new.get("ring", []), "ring")
	else:
		if new.get("scan") != old.get("scan"):
			C.fail("scan state changed")
		for k in _SW_LISTS:
			if (k in old) != (k in new):
				C.fail("%s present in one only" % k)
			if k in old:
				C.plotList(old[k], new[k], k)
	return C.n


def liveSunward(sun, M):
	"""Before the painting the old Sun is still there: the Sun plots (NEW indices) must show TERRAIN_SUN on the map."""
	sun = sun or []
	if not sun:
		return True, "no Sun plot in the record"
	iSun = -1
	for t in range(GC.getNumTerrainInfos()):
		if GC.getTerrainInfo(t).getType() == "TERRAIN_SUN":
			iSun = t
	if iSun < 0:
		return True, "no TERRAIN_SUN in this mod"
	good = 0
	for j in sun:
		if M.plotByIndex(j).getTerrainType() == iSun:
			good += 1
	note = "%d of %d Sun plots show the Sun at the new index" % (good, len(sun))
	if good * 2 < len(sun):
		return False, note
	return True, note

# ---------------------------------------------------------------------------------------------------------- the pass


def _resetModules():
	for name in ("HzDeepTime", "HzWorldwright", "HzSunward"):
		m = sys.modules.get(name)
		if m is not None and hasattr(m, "resetCaches"):
			try:
				m.resetCaches()
			except:
				_log("%s.resetCaches" % name)


def _active(name, rec):
	"""Does the record hold anything to remap?"""
	if not isinstance(rec, dict) or not rec:
		return False
	if name == WW_KEY:
		return rec.get("w") is not None or rec.get("sol") is not None
	return bool(rec.get("v"))


def remapAll(iOldW, iOldH, iNewW):
	"""Every plot-indexed record from width iOldW to iNewW, once each. [(record, entries, ok, note)]; never raises."""
	out = []
	try:
		out = _remapAll(iOldW, iOldH, iNewW)
	except:
		out.append(("remap", 0, False, _log("remapAll")))
	lastReport[:] = [("remapAll", out)]
	for r in out:
		_say("%s: %d entries, %s - %s" % (r[0], r[1], r[2] and "ok" or "NOT OK", r[3]))
	return out


def _remapAll(iOldW, iOldH, iNewW):
	M = GC.getMap()
	if not (_isInt(iOldW) and _isInt(iOldH) and _isInt(iNewW)) or iOldW <= 0 or iOldH <= 0 or iNewW <= iOldW:
		return [("grid", 0, False, "bad arguments %r" % ((iOldW, iOldH, iNewW),))]
	if M.getGridWidth() != iNewW or M.getGridHeight() != iOldH:
		return [("grid", 0, False, "the map is %d x %d, not %d x %d: nothing remapped" % (M.getGridWidth(),
			M.getGridHeight(), iNewW, iOldH))]
	own = _own()
	grid = [iOldW, iOldH, iNewW]
	if own.get("grid") is not None and own["grid"] != grid:
		return [("grid", 0, False, "this game was remapped %r before, not %r" % (own["grid"], grid))]
	G = Grid(iOldW, iOldH, iNewW)
	cols = {}

	def newCols():
		if not cols:
			for y in range(iOldH):
				for x in range(iOldW, iNewW):
					cols[(x, y)] = _livePlot(M, x, y)
		return cols

	out = []
	staged = []
	for name in RECORDS:
		if name in own["done"]:
			d = own["done"][name]
			out.append((name, d[1], True, "remapped before (turn %d)" % d[0]))
			continue
		try:
			rec = _get(name)
		except:
			out.append((name, 0, False, _log("read the %s record" % name)))
			continue
		if not _active(name, rec):
			staged.append((name, None, None, 0, "no active record"))
			continue
		before = _copy(rec)
		try:
			if name == DT_KEY:
				if rec.get("bl") and blCount(rec["bl"]) == iNewW * iOldH:
					hp = hdrParts(rec.get("hdr") or "HzDT1H:")
					w = -1
					for k, v in hp or []:
						if k == "W":
							w = int(v)
					if w == iNewW:
						staged.append((name, None, None, 0, "already on the %d-wide map (made after the growth)" % iNewW))
						continue
				new, n, note = remapDeepTime(rec, G, newCols)
				nChecked = auditDeepTime(rec, new, G)
				okLive, liveNote = liveDeepTime(rec, G, M)
			elif name == WW_KEY:
				new, n, note = remapWorldwright(rec, G)
				nChecked = auditWorldwright(rec, new, G)
				okLive, liveNote = True, "no live check"
			else:
				new, n, note = remapSunward(rec, G)
				nChecked = auditSunward(rec, new, G)
				okLive, liveNote = liveSunward(new.get("sun"), M)
			if not _same(rec, before):
				raise _Bad("%s: the old record was changed while it was read" % name)
			if not okLive:
				raise _Bad("%s: the live map does not confirm the new indices (%s)" % (name, liveNote))
			staged.append((name, new, rec, n, "%s; audit %d plot references; %s" % (note, nChecked, liveNote)))
		except _Bad, e:
			out.append((name, 0, False, str(e)))
		except:
			out.append((name, 0, False, _log("remap %s" % name)))
	iTurn = _turn()
	bAny = False
	for name, new, old, n, note in staged:
		if new is not None:
			_set(name, new)
		own["done"][name] = [iTurn, n]
		# review 16.1 (REVIEW_161 R2): the flag is stored WITH each record - a store that fails half-way through the
		# list (and a save after it) must not leave a converted record without its flag, which the next load would
		# convert a second time
		own["grid"] = grid
		_set(RECORD_KEY, own)
		bAny = True
		out.append((name, n, True, note))
	if bAny:
		_resetModules()
	order = {}
	for k in range(len(RECORDS)):
		order[RECORDS[k]] = k
	out.sort(lambda a, b: cmp(order.get(a[0], -1), order.get(b[0], -1)))
	return out

# ---------------------------------------------------------------------------------------------------------- audit


def audit():
	"""Reads only: each record against the live map. [(record, checked, ok, note)]; never raises."""
	out = []
	try:
		own = _own()
		M = GC.getMap()
		grid = own.get("grid")
		if grid is None:
			out.append(("grid", 0, True, "nothing remapped in this game"))
		else:
			G = Grid(grid[0], grid[1], grid[2])
			rec = _get(DT_KEY)
			if _active(DT_KEY, rec) and rec.get("bl"):
				n = blCount(rec["bl"])
				ok = n == M.numPlots()
				note = "baseline covers %d plots of %d" % (n, M.numPlots())
				if ok:
					b = blDecode(rec["bl"], n)
					good = 0
					for j in range(n):
						p = M.plotByIndex(j)
						if int(p.getPlotType()) == b[0][j] and p.getTerrainType() == b[2][j]:
							good += 1
					note = note + "; %d agree with the live map in plot type and terrain" % good
					hp = hdrParts(rec.get("hdr") or "HzDT1H:") or []
					d = {}
					for k, v in hp:
						d[k] = v
					if rec.get("hdr") and int(d.get("W", -1)) != M.getGridWidth():
						ok = False
						note = note + "; header width %s" % d.get("W")
				out.append((DT_KEY, n, ok, note))
			rec = _get(SW_KEY)
			if _active(SW_KEY, rec):
				ok, note = liveSunward(rec.get("sun"), M)
				out.append((SW_KEY, len(rec.get("sun") or []), ok, note))
			rec = _get(WW_KEY)
			if _active(WW_KEY, rec):
				n = 0
				for lst in (rec.get("w") or {}).values():
					n += len(lst)
				out.append((WW_KEY, n, True, "%d works recorded" % n))
			for name in RECORDS:
				if name in own["done"]:
					out.append((name + " flag", own["done"][name][1], True, "remapped on turn %d" % own["done"][name][0]))
	except:
		out.append(("audit", 0, False, _log("audit")))
	lastReport[:] = [("audit", out)]
	return out

# ---------------------------------------------------------------------------------------------------------- after the painting


def _earthIds():
	try:
		import HzDeepTimeRules
		names = HzDeepTimeRules.EARTH_TERRAINS
	except:
		names = ()
	ok = {}
	for n in names:
		ok["TERRAIN_" + n] = 1
	out = {}
	for t in range(GC.getNumTerrainInfos()):
		if GC.getTerrainInfo(t).getType() in ok:
			out[t] = 1
	return out


def _freeForUs(M, p):
	"""Rule 11: never a city plot, a plot beside a city, an owned or improved plot or a plot under a unit (the
	improvement test: review 16.1, REVIEW_161 R1)."""
	if p.isCity() or p.getOwner() >= 0 or p.getImprovementType() >= 0 or p.getNumUnits() > 0:
		return False
	x = p.getX()
	y = p.getY()
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			q = M.plot(x + dx, y + dy)
			if q is not None and not q.isNone() and q.isCity():
				return False
	return True


def afterPaint():
	"""After HzGrow's painting: Deep Time's frozen baseline takes the painted space plots and the new columns;
	Earthworks' body scan starts again; the round-16 record (no field, no quarry) searches the new Sun. May be called
	again (after a retry that painted pending plots). [(record, entries, ok, note)]; never raises."""
	out = []
	try:
		out = _afterPaint()
	except:
		out.append(("afterPaint", 0, False, _log("afterPaint")))
	lastReport[:] = [("afterPaint", out)]
	for r in out:
		_say("after the painting - %s: %d, %s - %s" % (r[0], r[1], r[2] and "ok" or "NOT OK", r[3]))
	return out


def _afterPaint():
	own = _own()
	grid = own.get("grid")
	if grid is None:
		return [("grid", 0, False, "remapAll has not run in this game")]
	M = GC.getMap()
	G = Grid(grid[0], grid[1], grid[2])
	out = []
	# Sunward FIRST (its old berths go before Deep Time re-freezes the space plots): once - drop the Sun caches so the
	# new Sun is found; the old ring's berths go (rule 11)
	try:
		rec = _get(SW_KEY)
		if not _active(SW_KEY, rec):
			out.append((SW_KEY, 0, True, "no active record"))
		elif SW_KEY not in own["done"]:
			out.append((SW_KEY, 0, False, "not remapped yet - not reset"))
		elif own.get("swReset"):
			out.append((SW_KEY, 0, True, "reset before"))
		elif rec.get("f") or rec.get("q"):
			out.append((SW_KEY, 0, False, "the record holds fields or quarries - not reset"))
		else:
			nGone = 0
			iBerth = -1
			for k in range(GC.getNumFeatureInfos()):
				if GC.getFeatureInfo(k).getType() == "FEATURE_HZ_SW_BERTH":
					iBerth = k
			if iBerth >= 0:
				for j in rec.get("ring") or []:
					p = M.plotByIndex(j)
					if p.getFeatureType() == iBerth and _freeForUs(M, p):
						p.setFeatureType(-1, -1)
						nGone += 1
			rec.update({"scan": 0, "sun": [], "ring": [], "qp": [], "c": [0, 0], "sd": 0, "n": 0, "st": 0, "lk": 0,
				"wt": -1})
			_set(SW_KEY, rec)
			own["swReset"] = _turn()
			out.append((SW_KEY, nGone, True, "the search for the Sun starts again; %d old berths removed" % nGone))
	except:
		out.append((SW_KEY, 0, False, _log("afterPaint sunward")))
	# Deep Time: re-freeze every plot outside Earth (space: the climate never changes it) and every new plot
	try:
		rec = _get(DT_KEY)
		if not _active(DT_KEY, rec) or not rec.get("bl"):
			out.append((DT_KEY, 0, True, "no frozen baseline"))
		elif DT_KEY not in own["done"]:
			out.append((DT_KEY, 0, False, "not remapped yet - nothing re-frozen"))
		else:
			n = M.numPlots()
			b = blDecode(rec["bl"], n)
			if b is None:
				raise _Bad("deeptime: the baseline does not fit the map (remapped?)")
			earth = _earthIds()
			if not earth:
				raise _Bad("deeptime: no Earth terrain known - nothing re-frozen")
			pt, river, ter, feat = [list(x) for x in b]
			nChanged = 0
			W = G.nw
			for j in range(n):
				x = j % W
				p = M.plotByIndex(j)
				t = p.getTerrainType()
				if x < G.ow and (ter[j] in earth or t in earth):
					continue
				r = 0
				if p.isRiverSide():
					r = 1
				v = (int(p.getPlotType()), r, t, p.getFeatureType())
				if (pt[j], river[j], ter[j], feat[j]) != v:
					pt[j], river[j], ter[j], feat[j] = v
					nChanged += 1
			if nChanged:
				rec["bl"] = blEncode(pt, river, ter, feat)
				_set(DT_KEY, rec)
			out.append((DT_KEY, nChanged, True, "%d space or new plots re-frozen from the painted map" % nChanged))
	except _Bad, e:
		out.append((DT_KEY, 0, False, str(e)))
	except:
		out.append((DT_KEY, 0, False, _log("afterPaint deeptime")))
	# Earthworks: the bodies are found again (Venus moved; Mars and the Moon under their new indices)
	try:
		rec = _get(WW_KEY)
		sol = None
		if isinstance(rec, dict):
			sol = rec.get("sol")
		if not isinstance(sol, dict):
			out.append((WW_KEY, 0, True, "no Sol part"))
		else:
			sol["b"] = {}
			sol["cur"] = 0
			_set(WW_KEY, rec)
			out.append((WW_KEY, 1, True, "the body scan starts again"))
	except:
		out.append((WW_KEY, 0, False, _log("afterPaint worldwright")))
	own.setdefault("after", []).append(_turn())
	_set(RECORD_KEY, own)
	_resetModules()
	order = {}
	for k in range(len(RECORDS)):
		order[RECORDS[k]] = k
	out.sort(lambda a, b: cmp(order.get(a[0], -1), order.get(b[0], -1)))
	return out


def done():
	"""True when every record is remapped and afterPaint ran at least once."""
	try:
		own = _own()
		for name in RECORDS:
			if name not in own["done"]:
				return False
		return bool(own.get("after"))
	except:
		return False
