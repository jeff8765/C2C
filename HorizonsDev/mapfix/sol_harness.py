# Offline harness for PrivateMaps/C2C_Sol.py (Python 3).
#
# The map script is exec'd UNMODIFIED (byte-for-byte source) against stub versions of the two modules it
# imports (CvPythonExtensions, CvMapGeneratorUtil).  The stubs implement just enough of the Civ4 API for the
# script's own geometry / plot-type masking / terrain-assignment / start-validity logic to run:
#   * CyMap: grid size, custom option, plot(x, y) -> plot stub (isWater / isPeak / getTerrainType)
#   * CyGlobalContext: getInfoTypeForString() backed by the REAL terrain XML (unknown names -> -1, like the DLL)
#   * mapRand.get(n, msg): seeded stream RNG
#   * MGU.FractalWorld / TerrainGenerator / FeatureGenerator / findStartingPlot / placeC2CBonuses: minimal stand-ins
# What is NOT emulated: the fractal (replaced by cheap value noise - only its Earth-disc mask matters here), the
# real Earth terrain generator, and every engine-side default (rivers, lakes, bonuses, goodies, normalisation).
import os
import sys
import math
import random
import types
import builtins
from collections import Counter, OrderedDict

from common import MOD, P2K, XMLT, SOL, parse, child_text, infos

PLOTS_PER_CELL = 4  # Assets/XML/Terrain/CIV4TerrainSettings.xml: iPlotsPerCellX/Y = 4 (engine multiplies getGridSize by this)
SIZE_NAMES = ["DUEL", "TINY", "SMALL", "STANDARD", "LARGE", "HUGE", "GIANT", "GIGANTIC"]


# ----------------------------------------------------------------------------------------------- terrain registry
def load_terrain_registry():
    names = []
    water = {}
    for path in (os.path.join(XMLT, "CIV4TerrainInfos.xml"), os.path.join(P2K, "P2K_CIV4TerrainInfos.xml")):
        root = parse(path)
        for ti in infos(root, "TerrainInfo"):
            t = child_text(ti, "Type")
            if t not in names:
                names.append(t)
            # C2C has no bWater tag; water terrains are the ones carrying iDistanceToLand
            water[t] = child_text(ti, "iDistanceToLand") is not None
    return names, water


TERRAIN_NAMES, TERRAIN_IS_WATER = load_terrain_registry()
TERRAIN_INDEX = dict((n, i) for (i, n) in enumerate(TERRAIN_NAMES))


# ----------------------------------------------------------------------------------------------- world state
class World(object):
    def __init__(self):
        self.W = 0
        self.H = 0
        self.option = 0
        self.worldSize = 3
        self.seed = 0
        self.plotTypes = []
        self.terrain = []
        self.rand = None
        self.unknown_names = []
        self.feature_base_calls = []
        self.valid_starts = None
        self.c2c_bonus_calls = 0
        self.script = None


WORLD = World()


class PlotTypes(object):
    PLOT_PEAK = 0
    PLOT_HILLS = 1
    PLOT_LAND = 2
    PLOT_OCEAN = 3
    NUM_PLOT_TYPES = 4


class WorldSizeTypes(object):
    NO_WORLDSIZE = -1
    WORLDSIZE_DUEL = 0
    WORLDSIZE_TINY = 1
    WORLDSIZE_SMALL = 2
    WORLDSIZE_STANDARD = 3
    WORLDSIZE_LARGE = 4
    WORLDSIZE_HUGE = 5
    WORLDSIZE_GIANT = 6
    WORLDSIZE_GIGANTIC = 7


class TerrainTypes(object):
    NO_TERRAIN = -1


class FeatureTypes(object):
    NO_FEATURE = -1


class MapRand(object):
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.calls = Counter()

    def get(self, n, msg=""):
        self.calls[msg] += 1
        return self.rng.randrange(n)


