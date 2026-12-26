## HzDeepTimeRules.py - Horizons round 13 "Deep Time": the pure climate rules of the Earth map.
##
## Shared by the map script (PrivateMaps\C2C_Sol.py revision 4, the glacial pass at the end of afterGeneration)
## and the run time (Contrib\HzDeepTime.py). Python 2.4 and Python 3; no imports, no engine calls, ints only;
## every result is sorted, so the game's interpreter and an offline Python 3 give the same answer.
## API: content\r13\INTERFACE_DT_DM.md. Design: content\r13\research\MAP_ICEAGE.md, DECISIONS_R13.md 6, 7, 9, 10.

VERSION = 1
BIG = 1000000
PEAK = 0
HILLS = 1
LAND = 2
OCEAN = 3

# set G2L + shelf rule S3 (MAP_ICEAGE C1 / B2); degrees are nominal degrees x 10 (disc edge = 90)
PARAMS = {
	"shift10": 180,			# cold lines move this far equatorwards at cold 1000 (decision 29; was 135)
	"lobe10": 40,			# plus or minus this much per column (lobed margins)
	"steppe10": 80,			# cold-steppe belt below the new taiga line
	"peak10": 350,			# peaks are iced from here at cold 1000 (rising to the ice line at cold 0)
	"seaice10": 300,		# sea ice on polar water poleward of 90 - this x cold
	"iceRag": 16,			# patch 13.1 h: the sea-ice edge moves by up to the disc radius / this (half rows) ...
	"iceRagCols": 5,		# ... by a noise with one node every this many columns (plus one half row of jitter)
	"pluvialLo10": 280,
	"pluvialHi10": 450,
	"pluvialMax": 4,		# largest arid clusters that become pluvial lakes
	"pluvialFull": 500,		# whole lake while cold >= this ...
	"pluvialCore": 250,		# ... its core (>= 3 lake neighbours) while cold >= this
	"tropics10": 200,		# dry tropics: jungle below this latitude ...
	"dryTropics": 33,		# ... this percent x cold becomes savanna
	"greenLo10": 100,		# green subtropics (green dial): arid plots between these latitudes
	"greenHi10": 300,
	"shelfK1": 2,			# shelf pass 1: sea plot with >= this many land neighbours
	"shelfK2": 5,			# shelf pass 2 on the result of pass 1
	"shelfGap": 3,			# straits up to this many plots are bridged ...
	"shelfMinArea": 8,		# ... between land areas of at least this size
	"steppeCut": 60,		# percent of vegetation features removed in the steppe belt
	"jagged": 24,			# percent of cold hills that get jagged terrain
	"treeline": 50,			# percent of tundra turned taiga by a warm epoch that gets forest
}

# decision 10: (id, cold, sea, green, tech column)
STATES = (
	("T0", 1000, 1000, 0, 0),
	("T1", 700, 750, 0, 6),
	("T2", 850, 750, 0, 9),
	("T3", 400, 400, 1, 12),
	("T4", 200, 0, 1, 15),
	("T5", 0, 0, 1, 18),
)

EARTH_TERRAINS = ("GRASSLAND", "LUSH", "PLAINS", "BARREN", "ROCKY", "BADLAND", "JAGGED", "DESERT", "SCRUB", "DUNES",
	"SALT_FLATS", "TAIGA", "TUNDRA", "PERMAFROST", "ICE", "MARSH", "MUDDY", "COAST", "COAST_POLAR", "COAST_TROPICAL",
	"OCEAN", "OCEAN_POLAR", "OCEAN_TROPICAL", "SEA", "SEA_POLAR", "SEA_TROPICAL", "COAST_DEEP", "COAST_DEEP_POLAR",
	"COAST_DEEP_TROPICAL", "SEA_DEEP", "SEA_DEEP_POLAR", "SEA_DEEP_TROPICAL", "TRENCH", "TRENCH_POLAR",
	"TRENCH_TROPICAL", "LAKE_SHORE", "LAKE", "HZ_SHELF")

_EARTH = {}
for _n in EARTH_TERRAINS:
	_EARTH[_n] = 1

COLD = {"ICE": 4, "PERMAFROST": 3, "TUNDRA": 2, "TAIGA": 1}
CANON = {1: "TAIGA", 2: "TUNDRA", 3: "PERMAFROST", 4: "ICE"}
WET = {"LUSH": "GRASSLAND", "MUDDY": "PLAINS", "MARSH": "PLAINS"}
GREEN = {"DESERT": "SCRUB", "DUNES": "DESERT", "SCRUB": "PLAINS", "BARREN": "SCRUB", "SALT_FLATS": "MARSH"}
DRIER = {"LUSH": "GRASSLAND", "GRASSLAND": "PLAINS", "PLAINS": "SCRUB", "SCRUB": "DESERT", "DESERT": "DUNES",
	"MUDDY": "PLAINS", "MARSH": "MUDDY", "BARREN": "DESERT"}
ARID = {"DESERT": 1, "DUNES": 1, "SALT_FLATS": 1, "SCRUB": 1, "BARREN": 1, "BADLAND": 1}
ARIDITY = {"DUNES": 6, "DESERT": 5, "SALT_FLATS": 5, "BADLAND": 4, "BARREN": 4, "SCRUB": 3, "PLAINS": 2,
	"GRASSLAND": 1, "LUSH": 0, "MUDDY": 0, "MARSH": 0}