class PlotStub(object):
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def _pt(self):
        return WORLD.plotTypes[self.y * WORLD.W + self.x]

    def isWater(self):
        return self._pt() == PlotTypes.PLOT_OCEAN

    def isPeak(self):
        return self._pt() == PlotTypes.PLOT_PEAK

    def isHills(self):
        return self._pt() == PlotTypes.PLOT_HILLS

    def getTerrainType(self):
        return WORLD.terrain[self.y * WORLD.W + self.x]

    def getX(self):
        return self.x

    def getY(self):
        return self.y


class CyMap(object):
    def getGridWidth(self):
        return WORLD.W

    def getGridHeight(self):
        return WORLD.H

    def getCustomMapOption(self, i):
        assert i == 0
        return WORLD.option

    def getWorldSize(self):
        return WORLD.worldSize

    def plot(self, x, y):
        return PlotStub(x, y)

    def sPlot(self, x, y):
        return PlotStub(x, y)

    def plotNum(self, x, y):
        return y * WORLD.W + x

    def numPlots(self):
        return WORLD.W * WORLD.H

    def isWrapX(self):
        return bool(WORLD.script.getWrapX())

    def isWrapY(self):
        return bool(WORLD.script.getWrapY())


class CyGame(object):
    def getMapRand(self):
        return WORLD.rand


class CyGlobalContext(object):
    def getInfoTypeForString(self, name):
        idx = TERRAIN_INDEX.get(name, -1)
        if idx < 0:
            WORLD.unknown_names.append(name)
        return idx

    def getGame(self):
        return CyGame()

    def getMap(self):
        return CyMap()


def NiTextOut(msg):
    pass


def make_extensions_module():
    m = types.ModuleType("CvPythonExtensions")
    for (k, v) in dict(PlotTypes=PlotTypes, WorldSizeTypes=WorldSizeTypes, TerrainTypes=TerrainTypes,
                       FeatureTypes=FeatureTypes, CyMap=CyMap, CyGlobalContext=CyGlobalContext, CyGame=CyGame,
                       NiTextOut=NiTextOut, true=True, false=False).items():
        setattr(m, k, v)
    return m


# ----------------------------------------------------------------------------------------------- MGU stand-ins
def value_noise(W, H, cell, rng):
    gw = W // cell + 2
    gh = H // cell + 2
    g = [[rng.random() for _ in range(gw)] for _ in range(gh)]
    out = [0.0] * (W * H)
    for y in range(H):
        fy = y / float(cell)
        y0 = int(fy)
        ty = fy - y0
        for x in range(W):
            fx = x / float(cell)
            x0 = int(fx)
            tx = fx - x0
            a = g[y0][x0] * (1 - tx) + g[y0][x0 + 1] * tx
            b = g[y0 + 1][x0] * (1 - tx) + g[y0 + 1][x0 + 1] * tx
            out[y * W + x] = a * (1 - ty) + b * ty
    return out


class FractalWorld(object):
    """Stand-in for MGU.FractalWorld: value-noise continents; its own RNG stream (independent of mapRand) so
    plot types are identical for the original and the patched script at equal seed."""

    def __init__(self, fracXExp=-1, fracYExp=-1):
        self.map = CyMap()
        self.iNumPlotsX = WORLD.W
        self.iNumPlotsY = WORLD.H
        self.mapRand = WORLD.rand
        self.plotTypes = [PlotTypes.PLOT_OCEAN] * (WORLD.W * WORLD.H)
        self.fractal_initialised = False

    def initFractal(self, continent_grain=2, rift_grain=2, has_center_rift=True, invert_heights=False, polar=False):
        # the real method creates self.continentsFrac; the real generatePlotTypes() crashes without it
        self.fractal_initialised = True
        WORLD.init_fractal_calls = getattr(WORLD, 'init_fractal_calls', 0) + 1

    def generatePlotTypes(self, water_percent=78, shift_plot_types=True, grain_amount=3):
        WORLD.last_fractal_initialised = self.fractal_initialised
        W, H = self.iNumPlotsX, self.iNumPlotsY
        rng = random.Random(WORLD.seed * 7919 + 13)
        cell = max(4, W // 8)
        h = value_noise(W, H, cell, rng)
        srt = sorted(h)
        thr = srt[min(len(srt) - 1, int(len(srt) * water_percent / 100.0))]
        for i in range(W * H):
            if h[i] <= thr:
                self.plotTypes[i] = PlotTypes.PLOT_OCEAN
            else:
                r = rng.random()
                if r < 0.06:
                    self.plotTypes[i] = PlotTypes.PLOT_PEAK
                elif r < 0.25:
                    self.plotTypes[i] = PlotTypes.PLOT_HILLS
                else:
                    self.plotTypes[i] = PlotTypes.PLOT_LAND
        return self.plotTypes


class TerrainGenerator(object):
    """Stand-in for MGU.TerrainGenerator: latitude bands via the (overridable) getLatitudeAtPlot, one mapRand
    roll per tundra/taiga land plot like the real class (so RNG-stream effects on Earth are observable)."""

    def __init__(self, *args, **kw):
        self.GC = CyGlobalContext()
        self.map = CyMap()
        self.iWidth = WORLD.W
        self.iHeight = WORLD.H
        self.mapRand = WORLD.rand
        gi = TERRAIN_INDEX
        self.terrainIce = gi["TERRAIN_ICE"]
        self.terrainTundra = gi["TERRAIN_TUNDRA"]
        self.terrainTaiga = gi["TERRAIN_TAIGA"]
        self.terrainRockyCold = gi["TERRAIN_JAGGED"]
        self.terrainGrass = gi["TERRAIN_GRASSLAND"]
        self.terrainPlains = gi["TERRAIN_PLAINS"]
        self.terrainDesert = gi["TERRAIN_DESERT"]

    def getLatitudeAtPlot(self, iX, iY):
        return abs((self.iHeight / 2) - iY) / float(self.iHeight / 2)

    def generateTerrainAtPlot(self, iX, iY):
        lat = self.getLatitudeAtPlot(iX, iY)
        plot = self.map.plot(iX, iY)
        if plot.isWater():
            return plot.getTerrainType()
        if lat >= 0.7:
            return self.terrainIce
        if lat >= 0.6:
            if 8 > self.mapRand.get(100, "TundraRocky"):
                return self.terrainRockyCold
            return self.terrainTundra
        if lat >= 0.55:
            if 8 > self.mapRand.get(100, "TaigaRocky"):
                return self.terrainRockyCold
            return self.terrainTaiga
        if lat >= 0.35:
            return self.terrainGrass
        if lat >= 0.2:
            return self.terrainPlains
        return self.terrainDesert

    def generateTerrain(self):
        terrainData = [0] * (self.iWidth * self.iHeight)
        for x in range(self.iWidth):
            for y in range(self.iHeight):
                terrainData[y * self.iWidth + x] = self.generateTerrainAtPlot(x, y)
        return terrainData


class FeatureGenerator(object):
    def __init__(self, *args, **kw):
        self.map = CyMap()
        self.iGridW = WORLD.W
        self.iGridH = WORLD.H
        self.mapRand = WORLD.rand

    def addFeatures(self):
        for iX in range(self.iGridW):
            for iY in range(self.iGridH):
                self.addFeaturesAtPlot(iX, iY)

    def getLatitudeAtPlot(self, iX, iY):
        return abs((self.iGridH / 2) - iY) / float(self.iGridH / 2)

    def addFeaturesAtPlot(self, iX, iY):
        # base-class call == "the engine's Earth feature logic ran on this plot"
        WORLD.feature_base_calls.append((iX, iY))


def findStartingPlot(playerID, validFn=None):
    valid = []
    for iX in range(WORLD.W):
        for iY in range(WORLD.H):
            if validFn is not None and not validFn(playerID, iX, iY):
                continue
            valid.append((iX, iY))
    WORLD.valid_starts = valid
    if valid:
        return valid[0][1] * WORLD.W + valid[0][0]
    return -1


def placeC2CBonuses():
    WORLD.c2c_bonus_calls += 1


def make_mgu_module():
    m = types.ModuleType("CvMapGeneratorUtil")
    m.FractalWorld = FractalWorld
    m.TerrainGenerator = TerrainGenerator
    m.FeatureGenerator = FeatureGenerator
    m.findStartingPlot = findStartingPlot
    m.placeC2CBonuses = placeC2CBonuses
    return m


# ----------------------------------------------------------------------------------------------- script loading
def load_script(path):
    """exec the map script source unmodified in a fresh module with the stub imports in place."""
    sys.modules["CvPythonExtensions"] = make_extensions_module()
    sys.modules["CvMapGeneratorUtil"] = make_mgu_module()
    if not hasattr(builtins, "unicode"):
        builtins.unicode = str  # Python 2 builtin used by the option-name callbacks
    with open(path, "r") as f:
        src = f.read()
    mod = types.ModuleType("sol_under_test_%d" % (abs(hash(path)) % 100000))
    mod.__file__ = path
    code = compile(src, path, "exec")
    exec(code, mod.__dict__)
    return mod


# ----------------------------------------------------------------------------------------------- one map run
class Result(object):
    pass


def lattice_count(bx, by, r):
    """number of integer lattice points within distance r of (bx, by) on an UNBOUNDED grid"""
    n = 0
    for x in range(int(math.floor(bx - r)) - 1, int(math.ceil(bx + r)) + 2):
        for y in range(int(math.floor(by - r)) - 1, int(math.ceil(by + r)) + 2):
            if math.hypot(x - bx, y - by) <= r:
                n += 1
    return n


def run_map(script, size, option=0, seed=1, scale=PLOTS_PER_CELL, do_terrain=True, do_extras=True):
    w = WORLD
    w.script = script
    w.worldSize = size
    w.option = option
    w.seed = seed
    cells = script.getGridSize([size])
    w.W = cells[0] * scale
    w.H = cells[1] * scale
    w.rand = MapRand(seed)
    w.unknown_names = []
    w.feature_base_calls = []
    w.valid_starts = None
    w.c2c_bonus_calls = 0
    W, H = w.W, w.H
    w.plotTypes = [PlotTypes.PLOT_OCEAN] * (W * H)
    w.terrain = [-1] * (W * H)

    res = Result()
    res.size = size
    res.option = option
    res.seed = seed
    res.W, res.H = W, H
    res.cells = cells

    # --- engine step 1: plot types
    pts = list(script.generatePlotTypes())
    assert len(pts) == W * H
    w.plotTypes = pts
    res.plotTypes = pts
    # engine default terrain for water plots (CvPlot::setPlotType): coast if adjacent to land else ocean
    tCoast, tOcean = TERRAIN_INDEX["TERRAIN_COAST"], TERRAIN_INDEX["TERRAIN_OCEAN"]
    for y in range(H):
        for x in range(W):
            i = y * W + x
            if pts[i] == PlotTypes.PLOT_OCEAN:
                adj = False
                for dy in (-1, 0, 1):
                    yy = y + dy
                    if yy < 0 or yy >= H:
                        continue
                    for dx in (-1, 0, 1):
                        xx = x + dx
                        if xx < 0 or xx >= W or (dx == 0 and dy == 0):
                            continue
                        if pts[yy * W + xx] != PlotTypes.PLOT_OCEAN:
                            adj = True
                w.terrain[i] = adj and tCoast or tOcean

    geo = script.SolGeometry()
    res.geo = geo

    # --- geometry census (seed independent)
    zone_count = Counter()
    body_plots = OrderedDict((b[0], []) for b in geo.bodies)
    multi_body = []
    bodyat_mismatch = 0
    zones = [None] * (W * H)
    for x in range(W):
        for y in range(H):
            z = geo.zone(x, y)
            zones[y * W + x] = z
            zone_count[z] += 1
            if z in ("EARTH", "RIM"):
                continue
            # how many discs contain this plot? (bodyAt returns only the first)
            hits = []
            for b in geo.bodies:
                (name, ang, dist, rad) = b[0], b[1], b[2], b[3]
                a = ang * math.pi / 180.0
                bx = geo.cx + math.cos(a) * dist * geo.rx
                by = geo.cy + math.sin(a) * dist * geo.ry
                d = math.sqrt(((x - bx) / geo.rx) ** 2 + ((y - by) / geo.ry) ** 2)
                if d <= rad:
                    hits.append(name)
            first = geo.bodyAt(x, y)
            if first is not None:
                body_plots[first[0]].append((x, y))
            if len(hits) > 1:
                multi_body.append(((x, y), hits))
            # cross-check the script's bodyAt against this independent re-implementation of the disc test
            if (first is None) != (len(hits) == 0) or (first is not None and first[0] != hits[0]):
                bodyat_mismatch += 1
    res.bodyat_mismatch = bodyat_mismatch
    res.zones = zones
    res.zone_count = zone_count
    res.body_plots = body_plots
    res.multi_body = multi_body

    # body centres / radii in plot units, in-grid test, unclipped lattice count
    centres = OrderedDict()
    for b in geo.bodies:
        (name, ang, dist, rad) = b[0], b[1], b[2], b[3]
        a = ang * math.pi / 180.0
        bx = geo.cx + math.cos(a) * dist * geo.rx
        by = geo.cy + math.sin(a) * dist * geo.ry
        rp = rad * geo.rx
        in_grid = (0 <= bx <= W - 1) and (0 <= by <= H - 1)
        full = lattice_count(bx, by, rp)
        centres[name] = dict(bx=bx, by=by, r=rp, centre_in_grid=in_grid, unclipped=full,
                             zone_at_centre=geo.zone(int(round(min(max(bx, 0), W - 1))), int(round(min(max(by, 0), H - 1)))),
                             norm=dist)
    res.centres = centres

    if not do_terrain:
        return res

    # --- engine step 2: terrain
    terr = list(script.generateTerrainTypes())
    assert len(terr) == W * H
    res.unknown_names = list(w.unknown_names)
    w.terrain = terr
    res.terrain = terr
    res.terr_count = Counter(TERRAIN_NAMES[t] if t >= 0 else "<-1 INVALID>" for t in terr)
    res.rand_calls = Counter(w.rand.calls)
    # water-ness consistency (CvPlot::setTerrainType flips the plot type on mismatch)
    flips = 0
    for i in range(W * H):
        t = terr[i]
        if t < 0:
            continue
        if TERRAIN_IS_WATER[TERRAIN_NAMES[t]] != (pts[i] == PlotTypes.PLOT_OCEAN):
            flips += 1
    res.waterness_flips = flips

    # per-body terrain breakdown
    res.body_terr = OrderedDict()
    for name, plots in body_plots.items():
        c = Counter(TERRAIN_NAMES[terr[y * W + x]] for (x, y) in plots)
        res.body_terr[name] = c

    res.has_extras = do_extras
    if not do_extras:
        return res

    # --- engine step 3: features (only records which plots reach the Earth feature logic)
    script.addFeatures()
    res.feature_plots_by_zone = Counter(zones[y * W + x] for (x, y) in w.feature_base_calls)

    # --- starts
    script.findStartingPlot([0])
    vs = w.valid_starts
    res.n_valid_starts = len(vs)
    res.start_zone_count = Counter(zones[y * W + x] for (x, y) in vs)
    res.start_bad = [(x, y) for (x, y) in vs if pts[y * W + x] in (PlotTypes.PLOT_OCEAN, PlotTypes.PLOT_PEAK)]

    script.afterGeneration()
    res.c2c_bonus_calls = w.c2c_bonus_calls
    return res