VEG = ("FOREST", "FOREST_ANCIENT", "FOREST_YOUNG", "FOREST_BURNT", "JUNGLE", "BAMBOO", "SAVANNA", "VERY_TALL_GRASS",
	"SWAMP", "FLOOD_PLAINS", "CACTUS", "OASIS", "PEAT_BOG")
WATER_FAMILY = ("COAST", "SEA", "OCEAN")


def _short(s, prefix):
	if s[:len(prefix)] == prefix:
		return s[len(prefix):]
	return s


def h100(i, salt):
	"deterministic 0..99 per plot and salt (no RNG: every stage must give the same answer)"
	v = (i * 2654435761 + salt * 40503) & 0xFFFFFFFF
	return int((v >> 13) % 100)


def nz(ctx, i):
	"""patch 16.1: the plot's noise index - its index on the grid the game began with (header "nw"; the same as i
	unless the map grew east, engine rebuilt19), so a grown map keeps every plot's noise and so its targets."""
	W = ctx["W"]
	return (i // W) * ctx.get("NW", W) + i % W


def iceNoise(ctx, i, amp):
	"""patch 13.1 h: how far (half rows, -amp..+amp+1) the sea-ice edge moves at this plot. Value noise along the
	columns (a node every iceRagCols columns, linear in between, its own nodes per hemisphere) plus one half row of
	jitter per plot. A pure function of the plot's coordinates and the map's frame - no random draw, no seed - so the
	map script and every load of the run time give the same answer."""
	if amp <= 0:
		return 0
	C = ctx["P"]["iceRagCols"]
	x = i % ctx["W"]
	k = x // C
	f = x % C
	salt = 61 + ctx["hemi"][i]
	v = (h100(k, salt) * (C - f) + h100(k + 1, salt) * f) // C
	return ((v - 50) * amp) // 50 + h100(nz(ctx, i), 67) % 3 - 1


def _openWater(ctx, i, isLand):
	"patch 13.1 g: no neighbour is land (an open lead of water keeps the coastline visible beside sea ice)"
	for k in ctx["nb"][i]:
		if isLand(k):
			return 0
	return 1


def isin(d):
	"sin of integer degrees x 1000 (Bhaskara I, integer arithmetic, error < 2 permille)"
	d = d % 360
	s = 1
	if d >= 180:
		d = d - 180
		s = -1
	p = d * (180 - d)
	return s * ((4000 * p) // (40500 - p))


class _Names(object):
	def __init__(self, terrainNames, featureNames):
		self.tn = [_short(n, "TERRAIN_") for n in terrainNames]
		self.fn = [_short(n, "FEATURE_") for n in featureNames]
		self.tid = {}
		for k in range(len(self.tn)):
			self.tid[self.tn[k]] = k
		self.fid = {}
		for k in range(len(self.fn)):
			self.fid[self.fn[k]] = k

	def t(self, name):
		return self.tid.get(name, -1)

	def f(self, name):
		return self.fid.get(name, -1)

	def tname(self, t):
		if t < 0 or t >= len(self.tn):
			return ""
		return self.tn[t]

	def fname(self, f):
		if f < 0 or f >= len(self.fn):
			return ""
		return self.fn[f]


# ------------------------------------------------------------------ grid helpers

def _neighbours(W, H, wrapX, wrapY):
	nb = []
	for i in range(W * H):
		x = i % W
		y = i // W
		l = []
		for dy in (-1, 0, 1):
			for dx in (-1, 0, 1):
				if dx == 0 and dy == 0:
					continue
				xx = x + dx
				yy = y + dy
				if wrapX:
					xx = xx % W
				if wrapY:
					yy = yy % H
				if xx < 0 or yy < 0 or xx >= W or yy >= H:
					continue
				l.append(yy * W + xx)
		nb.append(l)
	return nb


def _cardinal(ctx, i):
	W = ctx["W"]
	H = ctx["H"]
	x = i % W
	y = i // W
	out = []
	for (dx, dy) in ((0, 1), (1, 0), (0, -1), (-1, 0)):
		xx = x + dx
		yy = y + dy
		if ctx["wrapX"]:
			xx = xx % W
		if ctx["wrapY"]:
			yy = yy % H
		if xx < 0 or yy < 0 or xx >= W or yy >= H:
			continue
		out.append(yy * W + xx)
	return out


def _components(nb, members):
	"8-connected components of the plots in `members` (a dict); returns (plot -> component, sizes)"
	comp = {}
	sizes = []
	keys = list(members.keys())
	keys.sort()
	for i in keys:
		if i in comp:
			continue
		c = len(sizes)
		comp[i] = c
		stack = [i]
		n = 0
		while stack:
			j = stack.pop()
			n = n + 1
			for k in nb[j]:
				if k in members and not k in comp:
					comp[k] = c
					stack.append(k)
		sizes.append(n)
	return comp, sizes


def earthZone(grid, terrainNames):
	ok = {}
	for n in EARTH_TERRAINS:
		ok[n] = 1
	out = []
	for t in grid["ter"]:
		if t >= 0 and t < len(terrainNames) and _short(terrainNames[t], "TERRAIN_") in ok:
			out.append(1)
		else:
			out.append(0)
	return out


# ------------------------------------------------------------------ prepare

def prepare(grid, terrainNames, featureNames, featOk=None, frame=None, oceanMin=26, header=None, stored=None, lock=None):
	N = _Names(terrainNames, featureNames)
	W = grid["W"]
	H = grid["H"]
	n = W * H
	pt = grid["pt"]
	ter = grid["ter"]
	feat = grid["feat"]
	zone = grid["zone"]
	river = grid.get("river") or [0] * n
	ctx = {"N": N, "W": W, "H": H, "wrapX": grid.get("wrapX", 0), "wrapY": grid.get("wrapY", 0), "pt": pt,
		"ter": ter, "feat": feat, "zone": zone, "river": river, "featOk": featOk, "P": PARAMS}
	nb = _neighbours(W, H, ctx["wrapX"], ctx["wrapY"])
	ctx["nb"] = nb
	# patch 16.1 (Sun room): the plot noise is a function of the plot's index on the grid the game began with
	ctx["NW"] = W
	if header and header.get("nw", 0) > 0:
		ctx["NW"] = header["nw"]

	# baseline lakes: water areas smaller than the ocean minimum (CvArea::isLake)
	water = {}
	for i in range(n):
		if pt[i] == OCEAN:
			water[i] = 1
	comp, sizes = _components(nb, water)
	lake = [0] * n
	for i in water.keys():
		if sizes[comp[i]] < oceanMin:
			lake[i] = 1
	ctx["lake"] = lake
	ctx["oceanMin"] = oceanMin

	# Earth frame: equator row x 2, disc radius in rows x 2
	if header:
		frame = (header["cy2"], header["R2"])
	if not frame:
		lo = H
		hi = -1
		for i in range(n):
			if zone[i]:
				y = i // W
				if y < lo:
					lo = y
				if y > hi:
					hi = y
		if hi < 0:
			lo = 0
			hi = H - 1
		frame = (lo + hi, hi - lo + 1)
	cy2 = int(frame[0])
	R2 = max(1, int(frame[1]))
	ctx["cy2"] = cy2
	ctx["R2"] = R2
	A = [0] * n
	hemi = [0] * n
	for i in range(n):
		d = 2 * (i // W) - cy2
		if d > 0:
			hemi[i] = 1
		A[i] = abs(d)
	ctx["a"] = A
	ctx["hemi"] = hemi

	# cold lines per hemisphere (taiga, tundra, permafrost, ice) in half rows from the equator
	if header:
		lines = [list(header["lines"][0:4]), list(header["lines"][4:8])]
	else:
		lines = _measureLines(ctx)
	ctx["lines"] = lines
	ctx["coldOK"] = int(lines[0][3] < BIG or lines[1][3] < BIG or lines[0][1] < BIG or lines[1][1] < BIG)
	if ctx["wrapY"]:
		ctx["coldOK"] = 0	# a map that wraps north-south has no poles: cold rows do nothing there (review DT note 8)

	# lobe phases: from the header, or a hash of the baseline (no RNG)
	if header:
		ctx["phase"] = (header["ph1"], header["ph2"])
	else:
		s = 0
		for i in range(n):
			if zone[i]:
				s = (s + (i + 1) * (pt[i] + 1)) % 1000003
		ctx["phase"] = (s % 360, (s // 360) % 360)

	# locks: natural wonders and their neighbours, plus the caller's
	locked = {}
	for i in range(n):
		f = feat[i]
		if f >= 0 and N.fname(f)[:6] == "PLATY_":
			locked[i] = 1
			for k in nb[i]:
				locked[k] = 1
	if lock:
		for i in lock:
			locked[i] = 1
	ctx["locked"] = locked

	# shelf (S3) with drowning keys
	if stored is not None:
		shelf = {}
		for i in stored.keys():
			k = stored[i][6]
			if k > 0:
				shelf[i] = k
	else:
		shelf = _shelf(ctx)
	order = [(shelf[i], h100(nz(ctx, i), 7), i) for i in shelf.keys()]
	order.sort()
	ctx["shelfOrder"] = [x[2] for x in order]
	ctx["shelf"] = shelf

	# pluvial lakes
	if header:
		pl = list(header["pluvial"])
	else:
		pl = _pluvial(ctx)
	pd = {}
	for i in pl:
		pd[i] = 1
	ctx["pluvial"] = pd
	core = {}
	for i in pl:
		c = 0
		for k in nb[i]:
			if k in pd:
				c = c + 1
		core[i] = c
	ctx["pluvialNb"] = core

	# aridity score: arid Earth land neighbours of each Earth land plot
	arid = [0] * n
	for i in range(n):
		if zone[i] and pt[i] != OCEAN and N.tname(ter[i]) in ARID:
			arid[i] = 1
	score = [0] * n
	for i in range(n):
		if zone[i] and pt[i] != OCEAN:
			c = 0
			for k in nb[i]:
				c = c + arid[k]
			score[i] = c
	ctx["arid"] = arid
	ctx["score"] = score
	return ctx


def hr(ctx, d10):
	"nominal degrees x 10 -> half rows"
	return (d10 * ctx["R2"] + 450) // 900


def _measureLines(ctx):
	"for each hemisphere and each half-row distance the majority cold family of the land there; made monotone poleward"
	N = ctx["N"]
	n = ctx["W"] * ctx["H"]
	R = 0
	for i in range(n):
		if ctx["zone"][i] and ctx["a"][i] > R:
			R = ctx["a"][i]
	counts = [[[0, 0, 0, 0, 0] for a in range(R + 1)], [[0, 0, 0, 0, 0] for a in range(R + 1)]]
	for i in range(n):
		if not ctx["zone"][i] or ctx["pt"][i] == OCEAN:
			continue
		nm = N.tname(ctx["ter"][i])
		if nm == "JAGGED" or nm == "HZ_SHELF":
			continue
		counts[ctx["hemi"][i]][ctx["a"][i]][COLD.get(nm, 0)] += 1
	lines = []
	for h in (0, 1):
		band = []
		cur = 0
		for a in range(R + 1):
			c = counts[h][a]
			best = -1
			bk = 0
			for k in range(5):
				if c[k] > best:
					best = c[k]
					bk = k
			if best > 0 and bk > cur:
				cur = bk
			band.append(cur)
		l = []
		for k in (1, 2, 3, 4):
			v = BIG
			for a in range(R + 1):
				if band[a] >= k:
					v = a
					break
			l.append(v)
		lines.append(l)
	# a hemisphere without a measured line borrows the other one's
	for k in range(4):
		if lines[0][k] >= BIG and lines[1][k] < BIG:
			lines[0][k] = lines[1][k]
		if lines[1][k] >= BIG and lines[0][k] < BIG:
			lines[1][k] = lines[0][k]
	# keep them ordered
	for h in (0, 1):
		for k in (1, 2, 3):
			if lines[h][k] < lines[h][k - 1]:
				lines[h][k] = lines[h][k - 1]
	return lines


def _isLand(ctx, i):
	return ctx["zone"][i] and ctx["pt"][i] != OCEAN


def _shelf(ctx):
	P = ctx["P"]
	nb = ctx["nb"]
	pt = ctx["pt"]
	zone = ctx["zone"]
	lake = ctx["lake"]
	locked = ctx["locked"]
	n = ctx["W"] * ctx["H"]
	out = {}

	def cand(i):
		return zone[i] == 2 and pt[i] == OCEAN and not lake[i] and not i in locked

	for i in range(n):
		if not cand(i):
			continue
		c = 0
		for k in nb[i]:
			if _isLand(ctx, k):
				c = c + 1
		if c >= P["shelfK1"]:
			out[i] = 10 - c
	if P["shelfK2"]:
		for i in range(n):
			if not cand(i) or i in out:
				continue
			c = 0
			for k in nb[i]:
				if _isLand(ctx, k) or k in out:
					c = c + 1
			if c >= P["shelfK2"]:
				out[i] = 1
	# bridges: straits of up to shelfGap plots between land areas of at least shelfMinArea plots
	land = {}
	for i in range(n):
		if _isLand(ctx, i):
			land[i] = 1
	comp, sizes = _components(nb, land)
	gap = P["shelfGap"]
	W = ctx["W"]
	H = ctx["H"]
	best = {}
	keys = list(land.keys())
	keys.sort()
	for i in keys:
		x = i % W
		y = i // W
		for dy in range(-gap - 1, gap + 2):
			for dx in range(-gap - 1, gap + 2):
				xx = x + dx
				yy = y + dy
				if xx < 0 or yy < 0 or xx >= W or yy >= H:
					continue
				j = yy * W + xx
				if j <= i or not j in land or comp[j] == comp[i]:
					continue
				a = comp[i]
				b = comp[j]
				if a > b:
					a = comp[j]
					b = comp[i]
				d = max(abs(dx), abs(dy))
				if not (a, b) in best or d < best[(a, b)][0]:
					best[(a, b)] = (d, i, j)
	pairs = list(best.keys())
	pairs.sort()
	for (a, b) in pairs:
		(d, i, j) = best[(a, b)]
		if d - 1 > gap or d < 2 or sizes[a] < P["shelfMinArea"] or sizes[b] < P["shelfMinArea"]:
			continue
		x0 = i % W
		y0 = i // W
		x1 = j % W
		y1 = j // W
		m = max(abs(x1 - x0), abs(y1 - y0))
		for s in range(1, m):
			# rounded to nearest, ties away from zero (integer arithmetic)
			x = x0 + _rdiv((x1 - x0) * s, m)
			y = y0 + _rdiv((y1 - y0) * s, m)
			p = y * W + x
			if cand(p):
				out[p] = 20 + (d - 1)
	return out


def _rdiv(a, b):
	"a / b rounded to nearest, halves away from zero, b > 0"
	if a >= 0:
		return (2 * a + b) // (2 * b)
	return -((2 * (-a) + b) // (2 * b))


def _pluvial(ctx):
	P = ctx["P"]
	N = ctx["N"]
	nb = ctx["nb"]
	lo = hr(ctx, P["pluvialLo10"])
	hi = hr(ctx, P["pluvialHi10"])
	n = ctx["W"] * ctx["H"]
	pts = {}
	for i in range(n):
		if ctx["zone"][i] != 2 or ctx["pt"][i] == OCEAN or ctx["pt"][i] == PEAK:
			continue
		if not N.tname(ctx["ter"][i]) in ARID or ctx["river"][i] or i in ctx["locked"]:
			continue
		if ctx["a"][i] < lo or ctx["a"][i] > hi:
			continue
		salt = 0
		for k in nb[i]:
			if ctx["pt"][k] == OCEAN and not ctx["lake"][k]:
				salt = 1
		if salt:
			continue
		pts[i] = 1
	comp, sizes = _components(nb, pts)
	groups = {}
	for i in pts.keys():
		groups.setdefault(comp[i], []).append(i)
	cl = []
	for c in groups.keys():
		g = groups[c]
		g.sort()
		if len(g) >= 3:
			cl.append((-len(g), g[0], g))
	cl.sort()
	out = []
	for (ng, first, g) in cl[:P["pluvialMax"]]:
		if len(g) > 6:
			gd = {}
			for i in g:
				gd[i] = 1
			g2 = []
			for i in g:
				c = 0
				for k in nb[i]:
					if k in gd:
						c = c + 1
				if c >= 2:
					g2.append(i)
			g = g2
		out.extend(g)
	out.sort()
	return out


# ------------------------------------------------------------------ the state

def _lobe(ctx, x):
	p1, p2 = ctx["phase"]
	return (600 * isin((360 * x) // 23 + p1) + 400 * isin((360 * x) // 9 + p2)) // 1000


def _shiftAt(ctx, cold, x):
	P = ctx["P"]
	return (hr(ctx, P["shift10"]) * cold) // 1000 + (hr(ctx, P["lobe10"]) * cold * _lobe(ctx, x)) // 1000000


def _band(ctx, i, s):
	L = ctx["lines"][ctx["hemi"][i]]
	a = ctx["a"][i]
	k = 0
	for v in L:
		if v < BIG and a >= v - s:
			k = k + 1
	return k


def _fam(ctx, i, t):
	nm = ctx["N"].tname(t)
	if nm == "JAGGED":
		return max(1, _band(ctx, i, 0))
	return COLD.get(nm, 0)


def _ok(ctx, f, t):
	if f < 0:
		return 1
	fo = ctx["featOk"]
	if fo is None or not f in fo:
		return 1
	return int(t in fo[f])


def _canon(ctx, k, pt, i):
	N = ctx["N"]
	if k <= 2 and pt == HILLS and h100(nz(ctx, i), 0) < ctx["P"]["jagged"] and N.t("JAGGED") >= 0:
		return N.t("JAGGED")
	return N.t(CANON[k])


def _variant(ctx, t, family):
	"the same water climate variant of another family: OCEAN_POLAR -> COAST_POLAR"
	N = ctx["N"]
	nm = N.tname(t)
	for fam in WATER_FAMILY:
		if nm == fam or nm[:len(fam) + 1] == fam + "_":
			v = N.t(family + nm[len(fam):])
			if v >= 0:
				return v
			return t
	return t


def _waterFamily(ctx, t):
	nm = ctx["N"].tname(t)
	for fam in WATER_FAMILY:
		if nm == fam or nm[:len(fam) + 1] == fam + "_":
			if nm[len(fam):] in ("", "_POLAR", "_TROPICAL"):
				return fam
	return ""


def _climate(ctx, t, suffix):
	"the climate variant (suffix '', '_POLAR' or '_TROPICAL') of a salt-water terrain; t itself if there is none"
	N = ctx["N"]
	nm = N.tname(t)
	if nm in ("LAKE", "LAKE_SHORE") or not nm in _EARTH:
		return t
	for sfx in ("_POLAR", "_TROPICAL"):
		if nm[-len(sfx):] == sfx:
			nm = nm[:-len(sfx)]
	v = N.t(nm + suffix)
	if v < 0 or not (nm + suffix) in _EARTH:
		return t
	return v


def shelfKey(ctx, i):
	"the drowning key of a shelf plot (0 = not shelf); lower keys drown first"
	return ctx["shelf"].get(i, 0)


def polarRows(ctx, cold):
	"the rows whose salt water the state at this cold value turns polar beyond the Holocene polar rows"
	cold = max(0, min(1000, int(cold)))
	if cold <= 0:
		return []
	seaThr = hr(ctx, 900 - (ctx["P"]["seaice10"] * cold) // 1000)
	out = []
	for y in range(ctx["H"]):
		if abs(2 * y - ctx["cy2"]) > seaThr and abs(2 * y - ctx["cy2"]) <= ctx["R2"]:
			out.append(y)
	return out


def state(ctx, cold, sea, green):
	N = ctx["N"]
	P = ctx["P"]
	W = ctx["W"]
	nb = ctx["nb"]
	pt = ctx["pt"]
	ter = ctx["ter"]
	feat = ctx["feat"]
	zone = ctx["zone"]
	locked = ctx["locked"]
	A = ctx["a"]
	n = W * ctx["H"]
	out = {}
	cold = max(0, min(1000, int(cold)))
	sea = max(0, min(1000, int(sea)))
	green = int(green)

	def put(i, p, t, f):
		if (p, t, f) != (pt[i], ter[i], feat[i]):
			out[i] = (p, t, f)

	# the dry shelf: the plots with the highest drowning keys stay dry longest
	order = ctx["shelfOrder"]
	ndry = (len(order) * sea + 500) // 1000
	dry = {}
	for i in order[len(order) - ndry:]:
		dry[i] = 1
	tShelf = N.t("HZ_SHELF")
	if tShelf < 0:
		tShelf = N.t("GRASSLAND")
	tLake = N.t("LAKE_SHORE")
	fJungle = N.f("JUNGLE")
	fSavanna = N.f("SAVANNA")
	fIce = N.f("ICE")
	vegIds = {}
	for v in VEG:
		if N.f(v) >= 0:
			vegIds[N.f(v)] = 1
	peakThr = hr(ctx, P["peak10"] + ((630 - P["peak10"]) * (1000 - cold)) // 1000)
	tropics = hr(ctx, P["tropics10"])
	gLo = hr(ctx, P["greenLo10"])
	gHi = hr(ctx, P["greenHi10"])
	steppeW = (hr(ctx, P["steppe10"]) * cold) // 1000
	for i in range(n):
		if not zone[i] or i in locked:
			continue
		p0 = pt[i]
		t0 = ter[i]
		f0 = feat[i]
		if p0 == OCEAN and not i in dry:
			continue
		x = i % W
		s = _shiftAt(ctx, cold, x)
		nb_ = _band(ctx, i, s)
		if i in dry:
			if nb_ >= 3:
				put(i, LAND, N.t(CANON[nb_]), -1)
			else:
				put(i, LAND, tShelf, -1)
			continue
		a = A[i]
		taigaLine = ctx["lines"][ctx["hemi"][i]][0]
		# pluvial lakes follow the cold dial, below the new taiga line
		if i in ctx["pluvial"] and cold > 0 and a < taigaLine:
			if cold >= P["pluvialFull"] or (cold >= P["pluvialCore"] and ctx["pluvialNb"][i] >= 3):
				put(i, OCEAN, tLake, -1)
				continue
		fam = _fam(ctx, i, t0)
		t = t0
		f = f0
		if p0 == PEAK and cold > 0 and a >= peakThr and N.tname(t0) != "ICE":
			t = N.t("ICE")
		elif nb_ > fam:
			t = _canon(ctx, nb_, p0, i)
		elif nb_ == 0 and fam == 0:
			nm = N.tname(t0)
			if cold > 0 and steppeW > 0 and a >= taigaLine - s - steppeW and taigaLine < BIG:
				if nm in WET:
					t = N.t(WET[nm])
				if f0 in vegIds and h100(nz(ctx, i), 3) < P["steppeCut"]:
					f = -1
			elif cold > 0 and a < tropics and f0 == fJungle and f0 >= 0 and h100(nz(ctx, i), 5) < (P["dryTropics"] * cold) // 1000:
				if fSavanna >= 0 and _ok(ctx, fSavanna, t0):
					f = fSavanna
				else:
					f = -1
			elif green and a >= gLo and a < gHi and nm in GREEN:
				if nm == "SALT_FLATS" and p0 != PEAK and not ctx["river"][i] and _inland(ctx, i):
					put(i, OCEAN, tLake, -1)
					continue
				t = N.t(GREEN[nm])
		if t < 0:
			t = t0
		if t != t0 and not _ok(ctx, f, t):
			f = -1
		put(i, p0, t, f)

	# water next to new land becomes coast (and ocean next to new coast becomes sea); sea ice on polar water
	land = {}
	for i in dry.keys():
		land[i] = 1
	ring1 = {}
	for i in dry.keys():
		for k in nb[i]:
			if zone[k] and pt[k] == OCEAN and not k in dry and not ctx["lake"][k] and not k in locked:
				ring1[k] = 1
	ring2 = {}
	for k in ring1.keys():
		for j in nb[k]:
			if zone[j] and pt[j] == OCEAN and not j in dry and not j in ring1 and not ctx["lake"][j] and not j in locked:
				ring2[j] = 1
	seaThr = hr(ctx, 900 - (P["seaice10"] * cold) // 1000)
	amp = max(2, ctx["R2"] // P["iceRag"])

	def landHere(k):
		# land in this state: the dry shelf, every baseline land plot not turned to a lake
		if not zone[k]:
			return False		# space (TERRAIN_ORBIT plots are LAND typed) is not land here
		v = out.get(k)
		if v is None:
			return pt[k] != OCEAN
		return v[0] != OCEAN

	for i in range(n):
		if not zone[i] or pt[i] != OCEAN or i in dry or i in locked or ctx["lake"][i]:
			continue
		t = ter[i]
		f = feat[i]
		fam = _waterFamily(ctx, t)
		if i in ring1 and fam in ("SEA", "OCEAN"):
			t = _variant(ctx, t, "COAST")
		elif i in ring2 and fam == "OCEAN":
			t = _variant(ctx, t, "SEA")
		if cold > 0 and A[i] > seaThr + iceNoise(ctx, i, amp):
			# glacial polar seas reach further: the water takes its polar variant, and sea ice - its edge ragged
			# (patch 13.1 h), never on water beside land (patch 13.1 g)
			t = _climate(ctx, t, "_POLAR")
			if f < 0 and fIce >= 0 and N.tname(t)[-6:] == "_POLAR" and _ok(ctx, fIce, t) and _openWater(ctx, i, landHere):
				f = fIce
		put(i, OCEAN, t, f)
	return out


def _inland(ctx, i):
	for k in ctx["nb"][i]:
		if ctx["pt"][k] == OCEAN and not ctx["lake"][k]:
			return 0
	return 1


# ------------------------------------------------------------------ Act II margins

def margins(ctx, rows, dry):
	"Act II: cold offset in rows (-3..+3, + colder) and dry offset (-1..+2) against the baseline; clamped to those"
	N = ctx["N"]
	P = ctx["P"]
	W = ctx["W"]
	H = ctx["H"]
	nb = ctx["nb"]
	pt = ctx["pt"]
	ter = ctx["ter"]
	feat = ctx["feat"]
	zone = ctx["zone"]
	locked = ctx["locked"]
	n = W * H
	out = {}
	rows = max(-3, min(3, int(rows)))		# tested range (11 maps, 2026-12-05); a volcanic winter on L7 is +3
	dry = max(-1, min(2, int(dry)))
	s = 2 * rows
	fForest = N.f("FOREST")
	fFlood = N.f("FLOOD_PLAINS")
	fIce = N.f("ICE")
	tPlains = N.t("PLAINS")

	def put(i, p, t, f):
		if (p, t, f) != (pt[i], ter[i], feat[i]):
			out[i] = (p, t, f)

	if rows != 0 and ctx["coldOK"]:
		for i in range(n):
			if not zone[i] or pt[i] == OCEAN or i in locked:
				continue
			t0 = ter[i]
			f0 = feat[i]
			fam = _fam(ctx, i, t0)
			nb_ = _band(ctx, i, s)
			t = t0
			f = f0
			if rows > 0 and nb_ > fam:
				t = _canon(ctx, nb_, pt[i], i)
			elif rows < 0 and fam > nb_:
				if nb_ >= 1:
					t = N.t(CANON[nb_])
					if nb_ == 1 and fam == 2 and f0 < 0 and pt[i] != PEAK and fForest >= 0 and h100(nz(ctx, i), 11) < P["treeline"]:
						f = fForest
				else:
					t = _warmSample(ctx, i)
					if t < 0:
						t = tPlains
			if t < 0:
				t = t0
			if t != t0 and not _ok(ctx, f, t):
				f = -1
			put(i, pt[i], t, f)
		if rows > 0 and fIce >= 0:
			# sea ice: the outermost 2 x rows rows of polar water, the edge ragged, none beside land (patch 13.1 g, h)
			amax = 0
			for i in range(n):
				if zone[i] and pt[i] == OCEAN and ctx["a"][i] > amax:
					amax = ctx["a"][i]
			ampM = max(1, (max(2, ctx["R2"] // P["iceRag"]) * rows) // 3)

			def landBase(k):
				return zone[k] and pt[k] != OCEAN

			for i in range(n):
				if not zone[i] or pt[i] != OCEAN or i in locked or ctx["lake"][i] or feat[i] >= 0:
					continue
				if N.tname(ter[i])[-6:] == "_POLAR" and ctx["a"][i] > amax - 4 * rows + iceNoise(ctx, i, ampM) and \
					_ok(ctx, fIce, ter[i]) and _openWater(ctx, i, landBase):
					put(i, OCEAN, ter[i], fIce)
	if dry != 0:
		score = ctx["score"]
		for i in range(n):
			if i in out or not zone[i] or pt[i] == OCEAN or pt[i] == PEAK or i in locked:
				continue
			if _band(ctx, i, 0) != 0:
				continue
			nm = N.tname(ter[i])
			sc = score[i]
			steps = 0
			if dry > 0 and not ctx["arid"][i]:
				if sc >= 3:
					steps = 1
				if dry >= 2 and sc >= 2:
					steps = 1
				if dry >= 2 and sc >= 4:
					steps = 2
			elif dry > 0 and ctx["arid"][i] and dry >= 2 and sc >= 5:
				steps = 1
			if steps > 0:
				t = nm
				for k in range(steps):
					t = DRIER.get(t, t)
				tid = N.t(t)
				if tid < 0 or tid == ter[i]:
					continue
				f = feat[i]
				if not _ok(ctx, f, tid):
					f = -1
				if f < 0 and ctx["river"][i] and pt[i] == LAND and fFlood >= 0 and _ok(ctx, fFlood, tid):
					f = fFlood		# people gather on the rivers
				put(i, pt[i], tid, f)
			elif dry < 0 and ctx["arid"][i] and sc <= 1 and nm in GREEN and nm != "SALT_FLATS":
				tid = N.t(GREEN[nm])
				f = feat[i]
				if not _ok(ctx, f, tid):
					f = -1
				put(i, pt[i], tid, f)
	return out


def _warmSample(ctx, i):
	"the terrain of the nearest warm, non-arid land plot equatorwards in the same column (up to 10 rows)"
	W = ctx["W"]
	y = i // W
	step = -1
	if ctx["hemi"][i] == 0:
		step = 1
	for k in range(1, 11):
		yy = y + step * k
		if yy < 0 or yy >= ctx["H"]:
			break
		j = yy * W + i % W
		if ctx["zone"][j] and ctx["pt"][j] != OCEAN and ctx["pt"][j] != PEAK:
			nm = ctx["N"].tname(ctx["ter"][j])
			if COLD.get(nm, 0) == 0 and nm != "JAGGED" and not nm in ARID and nm != "HZ_SHELF":
				return ctx["ter"][j]
	return -1


def world(ctx, cold, sea, green, rows=0, dry=0):
	S = state(ctx, cold, sea, green)
	if rows or dry:
		M = margins(ctx, rows, dry)
		keys = list(M.keys())
		keys.sort()
		for i in keys:
			if not i in S:
				S[i] = M[i]
	return S


# ------------------------------------------------------------------ playing a change out

def target(ctx, S, i):
	v = S.get(i)
	if v is None:
		return (ctx["pt"][i], ctx["ter"][i], ctx["feat"][i])
	return v


def _isLakeTerrain(ctx, t):
	return ctx["N"].tname(t) in ("LAKE", "LAKE_SHORE")


def diff(ctx, SA, SB):
	N = ctx["N"]
	A = ctx["a"]
	R2 = ctx["R2"]
	fIce = N.f("ICE")
	keys = {}
	for i in SA.keys():
		keys[i] = 1
	for i in SB.keys():
		keys[i] = 1
	keys = list(keys.keys())
	keys.sort()
	out = []
	drown = {}
	for i in keys:
		va = target(ctx, SA, i)
		vb = target(ctx, SB, i)
		if va == vb:
			continue
		(pa, ta, fa) = va
		(pb, tb, fb) = vb
		if pa == OCEAN and pb == OCEAN:
			if fb == fIce and fa != fIce and fIce >= 0:
				out.append((1, R2 - A[i], i, pb, tb, fb, "seaice+"))
			elif fa == fIce and fb != fIce and fIce >= 0:
				out.append((1, A[i], i, pb, tb, fb, "seaice-"))
			else:
				out.append((5, A[i], i, pb, tb, fb, "coast"))
		elif pa != OCEAN and pb != OCEAN:
			ca = _fam(ctx, i, ta)
			cb = _fam(ctx, i, tb)
			if cb > ca:
				out.append((1, R2 - A[i], i, pb, tb, fb, "freeze"))
			elif cb < ca:
				out.append((1, A[i], i, pb, tb, fb, "thaw"))
			else:
				ra = ARIDITY.get(N.tname(ta), 3)
				rb = ARIDITY.get(N.tname(tb), 3)
				if rb > ra:
					out.append((1, 8 - ctx["score"][i], i, pb, tb, fb, "dry"))
				elif rb < ra:
					out.append((1, ctx["score"][i], i, pb, tb, fb, "green"))
				else:
					out.append((1, A[i], i, pb, tb, fb, "veg"))
		elif pa == OCEAN:
			nbl = ctx["pluvialNb"].get(i, 0)
			if _isLakeTerrain(ctx, ta):
				out.append((2, nbl, i, pb, tb, fb, "lakedry"))
			else:
				out.append((2, A[i], i, pb, tb, fb, "emerge"))
		else:
			if _isLakeTerrain(ctx, tb):
				out.append((3, 8 - ctx["pluvialNb"].get(i, 0), i, pb, tb, fb, "lakefill"))
			else:
				drown[i] = 1
	if drown:
		# outside-in by cardinal steps from the salt water of state A
		dist = {}
		front = []
		dk = list(drown.keys())
		dk.sort()
		for i in dk:
			for k in _cardinal(ctx, i):
				(pk, tk, fk) = target(ctx, SA, k)
				if ctx["zone"][k] and pk == OCEAN and not ctx["lake"][k] and not _isLakeTerrain(ctx, tk):
					dist[i] = 1
					front.append(i)
					break
		while front:
			nxt = []
			for i in front:
				for k in _cardinal(ctx, i):
					if k in drown and not k in dist:
						dist[k] = dist[i] + 1
						nxt.append(k)
			nxt.sort()
			front = nxt
		for i in dk:
			(pb, tb, fb) = target(ctx, SB, i)
			out.append((4, dist.get(i, 1000), i, pb, tb, fb, "drown"))
	out.sort()
	return out


# ------------------------------------------------------------------ storage strings

def packPlot(pt, ter, feat, variety, bonus, improvement, shelfKey):
	return "HzDT1:%d,%d,%d,%d,%d,%d,%d" % (pt, ter, feat, variety, bonus, improvement, shelfKey)


def unpackPlot(s):
	if not s or s[:6] != "HzDT1:":
		return None
	try:
		v = [int(x) for x in s[6:].split(",")]
	except ValueError:
		return None
	if len(v) != 7:
		return None
	return tuple(v)


def packHeader(ctx):
	L = ctx["lines"][0] + ctx["lines"][1]
	parts = ["v=%d" % VERSION, "W=%d" % ctx["W"], "H=%d" % ctx["H"], "cy2=%d" % ctx["cy2"], "R2=%d" % ctx["R2"],
		"lines=%s" % ",".join([str(x) for x in L]), "ph1=%d" % ctx["phase"][0], "ph2=%d" % ctx["phase"][1],
		"oceanMin=%d" % ctx["oceanMin"]]
	pl = list(ctx["pluvial"].keys())
	pl.sort()
	parts.append("pluvial=%s" % ",".join([str(x) for x in pl]))
	if ctx.get("NW", ctx["W"]) != ctx["W"]:
		parts.append("nw=%d" % ctx["NW"])			# patch 16.1: a grown map keeps its plot noise
	return "HzDT1H:" + ";".join(parts)


def unpackHeader(s):
	if not s or s[:7] != "HzDT1H:":
		return None
	d = {}
	for part in s[7:].split(";"):
		if not "=" in part:
			continue
		k, v = part.split("=", 1)
		if k in ("lines", "pluvial"):
			if v:
				d[k] = [int(x) for x in v.split(",")]
			else:
				d[k] = []
		else:
			d[k] = int(v)
	if d.get("v") != VERSION or len(d.get("lines", [])) != 8:
		return None
	return d


def baseline(grid, stored):
	g = {}
	for k in grid.keys():
		g[k] = grid[k]
	for k in ("pt", "ter", "feat"):
		g[k] = list(grid[k])
	keys = list(stored.keys())
	keys.sort()
	for i in keys:
		v = stored[i]
		g["pt"][i] = v[0]
		g["ter"][i] = v[1]
		g["feat"][i] = v[2]
	return g
