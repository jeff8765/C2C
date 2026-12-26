# Stub test of batch AY (HzAtlas.py + the two patched mod files). Runs UNCHANGED inside the game's own interpreter
# (python24.dll, Python 2.4.1, no standard library; started by run_tests_ay.py through QP's run_py24.ps1, the game is
# not started) and under Python 3. Fake CyGlobalContext / map / plots / features / game / players with only the
# methods of the real API (a missing one raises AttributeError, which the tests notice). Every engine call of the
# fakes is counted.
#   HZ_DIR  folder holding HzAtlas.py and the PATCHED NaturalWonders.py / CvRandomEventInterface.py (and the
#           unpatched originals as *.orig.py)
#   HZ_OUT  result file
import sys

if 'HZ_DIR' not in globals():
    HZ_DIR = sys.argv[1]
    HZ_OUT = sys.argv[2]

PY24 = sys.version_info[0] == 2
ModuleType = type(sys)
try:
    UNICODE = unicode
except NameError:
    UNICODE = str

LINES = []
FAIL = []
CALLS = {}
MSGS = []


def say(s):
    LINES.append(s)


def check(cond, what):
    if cond:
        LINES.append('  ok    ' + what)
    else:
        LINES.append('  FAIL  ' + what)
        FAIL.append(what)


def c(name):
    CALLS[name] = CALLS.get(name, 0) + 1


def ncalls():
    n = 0
    for k in CALLS.keys():
        n += CALLS[k]
    return n


def fmtStats(st):
    """the reserve counts in a fixed order (dict order differs between Python 2.4 and 3)"""
    if st is None:
        return 'None'
    return 'reserves %d: worked %d, wooded %d, road only %d; personalised %s' % (
        st['reserves'], st['worked'], st['wooded'], st['roads'], st['personalised'])


def readdedImprovement(mm):
    """plots where an improvement was ever set to something other than none (a re-add): must be []"""
    out = []
    for p in mm.pl:
        for ch in p.changes:
            if ch[0] == 'improvement' and ch[2] >= 0:
                out.append((p.x, p.y))
    return out


def readfile(name):
    f = open(HZ_DIR + '/' + name, 'r')
    s = f.read()
    f.close()
    return s


# ------------------------------------------------------------------------------------------------------- game data
EARTH_T = [
    ('GRAND_CANYON', 'ROCKY BADLAND DESERT SCRUB'), ('MONUMENT_VALLEY', 'DESERT SCRUB BADLAND'),
    ('BEAR_LODGE', 'PLAINS GRASSLAND'), ('GIANT_SEQUOIAS', 'GRASSLAND TAIGA LUSH'),
    ('GREAT_GEYSIR', 'TUNDRA TAIGA PERMAFROST ROCKY'), ('TORRES_DEL_PAINE', 'TUNDRA TAIGA PLAINS'),
    ('SALAR_DE_UYUNI', 'SALT_FLATS DESERT'), ('IGUAZU_FALLS', 'LUSH GRASSLAND MUDDY'),
    ('PERITO_MORENO', 'TUNDRA PERMAFROST ICE TAIGA'), ('GALAPAGOS', 'COAST_TROPICAL SEA_TROPICAL'),
    ('MATTERHORN', 'TUNDRA TAIGA PERMAFROST JAGGED ROCKY'), ('MAELSTROM', 'COAST_POLAR SEA_POLAR COAST SEA'),
    ('CAPPADOCIA', 'ROCKY PLAINS BARREN'), ('TSINGY', 'SCRUB PLAINS LUSH'), ('RICHAT', 'DESERT DUNES'),
    ('DALLOL', 'SALT_FLATS DESERT'), ('SOSSUSVLEI', 'DUNES DESERT'), ('BAOBABS', 'SCRUB PLAINS'),
    ('ZHANGJIAJIE', 'LUSH GRASSLAND MUDDY'), ('ZHANGYE_DANXIA', 'ROCKY BADLAND BARREN'),
    ('KAILASH', 'JAGGED PERMAFROST TUNDRA ROCKY'), ('HA_LONG_BAY', 'COAST_TROPICAL COAST'),
    ('CHOCOLATE_HILLS', 'GRASSLAND LUSH'), ('HEAVEN_LAKE', 'TAIGA ROCKY TUNDRA'),
    ('BUNGLE_BUNGLE', 'SCRUB PLAINS BARREN'), ('TWELVE_APOSTLES', 'COAST SEA'), ('EREBUS', 'ICE PERMAFROST'),
    ('GREAT_BLUE_HOLE', 'COAST_TROPICAL SEA_TROPICAL')]
WATER = ['COAST', 'SEA', 'OCEAN', 'COAST_TROPICAL', 'SEA_TROPICAL', 'COAST_POLAR', 'SEA_POLAR']
SPACE_T = [
    ('TYCHO', 'LUNAR_HIGHLAND'), ('SHACKLETON', 'LUNAR_HIGHLAND LUNAR_REGOLITH'), ('CALORIS', 'MERCURY'),
    ('MAXWELL_MONTES', 'VENUS_HIGHLANDS'), ('OLYMPUS_MONS', 'MARTIAN_ROCKY MARTIAN_PLAINS MARTIAN_BARREN'),
    ('VALLES_MARINERIS', 'MARTIAN_ROCKY MARTIAN_BARREN MARTIAN_DESERT'), ('GREAT_RED_SPOT', 'JUPITER'),
    ('LOKI_PATERA', 'IO'), ('CONAMARA_CHAOS', 'EUROPA'), ('VALHALLA', 'CALLISTO'), ('SATURN_HEXAGON', 'SATURN'),
    ('SHANGRI_LA', 'TITAN'), ('TIGER_STRIPES', 'ENCELADUS'), ('WUNDA', 'UMBRIEL'), ('GREAT_DARK_SPOT', 'NEPTUNE'),
    ('TRITON_GEYSERS', 'TRITON'), ('HALLEY', 'OUTER_SOLAR_SYSTEM TRANSNEPTUNIAN_SPACE'),
    ('ARROKOTH', 'TRANSNEPTUNIAN_SPACE KUIPER_BELT_OBJECT')]
OLD_T = [
    ('AUYANTEPUI', 'GRASSLAND'), ('GREAT_BARRIER', 'COAST_TROPICAL'), ('EVEREST', 'ICE PERMAFROST JAGGED TUNDRA'),
    ('FUJI', 'ICE PERMAFROST JAGGED TUNDRA'), ('AURORA', 'ICE TUNDRA TAIGA'), ('BAIKAL', 'GRASSLAND PLAINS TAIGA'),
    ('BARRINGER_CRATER', 'SCRUB DESERT BARREN'), ('BASALT_ORGAN', 'SALT_FLATS BARREN ROCKY'),
    ('DEVILS_TABLE', 'PLAINS DESERT SCRUB'), ('SOPKA', 'ICE PERMAFROST JAGGED TUNDRA'),
    ('KRAKATOA', 'COAST COAST_TROPICAL SEA SEA_TROPICAL'), ('NGORONGORO_CRATER', 'PLAINS GRASSLAND SCRUB'),
    ('NUKUORO', 'COAST_TROPICAL'), ('PAMUKKALE', 'TAIGA ICE TUNDRA'), ('PRAVCICKA_BRANA', 'PLAINS ROCKY SCRUB'),
    ('SHARK_BAY', 'COAST COAST_TROPICAL'), ('SINAI', 'DESERT DUNES'), ('SUGARLOAF', 'COAST COAST_TROPICAL COAST_POLAR'),
    ('ULURU', 'DESERT SCRUB'), ('VICTORIA_FALLS', 'LUSH MUDDY MARSH'), ('KILIMANJARO', 'SCRUB'),
    ('DEAD_SEA', 'SALT_FLATS DESERT')]
TERRAINS = ['GRASSLAND', 'PLAINS', 'DESERT', 'TUNDRA', 'ICE', 'PERMAFROST', 'TAIGA', 'LUSH', 'MUDDY', 'MARSH',
            'SCRUB', 'ROCKY', 'BADLAND', 'BARREN', 'JAGGED', 'DUNES', 'SALT_FLATS'] + WATER + [
            'LUNAR_HIGHLAND', 'LUNAR_REGOLITH', 'LUNAR_MARE', 'MERCURY', 'VENUS', 'VENUS_HIGHLANDS', 'MARTIAN_ROCKY',
            'MARTIAN_PLAINS', 'MARTIAN_BARREN', 'MARTIAN_DESERT', 'JUPITER', 'IO', 'EUROPA', 'GANYMEDE', 'CALLISTO',
            'SATURN', 'TITAN', 'ENCELADUS', 'URANUS', 'UMBRIEL', 'NEPTUNE', 'TRITON', 'SUN', 'ORBIT',
            'CISLUNAR_SPACE', 'INNER_SOLAR_SYSTEM', 'OUTER_SOLAR_SYSTEM', 'TRANSNEPTUNIAN_SPACE', 'KUIPER_BELT_OBJECT']
FLAT = {}          # name -> bRequiresFlatlands of the staged FeatureInfo (if run_tests_ay.py found batches AN / AS)
FLAGS = {}         # name -> (bNoCoast, bCoastalOnly, bNoRiver, bRequiresRiver) of the staged FeatureInfo
STAGED = 0
try:
    _f = open(HZ_DIR + '/hz_terrains.txt', 'r')
    _rows = _f.read().strip().split('\n')
    _f.close()
except IOError:
    _rows = []
for _r in _rows:
    _cols = _r.split('\t')
    _n, _t, _fl = _cols[0], _cols[1], _cols[2]
    if len(_cols) >= 7:
        FLAGS[_n] = (_cols[3] == '1', _cols[4] == '1', _cols[5] == '1', _cols[6] == '1')
    for _tt in _t.split():
        if _tt not in TERRAINS:
            TERRAINS.append(_tt)
    for _lst in (EARTH_T, SPACE_T):
        for _i in range(len(_lst)):
            if _lst[_i][0] == _n:
                _lst[_i] = (_n, _t)
                FLAT[_n] = _fl == '1'
                STAGED += 1
TIDX = {}
for _i in range(len(TERRAINS)):
    TIDX[TERRAINS[_i]] = _i
VEGETATION = ['FEATURE_FOREST', 'FEATURE_FOREST_YOUNG', 'FEATURE_FOREST_BURNT', 'FEATURE_JUNGLE', 'FEATURE_BAMBOO',
              'FEATURE_CACTUS', 'FEATURE_SAVANNA', 'FEATURE_VERY_TALL_GRASS', 'FEATURE_SWAMP', 'FEATURE_PEAT_BOG']
UNTOUCHABLE = ['FEATURE_FOREST_ANCIENT', 'FEATURE_FLOOD_PLAINS', 'FEATURE_OASIS', 'FEATURE_MANGROVE', 'FEATURE_KELP',
               'FEATURE_ICE', 'FEATURE_VOLCANO_DORMANT', 'FEATURE_CAVE', 'FEATURE_FALLOUT', 'FEATURE_CRATER_SMALL']
# (Type, bActsAsCity, bGoody) - index 2 is the farm makeMap puts on 5 percent of the land
IMPROVEMENTS = [('IMPROVEMENT_GOODY_HUT', False, True), ('IMPROVEMENT_FORT', True, False), ('IMPROVEMENT_FARM', False, False),
                ('IMPROVEMENT_MINE', False, False), ('IMPROVEMENT_LUMBERMILL', False, False),
                ('IMPROVEMENT_COTTAGE', False, False)]
AX_ORDER = ['SUN_A_STAR', 'HELIOPAUSE', 'THE_FOCUS', 'FIRST_HARVEST', 'FIRST_CHILD', 'THE_VOTE', 'SILENCE', 'OLD_SONGS']
HALLS = ['ALPHA_CENTAURI', 'BARNARDS_STAR', 'EPSILON_ERIDANI', 'ROSS_128', 'TAU_CETI', 'TEEGARDENS_STAR']
WORLDSIZES = ['WORLDSIZE_DUEL', 'WORLDSIZE_TINY', 'WORLDSIZE_SMALL', 'WORLDSIZE_STANDARD', 'WORLDSIZE_LARGE',
              'WORLDSIZE_HUGE', 'WORLDSIZE_GIANT', 'WORLDSIZE_GIGANTIC']
QUOTA = [8, 12, 16, 20, 24, 28, 28, 28]


class Rand(object):
    def __init__(self, seed):
        self.s = seed

    def next(self, n):
        self.s = (self.s * 1103515245 + 12345) % 2147483648
        if n <= 0:
            return 0
        return (self.s // 65536) % n


# --------------------------------------------------------------------------------------------------------- fakes
class FeatureInfo(object):
    def __init__(self, sType, terrains, flat):
        self.t = sType
        self.terr = {}
        for n in terrains.split():
            if n not in TIDX:
                TERRAINS.append(n)
                TIDX[n] = len(TERRAINS) - 1
            self.terr[TIDX[n]] = 1
        self.flat = flat
        # (bNoCoast, bCoastalOnly, bNoRiver, bRequiresRiver): the DLL reads all four, Python only the last two
        self.flags = FLAGS.get(sType[len('FEATURE_PLATY_HZ_NW_'):], (False, False, False, False))

    def isRequiresFlatlands(self):
        c('FeatureInfo.isRequiresFlatlands')
        return self.flat

    def isNoRiver(self):
        c('FeatureInfo.isNoRiver')
        return self.flags[2]

    def isRequiresRiver(self):
        c('FeatureInfo.isRequiresRiver')
        return self.flags[3]

    def isNoCity(self):
        c('FeatureInfo.isNoCity')
        return self.t.find('_PLATY_') >= 0      # every natural wonder has bNoCity 1 (verify_ay checks the 46)

    def getType(self):
        c('FeatureInfo.getType')
        return self.t

    def isTerrain(self, i):
        c('FeatureInfo.isTerrain')
        return i in self.terr

    def getDescription(self):
        c('FeatureInfo.getDescription')
        return UNICODE('Desc ' + self.t)

    def getButton(self):
        c('FeatureInfo.getButton')
        return 'Art/btn_' + self.t + '.dds'


class ImprovementInfo(object):
    """only the methods this DLL binds for CvImprovementInfo that HzAtlas may use (no isPermanent: not bound)"""
    def __init__(self, t, actsAsCity, goody):
        self.t = t
        self.city = actsAsCity
        self.goody = goody

    def getType(self):
        return self.t

    def isActsAsCity(self):
        c('ImprovementInfo.isActsAsCity')
        return self.city

    def isGoody(self):
        c('ImprovementInfo.isGoody')
        return self.goody


class WorldInfo(object):
    def __init__(self, t):
        self.t = t

    def getType(self):
        c('WorldInfo.getType')
        return self.t


class NullPlot(object):
    def __nonzero__(self):
        return False

    def __bool__(self):
        return False

    def getFeatureType(self):
        return -1

    def canHaveFeature(self, f):
        return False

    def getBonusType(self, t):
        return -1


class Plot(object):
    def __init__(self, m, x, y, terrain):
        self.m = m
        self.x = x
        self.y = y
        self.terrain = terrain
        self.feature = -1
        self.bonus = -1
        self.route = -1
        self.city = False
        self.peak = False
        self.hills = False
        self.improvement = -1
        self.units = 0
        self.revealed = {}
        self.variety = 0
        self.river = False
        self.hiddenRefuse = False      # test hook: the engine refuses for a reason the model cannot see
        self.changes = []              # every set* call on this plot, in order

    def getNumUnits(self):
        c('Plot.getNumUnits')
        return self.units

    def getFeatureVariety(self):
        c('Plot.getFeatureVariety')
        return self.variety

    def setImprovementType(self, i):
        c('Plot.setImprovementType')
        self.changes.append(('improvement', self.improvement, i))
        self.improvement = i

    def isHills(self):
        c('Plot.isHills')
        return self.hills

    def isRiver(self):
        c('Plot.isRiver')
        return self.river

    def isWaterPlot(self):
        return TERRAINS[self.terrain] in WATER

    def isWater(self):
        c('Plot.isWater')
        return self.isWaterPlot()

    def isCoastal(self):
        # the Python BINDING: CyPlot::isCoastal() passes the world's OceanMinAreaSize (CyPlot.cpp) - a water plot of a
        # smaller water area is not coastal, a land plot counts only water areas of at least that size
        c('Plot.isCoastal')
        iMin = self.m.oceanMin
        if self.isWaterPlot():
            if self.m.waterAreaSize(self.x, self.y, iMin) < iMin:
                return False
            return self._coastal()
        for q in self.m.neighbours(self.x, self.y):
            if q.isWaterPlot() and self.m.waterAreaSize(q.x, q.y, iMin) >= iMin:
                return True
        return False

    def _coastal(self):
        # CvPlot::isCoastal() with the DEFAULT -1, as canHaveFeature calls it: land with any water neighbour, water with
        # any land neighbour, whatever the size of the water (internal: not counted)
        me = self.isWaterPlot()
        for q in self.m.neighbours(self.x, self.y):
            if q.isWaterPlot() != me:
                return True
        return False

    def getX(self):
        c('Plot.getX')
        return self.x

    def getY(self):
        c('Plot.getY')
        return self.y

    def getLatitude(self):
        c('Plot.getLatitude')
        return abs((self.y * 180) // self.m.h - 90)

    def getFeatureType(self):
        c('Plot.getFeatureType')
        return self.feature

    def setFeatureType(self, f, v):
        c('Plot.setFeatureType')
        if self.m.failSetAfter is not None:
            if self.m.failSetAfter <= 0:
                raise RuntimeError('fake engine failure')
            self.m.failSetAfter -= 1
        self.changes.append(('feature', self.feature, self.variety, f, v))
        self.feature = f
        if f < 0:
            v = 0
        self.variety = v

    def getBonusType(self, team):
        c('Plot.getBonusType')
        return self.bonus

    def getTerrainType(self):
        c('Plot.getTerrainType')
        return self.terrain

    def getRouteType(self):
        c('Plot.getRouteType')
        return self.route

    def isCity(self):
        c('Plot.isCity')
        return self.city

    def isPeak(self):
        c('Plot.isPeak')
        return self.peak

    def getImprovementType(self):
        c('Plot.getImprovementType')
        return self.improvement

    def isRevealed(self, team, debug):
        c('Plot.isRevealed')
        return team in self.revealed

    def canHaveFeature(self, f):
        c('Plot.canHaveFeature')
        # CvPlot::canHaveFeature (ENGINE_FACTS_R6 A3), the rules that matter here
        if self.feature != -1 or self.improvement != -1 or self.peak or self.city:
            return False
        info = self.m.gc.features[f]
        if self.terrain not in info.terr:
            return False
        if self.bonus != -1:
            return False
        if info.flat and self.hills:
            return False
        noCoast, coastalOnly, noRiver, requiresRiver = info.flags
        if self.m.gc.coastRules:
            coastal = self._coastal()
            if noCoast and coastal or coastalOnly and not coastal:
                return False
        if noRiver and self.river or requiresRiver and not self.river:
            return False
        if self.hiddenRefuse:
            return False
        return True


class Map(object):
    def __init__(self, gc, w, h, worldsize, wrapX=False, wrapY=False):
        self.gc = gc
        self.w = w
        self.h = h
        self.ws = worldsize
        self.wrapX = wrapX
        self.wrapY = wrapY
        self.oceanMin = 10      # CvWorldInfo::getOceanMinAreaSize (6 to 30 by world size in the XML)
        self.failSetAfter = None
        self.pl = []
        for y in range(h):
            for x in range(w):
                self.pl.append(Plot(self, x, y, TIDX['OCEAN']))

    def at(self, x, y):
        return self.pl[y * self.w + x]

    def neighbours(self, x, y):
        """the 8 plots around (x, y), wrapping like the map, skipping plots off it (internal: not counted)"""
        out = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    xx = x + dx
                    yy = y + dy
                    if xx < 0 or xx >= self.w:
                        if not self.wrapX:
                            continue
                        xx = xx % self.w
                    if yy < 0 or yy >= self.h:
                        if not self.wrapY:
                            continue
                        yy = yy % self.h
                    out.append(self.pl[yy * self.w + xx])
        return out

    def waterAreaSize(self, x, y, iLimit):
        """size of the water area (8-connected) holding (x, y), counted up to iLimit (internal: not counted)"""
        seen = {(x, y): 1}
        todo = [self.at(x, y)]
        while todo and len(seen) < iLimit:
            p = todo.pop()
            for q in self.neighbours(p.x, p.y):
                if q.isWaterPlot() and (q.x, q.y) not in seen:
                    seen[(q.x, q.y)] = 1
                    todo.append(q)
        return len(seen)

    def plots(self):
        c('Map.plots')
        return list(self.pl)

    def plot(self, x, y):
        c('Map.plot')
        if x < 0 or x >= self.w:
            if not self.wrapX:
                return NullPlot()
            x = x % self.w
        if y < 0 or y >= self.h:
            if not self.wrapY:
                return NullPlot()
            y = y % self.h
        return self.pl[y * self.w + x]

    def numPlots(self):
        c('Map.numPlots')
        return self.w * self.h

    def getGridWidth(self):
        c('Map.getGridWidth')
        return self.w

    def getGridHeight(self):
        c('Map.getGridHeight')
        return self.h

    def isWrapX(self):
        c('Map.isWrapX')
        return self.wrapX

    def isWrapY(self):
        c('Map.isWrapY')
        return self.wrapY

    def getWorldSize(self):
        c('Map.getWorldSize')
        return self.ws


class Game(object):
    def __init__(self, seed):
        self.r = Rand(seed)
        self.draws = 0
        self.wb = False
        self.active = 0
        self.turn = 100

    def getSorenRandNum(self, n, s):
        c('Game.getSorenRandNum')
        self.draws += 1
        return self.r.next(n)

    def GetWorldBuilderMode(self):
        c('Game.GetWorldBuilderMode')
        return self.wb

    def isOption(self, opt):
        c('Game.isOption')
        return opt in getattr(self, 'options', ())

    def getActivePlayer(self):
        c('Game.getActivePlayer')
        return self.active

    def getGameTurn(self):
        c('Game.getGameTurn')
        return self.turn

    def getTurnYear(self, t):
        c('Game.getTurnYear')
        if getattr(self, 'yearFail', False):
            raise RuntimeError('fake: getTurnYear')
        f = getattr(self, 'yearOf', None)
        if f is None:
            return t                # one turn = one year
        return f(t)


class City(object):
    def __init__(self, halls):
        self.halls = halls          # building index -> original time (game year)
        self.failTime = False

    def hasBuilding(self, b):
        c('City.hasBuilding')
        return b in self.halls

    def getBuildingOriginalTime(self, b):
        c('City.getBuildingOriginalTime')
        if self.failTime:
            raise RuntimeError('fake: getBuildingOriginalTime')
        return self.halls[b]


class Player(object):
    def __init__(self, human, team):
        self.human = human
        self.team = team
        self.cityList = [City({})]

    def hasBuilding(self, b):
        c('Player.hasBuilding')
        for city in self.cityList:
            if b in city.halls:
                return True
        return False

    def cities(self):
        c('Player.cities')
        return list(self.cityList)

    def isHuman(self):
        c('Player.isHuman')
        return self.human

    def getTeam(self):
        c('Player.getTeam')
        return self.team


class GCtx(object):
    def __init__(self, seed=7, earth=None, space=True, other=False):
        self.features = []
        self.idx = {}
        self.add('FEATURE_FOREST', 'GRASSLAND PLAINS TAIGA', False)
        self.add('FEATURE_JUNGLE', 'LUSH', False)
        self.add('FEATURE_CRATER_SMALL', 'LUNAR_HIGHLAND LUNAR_REGOLITH LUNAR_MARE', False)
        self.add('FEATURE_GREAT_BARRIER_REEF_BEACON', 'COAST_TROPICAL', False)
        # vegetation a reserve may replace, and features it must never touch (terrain lists do not matter here)
        for n in VEGETATION + UNTOUCHABLE:
            if n not in self.idx:
                self.add(n, 'GRASSLAND', False)
        for n, t in OLD_T:
            self.add('FEATURE_PLATY_' + n, t, n not in ('GREAT_BARRIER', 'KRAKATOA', 'NUKUORO', 'SHARK_BAY',
                                                         'SUGARLOAF', 'EVEREST', 'FUJI', 'AURORA', 'KILIMANJARO'))
        self.add('FEATURE_VOLCANO_ACTIVE', 'ROCKY', False)
        if earth is None:
            earth = len(EARTH_T)
        for n, t in EARTH_T[:earth]:
            water = 1
            for tt in t.split():
                if tt not in WATER:
                    water = 0
            self.add('FEATURE_PLATY_HZ_NW_' + n, t, FLAT.get(n, not water))
        if space:
            for n, t in SPACE_T:
                self.add('FEATURE_PLATY_HZ_NW_' + n, t, FLAT.get(n, True))
        if other:
            self.add('FEATURE_PLATY_HZ_NW_TEST_OTHER', 'GRASSLAND', True)
        self.worlds = []
        for t in WORLDSIZES:
            self.worlds.append(WorldInfo(t))
        self.game = Game(seed)
        self.players = [Player(True, 0), Player(False, 1), Player(False, 2)]
        self.map = None
        self.broken = False
        self.coastRules = False        # model bNoCoast / bCoastalOnly in canHaveFeature (section 15 switches it on)
        self.improvements = []
        for n, actsAsCity, goody in IMPROVEMENTS:
            self.idx[n] = len(self.improvements)
            self.improvements.append(ImprovementInfo(n, actsAsCity, goody))
        for k in (1, 2, 3):
            self.idx['EVENT_HZ_GREAT_SURVEY_%d' % k] = 500 + k
        # event triggers as the XML would order them: core ones, the paced stories by file, others in between
        self.triggers = ['EVENTTRIGGER_VOLCANO_ERUPTION_NEW', 'EVENTTRIGGER_HZ_GREAT_SURVEY']
        for n, t in EARTH_T:
            self.triggers.append('EVENTTRIGGER_HZ_AV_' + n)
        self.triggers.append('EVENTTRIGGER_HZ_AGE_ANCIENT')
        for n, t in SPACE_T:
            self.triggers.append('EVENTTRIGGER_HZ_AV_' + n)
        for k in range(15):
            self.triggers.append('EVENTTRIGGER_HZ_AO_REPORT_%d' % k)
        self.triggers.append('EVENTTRIGGER_HZ_AVALANCHE_LIKE_NAME')     # starts with HZ_AV but not HZ_AV_
        for n in AX_ORDER:
            self.triggers.append('EVENTTRIGGER_HZ_AX_' + n)
        self.triggers.append('EVENTTRIGGER_HZ_AX_NOT_A_LETTER')
        for k in range(len(HALLS)):
            self.idx['BUILDING_HZ_DEPARTURE_' + HALLS[k]] = 2000 + k

    def getImprovementInfo(self, i):
        c('GC.getImprovementInfo')
        return self.improvements[i]

    def getNumEventTriggerInfos(self):
        c('GC.getNumEventTriggerInfos')
        return len(self.triggers)

    def getEventTriggerInfo(self, i):
        c('GC.getEventTriggerInfo')
        return WorldInfo(self.triggers[i])

    def add(self, t, terr, flat):
        self.idx[t] = len(self.features)
        self.features.append(FeatureInfo(t, terr, flat))

    def getMap(self):
        c('GC.getMap')
        if self.broken:
            raise RuntimeError('fake: no map')
        return self.map

    def getGame(self):
        c('GC.getGame')
        return self.game

    def getNumFeatureInfos(self):
        c('GC.getNumFeatureInfos')
        return len(self.features)

    def getFeatureInfo(self, i):
        c('GC.getFeatureInfo')
        if i < 0 or i >= len(self.features):
            return None
        return self.features[i]

    def getNumTerrainInfos(self):
        c('GC.getNumTerrainInfos')
        return len(TERRAINS)

    def getNumWorldInfos(self):
        c('GC.getNumWorldInfos')
        return len(self.worlds)

    def getWorldInfo(self, i):
        c('GC.getWorldInfo')
        return self.worlds[i]

    def getPlayer(self, i):
        c('GC.getPlayer')
        return self.players[i]

    def getInfoTypeForString(self, s):
        c('GC.getInfoTypeForString')
        return self.idx.get(s, -1)

    def getMAX_PC_TEAMS(self):
        return 3

    def getMAX_PC_PLAYERS(self):
        return 3

    def hz(self, name):
        return self.idx['FEATURE_PLATY_HZ_NW_' + name]

    def earthIdx(self):
        out = []
        for n, t in EARTH_T:
            if ('FEATURE_PLATY_HZ_NW_' + n) in self.idx:
                out.append(self.idx['FEATURE_PLATY_HZ_NW_' + n])
        return out

    def spaceIdx(self):
        out = []
        for n, t in SPACE_T:
            if ('FEATURE_PLATY_HZ_NW_' + n) in self.idx:
                out.append(self.idx['FEATURE_PLATY_HZ_NW_' + n])
        return out

    def oldIdx(self):
        out = []
        for n, t in OLD_T:
            out.append(self.idx['FEATURE_PLATY_' + n])
        return out


CUR = [None]


def CyGlobalContext():
    return CUR[0]


class CyTranslator(object):
    def getText(self, key, args):
        c('Translator.getText')
        if CUR[0] is not None and getattr(CUR[0], 'brokenText', False):
            raise RuntimeError('fake: translator')
        return UNICODE(key + '|' + repr(tuple(args)))


def ColorTypes(i):
    return i


def sendMessage(*args, **kw):
    MSGS.append((args, kw))


class GameOptionTypes(object):
    GAMEOPTION_MAP_PERSONALIZED = 77


ext = ModuleType('CvPythonExtensions')
ext.GameOptionTypes = GameOptionTypes
ext.CyGlobalContext = CyGlobalContext
ext.CyTranslator = CyTranslator
ext.ColorTypes = ColorTypes
sys.modules['CvPythonExtensions'] = ext
cvutil = ModuleType('CvUtil')
cvutil.sendMessage = sendMessage
sys.modules['CvUtil'] = cvutil
sys.modules['BugUtil'] = ModuleType('BugUtil')
try:
    import operator
except ImportError:
    op = ModuleType('operator')
    op.itemgetter = lambda *a: None
    sys.modules['operator'] = op


class Data(object):
    def __init__(self, ePlayer, x=-1, y=-1):
        self.ePlayer = ePlayer
        self.iPlotX = x
        self.iPlotY = y


# ------------------------------------------------------------------------------------------------- map generator
BODIES = [('LUNAR_HIGHLAND LUNAR_REGOLITH LUNAR_MARE', 8, 4), ('MARTIAN_ROCKY MARTIAN_PLAINS MARTIAN_BARREN MARTIAN_DESERT', 8, 4),
          ('MERCURY', 4, 4), ('VENUS VENUS_HIGHLANDS', 6, 4), ('JUPITER', 6, 6), ('IO', 3, 3), ('EUROPA', 3, 3),
          ('GANYMEDE', 3, 3), ('CALLISTO', 3, 3), ('SATURN', 6, 6), ('TITAN', 4, 4), ('ENCELADUS', 3, 3),
          ('URANUS', 5, 5), ('UMBRIEL', 3, 3), ('NEPTUNE', 5, 5), ('TRITON', 3, 3), ('SUN', 3, 3),
          ('KUIPER_BELT_OBJECT', 2, 1), ('KUIPER_BELT_OBJECT', 2, 1)]


def pick(r, names):
    l = names.split()
    return TIDX[l[r.next(len(l))]]


def makeMap(gc, w, h, worldsize, seed=11, space=True, oldWonders=True, wrapX=False):
    m = Map(gc, w, h, worldsize, wrapX)
    gc.map = m
    r = Rand(seed)
    ew = w
    if space:
        sw = w // 3
        if sw < 30 and w // 2 > sw:      # small test maps: enough room for every body
            sw = w // 2
            if sw > 30:
                sw = 30
        ew = w - sw
    for y in range(h):
        for x in range(ew):
            p = m.at(x, y)
            lat = abs(y - h // 2)
            land = r.next(100) < 45
            if lat >= h // 2 - 3:
                band = ('ICE PERMAFROST TUNDRA', 'COAST_POLAR SEA_POLAR OCEAN OCEAN')
            elif lat < h // 6:
                band = ('LUSH MUDDY MARSH GRASSLAND SCRUB DESERT DUNES SALT_FLATS',
                        'COAST_TROPICAL SEA_TROPICAL OCEAN OCEAN')
            else:
                band = ('GRASSLAND PLAINS TAIGA ROCKY BADLAND BARREN JAGGED DESERT SCRUB TUNDRA',
                        'COAST SEA OCEAN OCEAN')
            if land:
                p.terrain = pick(r, band[0])
                k = r.next(100)
                if k < 5:
                    p.peak = True
                elif k < 20:
                    p.hills = True
                if TERRAINS[p.terrain] in ('GRASSLAND', 'PLAINS', 'TAIGA') and r.next(100) < 25:
                    p.feature = gc.idx['FEATURE_FOREST']
                if TERRAINS[p.terrain] == 'LUSH' and r.next(100) < 40:
                    p.feature = gc.idx['FEATURE_JUNGLE']
                if r.next(100) < 7:
                    p.bonus = 1
                if r.next(100) < 3:
                    p.route = 0
                if r.next(100) < 5:
                    p.improvement = 2
                if r.next(200) == 0:
                    p.city = True
                if r.next(100) < 3:
                    p.units = 1 + r.next(3)
            else:
                p.terrain = pick(r, band[1])
                if r.next(100) < 3:
                    p.bonus = 2
    if space:
        for y in range(h):
            for x in range(ew, w):
                if x - ew < (w - ew) // 2:
                    m.at(x, y).terrain = TIDX['OUTER_SOLAR_SYSTEM']
                else:
                    m.at(x, y).terrain = TIDX['TRANSNEPTUNIAN_SPACE']
        cx = ew + 1
        cy = 1
        rowh = 0
        for terr, bw, bh in BODIES:
            if cx + bw > w - 1:
                cx = ew + 1
                cy += rowh + 3
                rowh = 0
            if cy + bh > h - 1:
                break
            for yy in range(cy, cy + bh):
                for xx in range(cx, cx + bw):
                    p = m.at(xx, yy)
                    p.terrain = pick(r, terr)
                    if TERRAINS[p.terrain].startswith('LUNAR') and r.next(100) < 20:
                        p.feature = gc.idx['FEATURE_CRATER_SMALL']
                    if r.next(100) < 5:
                        p.bonus = 3
            cx += bw + 3
            if bh > rowh:
                rowh = bh
    if oldWonders:
        placeOld(gc, m, r)
    return m


def isPlatyAt(gc, m, x, y):
    p = m.plot(x, y)
    if not p:
        return False
    f = p.feature
    return f >= 0 and gc.features[f].t.find('_PLATY_') >= 0


def spaced(gc, m, x, y, rad=2):
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            if (dx or dy) and isPlatyAt(gc, m, x + dx, y + dy):
                return False
    return True


def placeOld(gc, m, r):
    # a pre-round-6 map: the 22 old wonders, one plot each, by the script's rules
    for f in gc.oldIdx():
        cand = []
        for p in m.pl:
            if p.bonus == -1 and p.canHaveFeature(f) and spaced(gc, m, p.x, p.y) and not isPlatyAt(gc, m, p.x, p.y):
                cand.append(p)
        if cand:
            cand[r.next(len(cand))].feature = f


def snapshot(m):
    out = []
    for p in m.pl:
        out.append(p.feature)
    return out


def platyOnMap(gc, m):
    out = []
    for p in m.pl:
        if p.feature >= 0 and gc.features[p.feature].t.find('_PLATY_') >= 0:
            out.append((p.feature, p.x, p.y))
    return out


def spacingErrors(gc, m):
    """pairs of natural wonders within 2 plots; the two plots of one big wonder (the Great Barrier, placed on two
    neighbouring plots by the map script on purpose) are not a pair"""
    l = platyOnMap(gc, m)
    out = []
    for i in range(len(l)):
        for j in range(i + 1, len(l)):
            if l[i][0] == l[j][0]:
                continue
            dx = abs(l[i][1] - l[j][1])
            dy = abs(l[i][2] - l[j][2])
            if m.wrapX and m.w - dx < dx:
                dx = m.w - dx
            if dx <= 2 and dy <= 2:
                out.append('%s(%d,%d)-%s(%d,%d)' % (gc.features[l[i][0]].t[14:], l[i][1], l[i][2],
                                                    gc.features[l[j][0]].t[14:], l[j][1], l[j][2]))
    return out


def minSpacingOk(gc, m):
    return not spacingErrors(gc, m)


# ---------------------------------------------------------------------------------------------- load the modules
def loadModule(name, fname):
    src = readfile(fname)
    code = compile(src, fname, 'exec')
    mod = ModuleType(name)
    mod.__file__ = fname
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


say('interpreter: Python %s' % sys.version.split()[0])
if STAGED:
    say('wonder terrains and flatland flags: the staged FeatureInfos of batches AN / AS (%d of 46)' % STAGED)
else:
    say('wonder terrains: the starting points of ROUND6_GUIDE.md (batches AN / AS not staged)')
say('')
say('== 1. compile under this interpreter')
names = ['HzAtlas.py']
if PY24:
    names = names + ['NaturalWonders.py', 'CvRandomEventInterface.py', 'NaturalWonders.orig.py',
                     'CvRandomEventInterface.orig.py']
for nm in names:
    ok = True
    try:
        compile(readfile(nm), nm, 'exec')
    except:
        ok = False
        say('        %s: %s' % (nm, sys.exc_info()[1]))
    check(ok, 'compiles: %s' % nm)
if not PY24:
    say('  (the two patched mod files use Python 2 syntax: compiled and executed only in the python24 run)')

CUR[0] = GCtx()
A = loadModule('HzAtlas', 'HzAtlas.py')


def fresh(gc):
    CUR[0] = gc
    A.GC = gc
    A.resetCaches()
    del A._errors[:]
    A.setTestMode(False, 0)
    del MSGS[:]


# ---------------------------------------------------------------------------------------------------- 2. quota
say('')
say('== 2. earthQuotaSkips: count per world size, never a space wonder')
for i in range(len(WORLDSIZES)):
    gc = GCtx(seed=100 + i)
    fresh(gc)
    makeMap(gc, 30, 20, i, oldWonders=False)
    d0 = gc.game.draws
    s = A.earthQuotaSkips()
    sp = gc.spaceIdx()
    bad = [f for f in s if f in sp]
    notEarth = [f for f in s if f not in gc.earthIdx()]
    check(len(s) == 28 - QUOTA[i] and not bad and not notEarth and isinstance(s, set),
          '%-18s skips %2d of 28 Earth wonders (keeps %d), no space wonder among them, %d random draws'
          % (WORLDSIZES[i], len(s), 28 - len(s), gc.game.draws - d0))
gc = GCtx(seed=5)
fresh(gc)
makeMap(gc, 30, 20, -1, oldWonders=False)
check(len(A.earthQuotaSkips()) == 8, 'unknown world size (-1): treated as Standard (keeps 20)')
gc = GCtx(seed=5)
fresh(gc)
makeMap(gc, 30, 20, 5, oldWonders=False)
d0 = gc.game.draws
A.earthQuotaSkips()
check(gc.game.draws == d0, 'Huge: no random number drawn (map generation sequence unchanged)')
sets = []
for seed in (1, 2, 3):
    gc = GCtx(seed=seed)
    fresh(gc)
    makeMap(gc, 30, 20, 3, oldWonders=False)
    l = list(A.earthQuotaSkips())
    l.sort()
    sets.append(tuple(l))
check(sets[0] != sets[1] or sets[1] != sets[2], 'the choice is random (three seeds, not all equal)')
gc = GCtx(earth=10)
fresh(gc)
makeMap(gc, 30, 20, 0, oldWonders=False)
check(len(A.earthQuotaSkips()) == 2, 'only 10 Earth wonders loaded, Duel: skips 2')
gc = GCtx(earth=0, space=False)
fresh(gc)
makeMap(gc, 30, 20, 0, oldWonders=False)
check(A.earthQuotaSkips() == set(), 'no Horizons wonders loaded at all: empty set')
check(A._errors == [], 'no exception logged in section 2')

# ------------------------------------------------------------------------------------------------ 3. placeMissing
say('')
say('== 3. placeMissing on a 60 x 40 map (Earth + Sol bodies, 22 old wonders already placed)')
gc = GCtx(seed=21)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
before = snapshot(m)
oldBefore = platyOnMap(gc, m)
say('        old wonders on the map before: %d' % len(oldBefore))
placed = A.placeMissing()
feats = [f for f, x, y in placed]
earthP = [f for f in feats if f in gc.earthIdx()]
spaceP = [f for f in feats if f in gc.spaceIdx()]
uniq = {}
for f in feats:
    uniq[f] = uniq.get(f, 0) + 1
check(max(uniq.values()) == 1, 'one copy of each: %d placed, %d distinct' % (len(feats), len(uniq)))
srt = list(feats)
srt.sort()
check(feats == srt, 'placed in feature index order (the FeatureInfos file order), only the plots are random')
check(len(earthP) == 20, 'Standard map: exactly 20 Earth wonders placed (%d)' % len(earthP))
check(len(spaceP) == 18, 'all 18 space wonders placed (%d)' % len(spaceP))
ok = True
for f, x, y in placed:
    p = m.at(x, y)
    b = before[y * 60 + x]
    if p.feature != f or b != -1 or p.bonus != -1 or p.route != -1 or p.city or p.improvement != -1 or p.peak:
        ok = False
    if p.units:
        ok = False
    if p.terrain not in gc.features[f].terr or (gc.features[f].flat and p.hills):
        ok = False
nUnitPlots = len([q for q in m.pl if q.units])
check(ok, 'every new wonder: on its own terrain, plot had no feature, resource, route, city, improvement, peak, unit '
      '(%d plots with units on this map)' % nUnitPlots)
check(minSpacingOk(gc, m), 'no two natural wonders (old or new) within 2 plots of each other')
oldAfter = [t for t in platyOnMap(gc, m) if t[0] in gc.oldIdx()]
check(oldAfter == oldBefore, 'the old wonders are untouched (same features on the same plots)')
changed = 0
for i in range(len(before)):
    if before[i] != m.pl[i].feature:
        changed += 1
check(changed == len(placed), 'nothing else on the map changed (%d plots changed)' % changed)
s1 = snapshot(m)
again = A.placeMissing()
check(again == [] and snapshot(m) == s1, 'second call (quota reached, all space present): places nothing')
check(A._errors == [], 'no exception logged')

say('')
say('== 4. quota with Earth wonders already present; Huge map; a later Horizons wonder outside the tables')
gc = GCtx(seed=22)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
pre = []
for f in gc.earthIdx()[:5]:
    for p in m.pl:
        if p.canHaveFeature(f) and p.bonus == -1 and p.route == -1 and spaced(gc, m, p.x, p.y):
            p.feature = f
            pre.append(f)
            break
placed = A.placeMissing()
earthP = [f for f, x, y in placed if f in gc.earthIdx()]
dup = [f for f in earthP if f in pre]
check(len(pre) == 5 and len(earthP) == 15 and not dup,
      '5 Earth wonders present, Standard: 15 more placed, none of the 5 again (%d, dup %d)' % (len(earthP), len(dup)))
gc = GCtx(seed=23, other=True)
fresh(gc)
m = makeMap(gc, 60, 40, 5)
placed = A.placeMissing()
earthP = [f for f, x, y in placed if f in gc.earthIdx()]
otherP = [f for f, x, y in placed if f == gc.idx['FEATURE_PLATY_HZ_NW_TEST_OTHER']]
check(len(earthP) == 28 and len(otherP) == 1, 'Huge: all 28 Earth wonders (%d); an unlisted HZ wonder placed once, no quota'
      % len(earthP))
check(A.placeMissing() == [], 'Huge, all present: second call places nothing')
gc = GCtx(seed=24)
fresh(gc)
m = makeMap(gc, 40, 24, 3, space=False)
placed = A.placeMissing()
check([f for f, x, y in placed if f in gc.spaceIdx()] == [], 'map without space terrain: no space wonder placed, no error')
say('        (crowded 40 x 24 Earth-only map: %d of 20 Earth wonders found room)' % len(placed))
check(minSpacingOk(gc, m) and A._errors == [], 'crowded map: spacing kept, no exception')

gc = GCtx(seed=26, space=False)
fresh(gc)
m = Map(gc, 40, 20, 0)
gc.map = m
for p in m.pl:
    if 2 <= p.x < 38 and 2 <= p.y < 18:
        p.terrain = TIDX['GRASSLAND']
grass = [f for f in gc.earthIdx() if TIDX['GRASSLAND'] in gc.features[f].terr]
placed = A.placeMissing()
got = [f for f, x, y in placed]
got.sort()
check(got == grass and gc.game.draws >= len(grass),
      'Duel (quota 8), only grassland: the wonders without room give way until all %d grassland wonders are placed' % len(grass))
check(A._errors == [], 'no exception logged')

say('')
say('== 5. spacing across a wrapping map edge')
gc = GCtx(seed=25, earth=0, space=False, other=True)
fresh(gc)
m = Map(gc, 20, 10, 3, wrapX=True)
gc.map = m
for x in (17, 18, 19):
    m.at(x, 5).terrain = TIDX['GRASSLAND']
m.at(0, 5).terrain = TIDX['GRASSLAND']
m.at(0, 5).feature = gc.idx['FEATURE_PLATY_ULURU']
check(A.placeMissing() == [(gc.idx['FEATURE_PLATY_HZ_NW_TEST_OTHER'], 17, 5)],
      'old wonder at x=0: x=18 and x=19 (1-2 plots across the seam) refused, x=17 taken')

say('')
say('== 5b. never on a plot where units stand (review AY-3)')
gc = GCtx(seed=27, earth=0, space=False, other=True)
fresh(gc)
m = Map(gc, 20, 10, 3)
gc.map = m
m.at(10, 5).terrain = TIDX['GRASSLAND']
m.at(10, 5).units = 1
check(A.placeMissing() == [], 'the only candidate plot holds a unit: nothing placed')
check(A.canDoSurvey((Data(0),)) is False, 'and the survey is not offered for it')
m.at(10, 5).units = 0
A.resetCaches()
check(A.placeMissing() == [(gc.idx['FEATURE_PLATY_HZ_NW_TEST_OTHER'], 10, 5)], 'the unit gone: placed there')

# ------------------------------------------------------------------------------------------------- 6. canDoSurvey
say('')
say('== 6. canDoSurvey (trigger PythonCanDo)')
gc = GCtx(seed=31)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
CALLS.clear()
r = A.canDoSurvey((Data(1),))
check(r is False and ncalls() == 2, 'AI player: False after %d engine calls (getPlayer, isHuman)' % ncalls())
CALLS.clear()
r = A.canDoSurvey((Data(0),))
check(r is True and CALLS.get('Map.plots') == 1, 'human, no Horizons wonder on the map: True (one map scan)')
check(A._lastCount is not None and A._lastCount[1] > 30, 'it remembered how many could be placed (%s)' % (A._lastCount,))
gc.game.wb = True
check(A.canDoSurvey((Data(0),)) is False, 'human in WorldBuilder: False')
gc.game.wb = False
A.placeMissing()
A.resetCaches()
CALLS.clear()
r = A.canDoSurvey((Data(0),))
n1 = CALLS.get('Plot.getFeatureType', 0)
check(r is False and CALLS.get('Map.plots') == 1, 'human, Horizons wonders present: False (scan stopped after %d plots)' % n1)
CALLS.clear()
for t in range(5):
    gc.game.turn += 1
    r = A.canDoSurvey((Data(0),))
check(r is False and CALLS.get('Map.plots', 0) == 0,
      'five more turns: False each time, no further scan (%d engine calls per turn)' % (ncalls() // 5))
gc2 = GCtx(seed=32)
CUR[0] = gc2
A.GC = gc2
m2 = makeMap(gc2, 60, 40, 3)
CALLS.clear()
r = A.canDoSurvey((Data(0),))
check(r is True and CALLS.get('Map.plots') == 1,
      'another game loaded in the same session (no Horizons wonders): the remembered answer is re-verified, True')
CUR[0] = gc
A.GC = gc
check(A.canDoSurvey((Data(0),)) is False, 'and back to the first game: False again')
gc = GCtx(seed=33)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
gc.game.active = 1
check(A.canDoSurvey((Data(1),)) is False, 'test switch off: the active AI player is refused')
A.setTestMode(True, 0)
check(A.canDoSurvey((Data(1),)) is True, 'test switch on: the active player (AI in the harness) passes')
check(A.canDoSurvey((Data(2),)) is False, 'test switch on: another AI player is still refused')
A.setTestMode(False, 0)
check(A.canCommission((1, Data(0))) is True, 'canCommission: True in play')
A.setTestMode(False, 2)
check(A.canCommission((1, Data(0))) is False, 'canCommission: False when a test forces choice 2')
A.setTestMode(False, 0)
gc = GCtx(seed=34)
fresh(gc)
m = Map(gc, 30, 20, 3)
gc.map = m
CALLS.clear()
r1 = A.canDoSurvey((Data(0),))
gc.game.turn += 1
r2 = A.canDoSurvey((Data(0),))
check(r1 is False and r2 is False and CALLS.get('Map.plots') == 2 and not hasattr(A, '_noRoom'),
      'all-ocean map (no room): False, scanned every time it is asked - no per-machine memory (review AY-2)')
m.at(5, 5).terrain = TIDX['GRASSLAND']
gc.game.turn += 1
gcOther = A.canDoSurvey((Data(0),))
A.resetCaches()      # a machine that joined later: no memory at all
check(gcOther is True and A.canDoSurvey((Data(0),)) is True,
      'room appears (an improvement removed): True at once, the same with and without session memory')
gc = GCtx(seed=35, earth=0, space=False)
fresh(gc)
makeMap(gc, 30, 20, 3)
check(A.canDoSurvey((Data(0),)) is False, 'no Horizons wonders in the XML (module not loaded): False')
check(A._errors == [], 'no exception logged in section 6')

# --------------------------------------------------------------------------------------- 7. doSurvey and the help
say('')
say('== 7. doSurvey (choice 1 callback) and getSurveyHelp')
gc = GCtx(seed=41)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
for p in m.pl:
    if p.x < 30:
        p.revealed[0] = 1
help1 = A.getSurveyHelp((1, Data(0)))
nHelp = A._lastCount[1]
check(isinstance(help1, UNICODE) and help1.startswith('TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP|(%d,)' % nHelp),
      'help: %s' % help1)
CALLS.clear()
r = A.doSurvey((1, Data(0)))
placed = [t for t in platyOnMap(gc, m) if t[0] in gc.earthIdx() or t[0] in gc.spaceIdx()]
seen = [t for t in placed if t[1] < 30]
check(r is None and len(placed) == 38, 'doSurvey placed %d wonders (help said up to %d), returned None' % (len(placed), nHelp))
check(len(placed) <= nHelp, 'the help number is an upper bound')
check(len(MSGS) == 1 + len(seen), 'messages: 1 summary + %d for wonders on plots the player has seen' % len(seen))
a0 = MSGS[0][0]
check(a0[0] == UNICODE('TXT_KEY_HZ_ATLAS_SURVEY_DONE|(%d, %d)' % (len(placed), len(seen))) and a0[1] == 0,
      'summary: %s' % a0[0])
ok = True
for args, kw in MSGS[1:]:
    t = (gc.idx[args[3][len('Art/btn_'):-4]], args[5], args[6])
    if t not in seen or args[7] is not True or args[8] is not True or kw.get('bForce') is not False:
        ok = False
check(ok, 'each wonder message: the wonder\'s button, its plot (arrows on), on a revealed plot')
check(A.canDoSurvey((Data(0),)) is False, 'after the survey the trigger test is False (wonders present)')
del MSGS[:]
A.doSurvey((1, Data(0)))
check(len(MSGS) == 1 and MSGS[0][0][0].startswith('TXT_KEY_HZ_ATLAS_SURVEY_NONE'), 'a second run places nothing and says so')
gc = GCtx(seed=42)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
A.doSurvey((1, Data(1)))
check(len(MSGS) == 0 and len(platyOnMap(gc, m)) > 22, 'chosen by an AI player (test runs): wonders placed, no messages')
check(A._errors == [], 'no exception logged in section 7')

# ----------------------------------------------------------------------------------------- 8. isNaturalWonderPlot
say('')
say('== 8. isNaturalWonderPlot (volcano guard)')
gc = GCtx(seed=51)
fresh(gc)
m = makeMap(gc, 30, 20, 3, oldWonders=False)
p = m.at(3, 3)
p.feature = gc.idx['FEATURE_PLATY_ULURU']
check(A.isNaturalWonderPlot(p) is True, 'old wonder: True')
p.feature = gc.hz('MATTERHORN')
check(A.isNaturalWonderPlot(p) is True, 'Horizons wonder: True')
p.feature = gc.idx['FEATURE_FOREST']
check(A.isNaturalWonderPlot(p) is False, 'forest: False')
p.feature = gc.idx['FEATURE_GREAT_BARRIER_REEF_BEACON']
check(A.isNaturalWonderPlot(p) is False, 'reef beacon (no _PLATY_; the volcano list keeps it): False')
p.feature = -1
check(A.isNaturalWonderPlot(p) is False, 'no feature: False')
check(A._errors == [], 'no exception so far')
check(A.isNaturalWonderPlot(None) is False and A._errors == ['isNaturalWonderPlot'], 'None: False, logged')

# --------------------------------------------------------------------------------------------- 9. exception paths
say('')
say('== 9. exception paths: safe default, each logged once')
gc = GCtx(seed=61)
fresh(gc)
makeMap(gc, 30, 20, 3)
gc.broken = True
for k in range(2):
    r1 = A.earthQuotaSkips()
    r2 = A.placeMissing()
    r3 = A.canDoSurvey((Data(0),))
    r4 = A.getSurveyHelp((1, Data(0)))
    r5 = A.doSurvey((1, Data(0)))
    r6 = A.isNaturalWonderPlot(object())
check(r1 == set() and r2 == [] and r3 is False and r4 == UNICODE('') and r5 is None and r6 is False,
      'engine failure: set(), [], False, u"", None, False')
check(A._errors == ['earthQuotaSkips', 'placeMissing', 'canDoSurvey', 'getSurveyHelp', 'doSurvey', 'doSurvey report',
                    'isNaturalWonderPlot'], 'called twice each, logged once each: %s' % A._errors)
gc = GCtx(seed=62)
fresh(gc)
check(A.canDoSurvey(None) is False and A.canDoSurvey(()) is False, 'canDoSurvey(None) / (): False')
fresh(gc)
m = makeMap(gc, 60, 40, 3)
m.failSetAfter = 2
placed = A.placeMissing()
check(len(placed) == 2 and A._errors == ['placeMissing'], 'setFeatureType fails at the 3rd wonder: returns the 2 placed')
fresh(gc)
gc.brokenText = True
m = makeMap(gc, 60, 40, 3)
A.doSurvey((1, Data(0)))
check(len(platyOnMap(gc, m)) > 22 and A._errors == ['doSurvey report'], 'translator fails: wonders placed, report logged')
gc.brokenText = False

# ---------------------------------------------------------------------------------- 10. the patched mod files
if PY24:
    say('')
    say('== 10. patched NaturalWonders.placeNaturalWonders on a 48 x 30 map (python24 only)')

    def runNW(fname, seed, worldsize, atlas, w=48, h=30, prep=None, space=True, before=None):
        gc = GCtx(seed=seed)
        CUR[0] = gc
        m = makeMap(gc, w, h, worldsize, seed=seed, space=space, oldWonders=False)
        if prep is not None:
            prep(gc, m)
        if atlas:
            fresh(gc)
            if before is not None:
                before()
            sys.modules['HzAtlas'] = A
        else:
            sys.modules['HzAtlas'] = None        # "import HzAtlas" raises ImportError
        NW = loadModule('NaturalWonders', fname)
        NW.GC = gc
        NW.NaturalWonders().placeNaturalWonders()
        sys.modules['HzAtlas'] = A
        return gc, m, snapshot(m)

    def earthCount(gc, m):
        return len([t for t in platyOnMap(gc, m) if t[0] in gc.earthIdx()])

    def noPolar(gc, m):
        # no ice, permafrost, tundra, taiga, jagged or polar water: Erebus and Perito Moreno have no plot at all
        for p in m.pl:
            if TERRAINS[p.terrain] in ('ICE', 'PERMAFROST', 'TUNDRA', 'TAIGA', 'JAGGED'):
                p.terrain = TIDX['PLAINS']
            elif TERRAINS[p.terrain] in ('COAST_POLAR', 'SEA_POLAR'):
                p.terrain = TIDX['OCEAN']

    gc, m, s = runNW('NaturalWonders.py', 71, 3, True)
    onmap = [t[0] for t in platyOnMap(gc, m)]
    check(earthCount(gc, m) == 20, 'Standard: exactly 20 Earth wonders placed (%d)' % earthCount(gc, m))
    check(len([f for f in onmap if f in gc.spaceIdx()]) > 0 and len([f for f in onmap if f in gc.oldIdx()]) > 0,
          'space and old wonders still placed (%d / %d)' % (len([f for f in onmap if f in gc.spaceIdx()]),
                                                         len([f for f in onmap if f in gc.oldIdx()])))
    gc, m, sOrig = runNW('NaturalWonders.orig.py', 71, 3, True)
    old = gc.oldIdx()
    same = [i for i in range(len(s)) if (s[i] in old or sOrig[i] in old) and s[i] != sOrig[i]]
    check(not same, 'the 22 old wonders land exactly where the original script puts them (the shuffle is drawn after them)')
    v1, v2 = [], []
    for seed in (101, 102, 103, 104, 105, 106):
        gc, m, s = runNW('NaturalWonders.v1.py', seed, 0, True, 50, 30, noPolar, False)
        v1.append(earthCount(gc, m))
        gc, m, s = runNW('NaturalWonders.py', seed, 0, True, 50, 30, noPolar, False)
        v2.append(earthCount(gc, m))
    check(v2 == [8] * 6, 'Duel, no polar terrain (2 Earth wonders can never stand), 6 maps: quota 8 reached on '
          'every map %s; the first version on the same maps: %s' % (v2, v1))

    def grassOnly(gc, m):
        for p in m.pl:
            if 2 <= p.x < m.w - 2 and 2 <= p.y < m.h - 2:
                p.terrain = TIDX['GRASSLAND']
            else:
                p.terrain = TIDX['OCEAN']
            p.feature = -1
            p.bonus = -1
            p.peak = False
            p.hills = False
    gc, m, s = runNW('NaturalWonders.py', 107, 0, True, 40, 24, grassOnly, False)
    grass = [f for f in gc.earthIdx() if TIDX['GRASSLAND'] in gc.features[f].terr]
    got = [t[0] for t in platyOnMap(gc, m) if t[0] in gc.earthIdx()]
    got.sort()
    check(got == grass, 'Duel, Earth all grassland: only %d of the 28 can stand -> exactly those %d = min(quota 8, '
          'placeable)' % (len(grass), len(got)))
    gc, m, sOrig = runNW('NaturalWonders.orig.py', 72, 3, True)
    gc, m, sNoAtlas = runNW('NaturalWonders.py', 72, 3, False)
    check(sNoAtlas == sOrig, 'HzAtlas not importable: the patched script places exactly what the original places')
    keep = A.earthPlan
    A.earthPlan = lambda: (None, {}, 0)
    gc, m, sFail = runNW('NaturalWonders.py', 72, 3, True)
    A.earthPlan = keep
    check(sFail == sOrig, 'earthPlan failing (None): exactly what the original places')

    say('')
    say('== 10b. earthPlan: the visiting order')
    gc = GCtx(seed=74)
    fresh(gc)
    makeMap(gc, 30, 20, 3, oldWonders=False)
    d0 = gc.game.draws
    plan, earth, quota = A.earthPlan()
    n = len(gc.features)
    start = gc.earthIdx()[0]
    head = [plan[i] for i in range(start)]
    check(len(plan) == n and head == list(range(start)) and gc.game.draws == d0,
          'len = number of features; everything before the first Earth wonder (the 22 old) in index order, no '
          'random number drawn yet')
    order = [plan[i] for i in range(n)]
    srt = list(order)
    srt.sort()
    block = order[start:start + len(gc.earthIdx())]
    blk = list(block)
    blk.sort()
    check(srt == list(range(n)) and blk == gc.earthIdx() and block != gc.earthIdx() and
          order[start + len(block):] == [i for i in range(start, n) if i not in gc.earthIdx()],
          'a permutation: the Earth block shuffled (%d draws), the space wonders after it in index order'
          % (gc.game.draws - d0))
    check(quota == 20 and sorted(earth.keys()) == gc.earthIdx(), 'quota 20 (Standard), the quota set = the 28 Earth wonders')
    gc = GCtx(seed=75)
    fresh(gc)
    makeMap(gc, 30, 20, 5, oldWonders=False)
    d0 = gc.game.draws
    plan, earth, quota = A.earthPlan()
    check(list(plan) == list(range(len(gc.features))) and earth == {} and quota == 0 and gc.game.draws == d0,
          'Huge: plain index order, no quota, no random number')
    check(A._errors == [], 'no exception logged in section 10')
    CALLS.clear()
    gc, m, sOrig = runNW('NaturalWonders.orig.py', 73, 6, True)
    nOrig = ncalls()
    gc, m, sHuge = runNW('NaturalWonders.py', 73, 6, True)
    check(sHuge == sOrig, 'Giant map (all Earth wonders): identical result to the original script, same random sequence')
    gc = GCtx(seed=73)
    fresh(gc)
    m = makeMap(gc, 48, 30, 6, seed=73)
    CALLS.clear()
    A.placeMissing()
    say('        engine calls on this 1,440-plot map: the mod\'s own placeNaturalWonders (68 wonders) %d, '
        'HzAtlas.placeMissing (46, after the old 22) %d' % (nOrig, ncalls()))

    say('')
    say('== 11. patched CvRandomEventInterface: canDoNewVolcano guard and the wrappers (python24 only)')
    gc = GCtx(seed=81)
    fresh(gc)
    m = makeMap(gc, 60, 40, 3)
    REI = loadModule('CvRandomEventInterface', 'CvRandomEventInterface.py')
    REI0 = loadModule('CvRandomEventInterfaceOrig', 'CvRandomEventInterface.orig.py')
    for mod in (REI, REI0):
        mod.GC = gc
        mod.GAME = gc.game
    p = m.at(5, 5)
    p.city = False
    p.bonus = -1
    p.feature = gc.hz('EREBUS')
    d = (Data(0, 5, 5),)
    check(REI0.canDoNewVolcano(d) is True, 'original: a new volcano MAY replace a Horizons wonder (the bug)')
    check(REI.canDoNewVolcano(d) is False, 'patched: refused on a Horizons wonder')
    p.feature = gc.idx['FEATURE_PLATY_FUJI']
    check(REI.canDoNewVolcano(d) is False, 'patched: refused on an old wonder')
    p.feature = gc.idx['FEATURE_FOREST']
    check(REI.canDoNewVolcano(d) == REI0.canDoNewVolcano(d) and REI.canDoNewVolcano(d), 'forest, no resource: allowed as before')
    p.feature = gc.hz('EREBUS')
    sys.modules['HzAtlas'] = None
    check(REI.canDoNewVolcano(d) is True, 'HzAtlas not importable: the guard steps aside (the original list decides)')
    check(REI.hzAtlasCanDoSurvey(d) is False and REI.hzAtlasCanCommission((1, Data(0))) is False and
          REI.hzAtlasSurveyHelp((1, Data(0))) == UNICODE('') and REI.hzAtlasDoSurvey((1, Data(0))) is None,
          'HzAtlas not importable: wrappers return False, False, u"", None')
    st = Data(0)
    st.eTrigger = gc.triggers.index('EVENTTRIGGER_HZ_AV_GRAND_CANYON')
    check(REI.hzAtlasStoryTurn((st,)) is True, 'HzAtlas not importable: hzAtlasStoryTurn returns True (stories unpaced)')
    sys.modules['HzAtlas'] = A
    gc = GCtx(seed=82)
    fresh(gc)
    m = makeMap(gc, 60, 40, 3)
    REI.GC = gc
    check(REI.hzAtlasCanDoSurvey((Data(0),)) is True and REI.hzAtlasCanDoSurvey((Data(1),)) is False,
          'hzAtlasCanDoSurvey: human True, AI False')
    check(REI.hzAtlasCanCommission((1, Data(0))) is True, 'hzAtlasCanCommission: True')
    check(isinstance(REI.hzAtlasSurveyHelp((1, Data(0))), UNICODE), 'hzAtlasSurveyHelp: unicode')
    REI.hzAtlasDoSurvey((1, Data(0)))
    check(len(platyOnMap(gc, m)) > 22 and len(MSGS) >= 1, 'hzAtlasDoSurvey: wonders placed, player told')
    st = Data(0)
    st.eTrigger = gc.triggers.index('EVENTTRIGGER_HZ_AV_GRAND_CANYON')     # AV rank 0 -> slot 0 of 12
    res = []
    for t in (24, 25):
        gc.game.turn = t
        res.append(REI.hzAtlasStoryTurn((st,)))
    check(res == [True, False], 'hzAtlasStoryTurn: the first AV story on turn 24 True, on turn 25 False')
    check(A._errors == [], 'no exception logged in section 11')

# --------------------------------------------------------------------------------------------- 13. story pacer
say('')
say('== 13. storyTurn (the story pacer, hzAtlasStoryTurn)')
gc = GCtx(seed=95)
fresh(gc)
makeMap(gc, 20, 10, 3, oldWonders=False)
T = gc.triggers


def ask(name, turn):
    d = Data(0)
    d.eTrigger = T.index(name)
    gc.game.turn = turn
    return A.storyTurn((d,))


CALLS.clear()
av = [t for t in T if t.startswith('EVENTTRIGGER_HZ_AV_')]
ao = [t for t in T if t.startswith('EVENTTRIGGER_HZ_AO_')]
ax = [t for t in T if t.startswith('EVENTTRIGGER_HZ_AX_')]
ok = True
perTurn = {}
for r in range(len(av)):
    for turn in range(200, 224):
        if ask(av[r], turn) != (turn % 12 == r % 12):
            ok = False
        if ask(av[r], turn):
            perTurn[turn] = perTurn.get(turn, 0) + 1
check(ok and len(av) == 46, 'AV + AW (46 stories, the AW ones after the AV ones in index order): True only on turn % 12 '
      '== rank % 12')
check(max(perTurn.values()) == 4 and min(perTurn.values()) == 3, 'at most four stories share a turn (%d to %d)'
      % (min(perTurn.values()), max(perTurn.values())))
ok = True
for r in range(len(ao)):
    for turn in range(300, 360):
        if ask(ao[r], turn) != (turn % 30 == (r * 2) % 30):
            ok = False
check(ok and len(ao) == 15, 'AO (15 reports): turn % 30 == (rank * 2) % 30 - two turns apart')
check(CALLS.get('GC.getNumEventTriggerInfos') == 1 and CALLS.get('GC.getEventTriggerInfo') == len(T),
      'the table is built once per session (%d trigger types read once; %d calls answered)'
      % (len(T), 46 * 24 * 2 + 15 * 60))

# AX letters, timed from the first departure (spec of author-AX, approved by team-lead)
ax = ['EVENTTRIGGER_HZ_AX_' + n for n in AX_ORDER]
HALL = [gc.idx['BUILDING_HZ_DEPARTURE_' + h] for h in HALLS]


def axGame(halls, yearOf=None):
    """a fresh game whose player 0 has cities with the given halls ({hall number: year} per city)"""
    g = GCtx(seed=97)
    fresh(g)
    makeMap(g, 20, 10, 3, oldWonders=False)
    cities = []
    for h in halls:
        d = {}
        for k in h.keys():
            d[HALL[k]] = h[k]
        cities.append(City(d))
    g.players[0].cityList = [City({})] + cities
    g.game.yearOf = yearOf
    return g


def letter(g, r, turn):
    d = Data(0)
    d.eTrigger = g.triggers.index(ax[r])
    g.game.turn = turn
    return A.storyTurn((d,))


g = axGame([{0: 500}])
check([letter(g, 0, 511), letter(g, 0, 512), letter(g, 7, 595), letter(g, 7, 596), letter(g, 3, 547), letter(g, 3, 548)]
      == [False, True, False, True, False, True],
      'a. departure in year 500 (one turn = one year): letter 0 from 512, letter 3 from 548, letter 7 from 596')
g = axGame([{1: 700}, {2: 500}])
check([letter(g, 0, 511), letter(g, 0, 512)] == [False, True], 'b. two halls in two cities (years 700, 500): the earliest counts')
g = axGame([{0: 600, 3: 500}])
check([letter(g, 0, 511), letter(g, 0, 512)] == [False, True], '   two halls in one city: the earliest counts')


def shared(t):
    # turns 1000-1011 share the year 2300; years strictly rise before and after
    if t < 1000:
        return t + 1300
    if t <= 1011:
        return 2300
    return t + 1289


g = axGame([{0: 2300}], shared)
check([letter(g, 0, 1022), letter(g, 0, 1023)] == [False, True],
      'c. turns 1000-1011 all year 2300, departure at turn 1003: T0 = 1011, letter 0 False at 1022, True at 1023')
g = axGame([{0: 500}])
check([letter(g, r, 800) for r in range(8)] == [True] * 8, 'd. 300 turns after the departure: every letter allowed (lower bound only)')
g = axGame([])
r1 = letter(g, 0, 600)
r2 = letter(g, 5, 601)
check(r1 is True and r2 is True and len(A._errors) == 1 and A._errors[0].startswith('storyTurn: a worldship letter'),
      'e. no Departure Hall: True, noted once over two calls')
g = axGame([{0: 500}])
g.players[0].cityList[1].failTime = True
r1 = letter(g, 0, 400)
r2 = letter(g, 0, 401)
check(r1 is True and r2 is True and A._errors == ['storyTurn'], 'f. getBuildingOriginalTime fails: True, logged once')
g = axGame([{0: 500}])
g.game.yearFail = True
check(letter(g, 0, 400) is True and A._errors == ['storyTurn'], '   getTurnYear fails: True, logged once')
g = axGame([{0: 500}])
d = Data(0)
d.eTrigger = g.triggers.index('EVENTTRIGGER_HZ_AX_NOT_A_LETTER')
check(A.storyTurn((d,)) is True, 'g. an AX trigger that is not one of the eight letters: True')
g = axGame([{0: 100}])
ok = True
first = []
for r in range(8):
    first.append(None)
for turn in range(0, 401):
    for r in range(8):
        if letter(g, r, turn):
            if first[r] is None:
                first[r] = turn
            if r > 0 and not letter(g, r - 1, turn - 12):
                ok = False
        elif first[r] is not None:
            ok = False          # once allowed, always allowed
    g.game.turn = turn
check(ok and first == [112 + 12 * r for r in range(8)],
      'h. sweep of turns 0-400: letter r allowed => letter r-1 allowed 12 turns earlier; never withdrawn; first turns %s'
      % first)
g = axGame([{0: 500}])
CALLS.clear()
for r in range(8):
    letter(g, r, 650)
check(CALLS.get('Player.cities') == 1, 'the departure year is read once per player and turn (8 letters asked: %d city scans)'
      % CALLS.get('Player.cities', 0))
fresh(gc)
check(ask('EVENTTRIGGER_HZ_GREAT_SURVEY', 201) is True and ask('EVENTTRIGGER_HZ_AVALANCHE_LIKE_NAME', 201) is True,
      'a trigger of another prefix (also HZ_AV without the underscore): True on any turn')
check(A._errors == [], 'no exception logged so far')
d = Data(0)
gc.game.turn = 5
r1 = A.storyTurn((d,))           # no eTrigger attribute
r2 = A.storyTurn(None)
check(r1 is True and r2 is True and A._errors == ['storyTurn'], 'errors (no eTrigger, no argsList): True, logged once')
gc2 = GCtx(seed=96)
fresh(gc2)
gc2.getNumEventTriggerInfos = None   # the table cannot be built
d = Data(0)
d.eTrigger = 5
check(A.storyTurn((d,)) is True and A._errors == ['storyTurn'], 'table cannot be built: True, logged once')

# ------------------------------------------------------------------------------ 14. defer switch (Sol revision 3)
say('')
say('== 14. deferEarthWonders / placeDeferredEarth (C2C_Sol revision 3)')
gc = GCtx(seed=141)
fresh(gc)
m = makeMap(gc, 60, 40, 3)
d0 = gc.game.draws
A.deferEarthWonders()
plan, earth, quota = A.earthPlan()
check(list(plan) == list(range(len(gc.features))) and sorted(earth.keys()) == gc.earthIdx() and quota == 0 and
      gc.game.draws == d0 and A._defer == 2,
      'switch set: the generation plan skips every Earth wonder (quota 0, index order, no random number)')
placed = A.placeDeferredEarth()
check(len([1 for f, x, y in placed if f in gc.earthIdx()]) == 20 and A._defer == 0,
      'placeDeferredEarth: 20 Earth wonders (Standard quota) placed afterwards; switch cleared')
check(A.placeDeferredEarth() == [], 'called again (switch clear): places nothing')
gc = GCtx(seed=142)
fresh(gc)
makeMap(gc, 60, 40, 3)
A.deferEarthWonders()
gc2 = GCtx(seed=143)
CUR[0] = gc2
A.GC = gc2
makeMap(gc2, 50, 30, 3)
plan, earth, quota = A.earthPlan()
check(quota == 20 and A._defer == 0, 'a switch set for another map (other size, e.g. a failed generation): ignored and cleared')
fresh(gc)
A.deferEarthWonders()
realNow = A._now
A._now = lambda: realNow() + A.DEFER_MAX_SECONDS + 100
plan, earth, quota = A.earthPlan()
A._now = realNow
check(quota == 20 and A._defer == 0, 'a switch older than %d s: ignored and cleared' % A.DEFER_MAX_SECONDS)
fresh(gc)
A.deferEarthWonders()
A.earthPlan()
plan, earth, quota = A.earthPlan()
check(quota == 20 and A._defer == 0, 'a used switch whose deferred placement never came: the next generation is normal')
fresh(gc)
A.deferEarthWonders()
A.placeMissing()
check(A._defer == 0, 'placeMissing clears the switch')
fresh(gc)
A.deferEarthWonders()
check(A.earthQuotaSkips() == set(gc.earthIdx()) and A._defer == 2,
      'the first-version interface (earthQuotaSkips) honours the switch too: every Earth wonder skipped')
fresh(gc)
check(A.placeDeferredEarth() == [] and A._defer == 0, 'placeDeferredEarth without the switch: nothing')
gc.broken = True
A.deferEarthWonders()
gc.broken = False
check(A._defer == 0 and A._errors == ['deferEarthWonders'], 'deferEarthWonders failing: switch off, logged once')

ZONES = ('COAST', 'COAST_POLAR', 'COAST_TROPICAL', 'SEA', 'SEA_POLAR', 'SEA_TROPICAL')


def zoneOf(m, y):
    if y < m.h // 6 or y >= m.h - m.h // 6:
        return 1        # polar
    if abs(y - m.h // 2) < m.h // 6:
        return 2        # tropical
    return 0            # temperate


def tropicalWater(gc, m):
    # inside placeC2CBonuses on Sol all of Earth's water is tropical (review A, bench log)
    for p in m.pl:
        n = TERRAINS[p.terrain]
        if n.startswith('COAST'):
            p.terrain = TIDX['COAST_TROPICAL']
        elif n.startswith('SEA'):
            p.terrain = TIDX['SEA_TROPICAL']


def fixClimate(gc, m):
    # C2C_Sol.fixEarthClimate: water by row zone; a natural wonder keeps the water it was placed on
    for p in m.pl:
        n = TERRAINS[p.terrain]
        if p.feature >= 0 and gc.features[p.feature].t.find('FEATURE_PLATY_') >= 0:
            continue
        for fam in ('COAST', 'SEA'):
            if n in (fam, fam + '_POLAR', fam + '_TROPICAL'):
                p.terrain = TIDX[(fam, fam + '_POLAR', fam + '_TROPICAL')[zoneOf(m, p.y)]]


def waterReport(gc, m):
    names = {}
    wrong = []
    for p in m.pl:
        if p.feature >= 0 and gc.features[p.feature].t.startswith('FEATURE_PLATY_HZ_NW_'):
            n = gc.features[p.feature].t[len('FEATURE_PLATY_HZ_NW_'):]
            names[n] = 1
            t = TERRAINS[p.terrain]
            if t in ZONES:
                z = 0
                if t.endswith('_POLAR'):
                    z = 1
                elif t.endswith('_TROPICAL'):
                    z = 2
                if p.terrain not in gc.features[p.feature].terr or z != zoneOf(m, p.y):
                    wrong.append('%s(%d,%d %s)' % (n, p.x, p.y, t))
    return names, wrong


if PY24:
    say('        a Sol-like run (Earth water all tropical while placeC2CBonuses runs, then the climate fix), Huge (all 28):')
    gc, m, s = runNW('NaturalWonders.py', 151, 5, True, 60, 36, tropicalWater, False)
    fixClimate(gc, m)
    names, wrong = waterReport(gc, m)
    say('        revision 2: Maelstrom %s, Twelve Apostles %s; water wonders in the wrong climate zone: %d %s'
        % ('MAELSTROM' in names, 'TWELVE_APOSTLES' in names, len(wrong), ' '.join(wrong[:4])))
    check('MAELSTROM' not in names and 'TWELVE_APOSTLES' not in names, 'revision 2 (no switch): the bug reproduced - '
          'neither Maelstrom nor Twelve Apostles can be placed')
    gc, m, s = runNW('NaturalWonders.py', 151, 5, True, 60, 36, tropicalWater, False, A.deferEarthWonders)
    atGen = [t for t in platyOnMap(gc, m) if t[0] in gc.earthIdx()]
    oldN = len([t for t in platyOnMap(gc, m) if t[0] in gc.oldIdx()])
    fixClimate(gc, m)
    placed = A.placeDeferredEarth()
    names, wrong = waterReport(gc, m)
    check(atGen == [] and oldN > 0, 'revision 3: no Earth wonder at generation, the old ones placed as usual (%d)' % oldN)
    check('MAELSTROM' in names and 'TWELVE_APOSTLES' in names and not wrong and A._defer == 0,
          'revision 3: after the climate fix %d Earth wonders placed, Maelstrom and Twelve Apostles among them, every '
          'water wonder on water of a zone it lists; switch cleared' % len(placed))
    errs = spacingErrors(gc, m)
    gb = len([t for t in platyOnMap(gc, m) if t[0] == gc.idx['FEATURE_PLATY_GREAT_BARRIER']])
    check(not errs, 'revision 3: spacing kept against the old wonders (the Great Barrier on %d plots, as the script '
          'places it) %s' % (gb, ' '.join(errs)))
    gc, m, s = runNW('NaturalWonders.py', 152, 3, True, 60, 36, tropicalWater, True, A.deferEarthWonders)
    sp = len([t for t in platyOnMap(gc, m) if t[0] in gc.spaceIdx()])
    fixClimate(gc, m)
    placed = A.placeDeferredEarth()
    check(sp > 0 and len([1 for f, x, y in placed if f in gc.earthIdx()]) == 20,
          'revision 3, Standard with space: space wonders placed at generation (%d), 20 Earth wonders afterwards' % sp)
    check(A._errors == [], 'no exception logged in section 14')

# ------------------------------------------------------------------- 15. choice 3: reserves on worked land
say('')
say('== 15. choice 3 (EVENT_HZ_GREAT_SURVEY_3): reserves on worked or wooded land')
E1 = 501
E3 = 503


def oneWonderGame(seed=151):
    """one Earth wonder (Grand Canyon: ROCKY BADLAND DESERT SCRUB, flatland), a 20 x 10 ocean map, coast rules on"""
    g = GCtx(seed=seed, earth=1, space=False)
    fresh(g)
    g.coastRules = True
    mm = Map(g, 20, 10, 0)
    g.map = mm
    return g, mm


def desert(mm, x, y):
    p = mm.at(x, y)
    p.terrain = TIDX['DESERT']
    return p


def state(p):
    return (p.terrain, p.feature, p.variety, p.improvement, p.route, p.bonus, p.city, p.units, p.hills)


GCAN = 'FEATURE_PLATY_HZ_NW_GRAND_CANYON'
g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.improvement = g.idx['IMPROVEMENT_FARM']
A.doSurvey((E1, Data(0)))
check(p.feature == -1 and p.improvement == g.idx['IMPROVEMENT_FARM'] and p.changes == [],
      'choice 1: the only desert plot holds a farm - untouched, nothing placed')
A.doSurvey((E3, Data(0)))
check(p.feature == g.idx[GCAN] and p.improvement == -1 and fmtStats(A.lastStats) ==
      'reserves 1: worked 1, wooded 0, road only 0; personalised False',
      'choice 3: the farm is removed and the wonder placed there (%s)' % fmtStats(A.lastStats))
check(MSGS and MSGS[-1][0][0].startswith('TXT_KEY_HZ_ATLAS_SURVEY_DONE_RESERVES|(1, 0, 1, 0)'),
      'the summary of choice 3 counts worked and wooded plots: %s' % (MSGS and MSGS[-1][0][0]))
g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.route = 0
A.doSurvey((E3, Data(0)))
check(p.feature == g.idx[GCAN] and p.route == 0 and A.lastStats['roads'] == 1, 'a road-only plot: the wonder is placed, the road stays')

g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.feature = g.idx['FEATURE_FOREST']
p.variety = 2
p.improvement = g.idx['IMPROVEMENT_LUMBERMILL']
A.doSurvey((E3, Data(0)))
check(p.changes == [('improvement', g.idx['IMPROVEMENT_LUMBERMILL'], -1), ('feature', g.idx['FEATURE_FOREST'], 2, g.idx[GCAN], 0)]
      and A.lastStats['worked'] == 1 and A.lastStats['wooded'] == 0,
      'forest + lumbermill: the improvement removed, then the wonder set OVER the forest in one call - no bare state, '
      'no re-add; counted as worked')
g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.route = 0
p.hiddenRefuse = True
A.doSurvey((E3, Data(0)))
check(p.feature == -1 and p.changes == [] and A.lastStats['reserves'] == 0,
      'a road-only plot the engine refuses (a reason the model cannot see): asked, nothing placed, nothing touched')
g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.feature = g.idx['FEATURE_FOREST']
p.hiddenRefuse = True
A.doSurvey((E3, Data(0)))
check(p.feature == g.idx[GCAN] and p.changes == [('feature', g.idx['FEATURE_FOREST'], 0, g.idx[GCAN], 0)],
      'a wooded plot: the model decides alone (the engine is not asked), one setFeatureType call - which is why '
      'selfCheck must prove the model')

ok = True
bad = []
for n in VEGETATION:
    g, mm = oneWonderGame()
    p = desert(mm, 10, 5)
    p.feature = g.idx[n]
    A.doSurvey((E3, Data(0)))
    if p.feature != g.idx[GCAN] or A.lastStats['wooded'] != 1 or len(p.changes) != 1:
        ok = False
        bad.append(n)
check(ok, 'each of the %d whitelisted vegetation features is replaced by the wonder in one call %s' % (len(VEGETATION), bad))
ok = True
bad = []
for n in UNTOUCHABLE + ['FEATURE_PLATY_ULURU', 'FEATURE_GREAT_BARRIER_REEF_BEACON']:
    g, mm = oneWonderGame()
    p = desert(mm, 10, 5)
    p.feature = g.idx[n]
    before = state(p)
    A.doSurvey((E3, Data(0)))
    if state(p) != before or p.changes:
        ok = False
        bad.append(n)
check(ok, 'every other feature (%d tried, incl. an old wonder) is refused and its plot never touched %s'
      % (len(UNTOUCHABLE) + 2, bad))
ok = True
bad = []
for what in ('bonus', 'city', 'unit', 'fort', 'goody', 'peak'):
    g, mm = oneWonderGame()
    p = desert(mm, 10, 5)
    p.feature = g.idx['FEATURE_FOREST']
    if what == 'bonus':
        p.bonus = 1
    elif what == 'city':
        p.city = True
    elif what == 'unit':
        p.units = 1
    elif what == 'fort':
        p.improvement = g.idx['IMPROVEMENT_FORT']
    elif what == 'goody':
        p.improvement = g.idx['IMPROVEMENT_GOODY_HUT']
    else:
        p.peak = True
    before = state(p)
    A.doSurvey((E3, Data(0)))
    if state(p) != before or p.changes:
        ok = False
        bad.append(what)
check(ok, 'a resource, city, unit, fort (acts as city), goody hut or peak plot: never used, never touched %s' % bad)
g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.hills = True
p.feature = g.idx['FEATURE_FOREST']
p.improvement = g.idx['IMPROVEMENT_LUMBERMILL']
before = state(p)
A.doSurvey((E3, Data(0)))
check(state(p) == before and p.changes == [] and A.lastStats['reserves'] == 0,
      'hills with forest and a lumbermill, flatland wonder: refused by the model WITHOUT touching the plot')
g, mm = oneWonderGame()
for x in range(1, 19, 4):
    q = desert(mm, x, 3)
    q.improvement = g.idx['IMPROVEMENT_MINE']
q = desert(mm, 17, 7)
q.feature = g.idx['FEATURE_CACTUS']
A.doSurvey((E3, Data(0)))
check(mm.at(17, 7).feature == g.idx[GCAN] and A.lastStats['worked'] == 0,
      'plots without an improvement are preferred: the cactus plot, not one of the 5 mines')

# personalised maps: no vegetation plot at all; bare plots with an improvement and / or a road remain
g, mm = oneWonderGame()
g.game.options = (GameOptionTypes.GAMEOPTION_MAP_PERSONALIZED,)
pa = desert(mm, 3, 3)
pa.feature = g.idx['FEATURE_FOREST']
pb = desert(mm, 8, 3)
pb.feature = g.idx['FEATURE_JUNGLE']
pb.improvement = g.idx['IMPROVEMENT_FARM']
pc = desert(mm, 14, 6)
pc.improvement = g.idx['IMPROVEMENT_FARM']
A.doSurvey((E3, Data(0)))
check(pa.changes == [] and pb.changes == [] and pc.feature == g.idx[GCAN] and A.lastStats['personalised'] is True,
      'personalised-map option ON: the forest and the jungle-with-farm plots are not used, the bare farm is (%s)'
      % fmtStats(A.lastStats))

# space wonders may take a reserve too (all 46 are covered by the flag lists)
g = GCtx(seed=152, earth=0)
fresh(g)
g.coastRules = True
mm = Map(g, 20, 10, 0)
g.map = mm
ps = mm.at(10, 5)
ps.terrain = TIDX['LUNAR_HIGHLAND']
ps.improvement = g.idx['IMPROVEMENT_MINE']
A.doSurvey((E1, Data(0)))
r1 = ps.feature
A.doSurvey((E3, Data(0)))
check(r1 == -1 and g.features[ps.feature].t == 'FEATURE_PLATY_HZ_NW_TYCHO' and A.lastStats['worked'] == 1,
      'a space wonder (Tycho) with only an improved lunar plot: choice 1 nothing, choice 3 removes the mine and places it')

# quota and the model against the engine on whole maps, coast rules on
for seed in (161, 162, 163):
    g = GCtx(seed=seed, space=False)
    fresh(g)
    g.coastRules = True
    mm = makeMap(g, 40, 24, 0, seed=seed, space=False)
    for q in mm.pl:
        if not q.isWaterPlot() and q.feature < 0 and q.bonus < 0 and not q.city and not q.peak:
            q.improvement = g.idx['IMPROVEMENT_FARM']      # every open land plot farmed
    nOpen = A._countPlaceable(A._scan(False))
    mism, nComp, nMis = A.selfCheck()
    A.resetCaches()
    A.doSurvey((E3, Data(0)))
    st = A.lastStats
    earthOn = len([t for t in platyOnMap(g, mm) if t[0] in g.earthIdx()])
    check(earthOn == 8 and not mism and nMis == 0 and not readdedImprovement(mm) and minSpacingOk(g, mm),
          'Duel, all open land farmed (open-land count %d): selfCheck() [] before; choice 3 places exactly the quota of 8 '
          'Earth wonders (%s), no improvement ever re-added, spacing kept' % (nOpen, fmtStats(st)))

# choice 1 is unchanged: the same placements and the same random draws as the version before choice 3
R = loadModule('HzAtlasRef', 'HzAtlas_v3_ref.py')
sys.modules['HzAtlas'] = A
same = True
info = []
for seed, ws, farmed in ((171, 3, False), (172, 0, True), (173, 5, False)):
    runs = []
    for mod in (R, A):
        g = GCtx(seed=seed)
        CUR[0] = g
        mod.GC = g
        mod.resetCaches()
        del mod._errors[:]
        mm = makeMap(g, 60, 40, ws, seed=seed)
        if farmed:
            for q in mm.pl:
                if not q.isWaterPlot() and q.feature < 0 and q.bonus < 0 and not q.city and q.x % 3:
                    q.improvement = g.idx['IMPROVEMENT_FARM']
        r = mod.canDoSurvey((Data(0),))
        d0 = g.game.draws
        if mod is R:
            mod.doSurvey((1, Data(0)))
        else:
            mod.doSurvey((E1, Data(0)))
        runs.append((r, snapshot(mm), g.game.draws - d0))
    if runs[0] != runs[1]:
        same = False
    info.append('%d draws' % runs[1][2])
fresh(GCtx(seed=1))
check(same, 'choice 1 against the version before choice 3, 3 maps (one with most land farmed): identical trigger '
      'answer, identical placements, identical random draws (%s)' % ', '.join(info))

# the choices' gates and help lines
g, mm = oneWonderGame()
p = desert(mm, 10, 5)
p.improvement = g.idx['IMPROVEMENT_FARM']
check(A.canDoSurvey((Data(0),)) is True, 'no open land, a reserve possible: the survey is offered')
check(A.canCommission((E1, Data(0))) is False and A.canCommission((E3, Data(0))) is True,
      '   choice 1 not possible (shown greyed), choice 3 possible')
h1 = A.getSurveyHelp((E1, Data(0)))
h3 = A.getSurveyHelp((E3, Data(0)))
check(h1 == UNICODE('TXT_KEY_EVENT_HZ_GREAT_SURVEY_HELP|(0,)') and h3 == UNICODE('TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP|(1,)'),
      '   help lines: choice 1 %s, choice 3 %s' % (h1, h3))
g, mm = oneWonderGame()
desert(mm, 10, 5)
check(A.canCommission((E1, Data(0))) is True and A.canCommission((E3, Data(0))) is True, 'open land: both commissions possible')
A.setTestMode(True, 3)
check(A.canCommission((E1, Data(0))) is False and A.canCommission((E3, Data(0))) is True, 'TEST_FORCE_CHOICE 3: only choice 3')
A.setTestMode(True, 2)
check(A.canCommission((E1, Data(0))) is False and A.canCommission((E3, Data(0))) is False, 'TEST_FORCE_CHOICE 2: neither')
A.setTestMode(False, 0)
check(A._errors == [], 'no exception logged in section 15 (%s)' % A._errors)

# selfCheck: read-only, finds what the model would get wrong
g = GCtx(seed=181)
fresh(g)
g.coastRules = True
mm = makeMap(g, 60, 40, 3, seed=181)
snap0 = [state(q) for q in mm.pl]
CALLS.clear()
mism, nComp, nMis = A.selfCheck()
nAsked = CALLS.get('Plot.canHaveFeature', 0)
check(mism == [] and nMis == 0 and nComp == nAsked > 0 and [state(q) for q in mm.pl] == snap0 and
      not [q for q in mm.pl if q.changes] and CALLS.get('Plot.setFeatureType', 0) == 0 and
      CALLS.get('Plot.setImprovementType', 0) == 0,
      'selfCheck on a 60 x 40 map (coast rules on, all 46 wonders): ([], %d comparisons, 0), nothing changed' % nComp)
q = None
for cand in mm.pl:
    if TERRAINS[cand.terrain] == 'GRASSLAND' and cand.feature < 0 and cand.improvement < 0 and cand.bonus < 0 \
            and not cand.city and not cand.peak and not cand.hills:
        q = cand
        break
q.hiddenRefuse = True
mism, nComp, nMis = A.selfCheck()
check(mism and nMis == len(mism) and not [m for m in mism if (m[1], m[2]) != (q.x, q.y)] and not q.changes,
      'a plot the engine refuses for a reason the model cannot see: selfCheck reports exactly that plot (%d wonders) '
      'and leaves it untouched' % len(mism))
q.hiddenRefuse = False
keep = A.HZ_NO_COAST
A.HZ_NO_COAST = keep + ('GRAND_CANYON',)
A.resetCaches()
A.GC = g
mism, nComp, nMis = A.selfCheck()
A.HZ_NO_COAST = keep
A.resetCaches()
check(len(mism) == min(nMis, A.SELF_CHECK_MAX) and nMis > 0 and
      not [m for m in mism if m[0] != 'FEATURE_PLATY_HZ_NW_GRAND_CANYON' or m[3] is not False],
      'a wrong flag list (Grand Canyon listed as bNoCoast): selfCheck counts %d mismatches, lists %d (cap %d), all Grand '
      'Canyon on coastal plots (copy no, engine yes)' % (nMis, len(mism), A.SELF_CHECK_MAX))

# small lakes and small seas: the binding CyPlot.isCoastal() (OceanMinAreaSize) is NOT what canHaveFeature uses
g = GCtx(seed=182)
fresh(g)
g.coastRules = True
mm = Map(g, 20, 10, 3)
g.map = mm
for q in mm.pl:
    if q.x < 10:
        q.terrain = TIDX['GRASSLAND']
    else:
        q.terrain = TIDX['TITAN']
mm.at(4, 5).terrain = TIDX['COAST']      # a small sea of 2 plots inside grassland (Twelve Apostles: COAST SEA, coastal only)
mm.at(5, 5).terrain = TIDX['COAST']
mm.at(15, 5).terrain = TIDX['COAST']     # a 1-plot lake inside Titan (Shangri-La: TITAN, bNoCoast)
mism, nComp, nMis = A.selfCheck()
check(mism == [] and nMis == 0, 'small sea (2 plots) and small lake (1 plot), OceanMinAreaSize %d: the copy agrees with '
      'canHaveFeature in all %d comparisons' % (mm.oceanMin, nComp))
keepCoastal = A._coastalAt
A._coastalAt = lambda ctx, i: ctx['plots'][i].isCoastal()    # the first version's rule: the Python binding
A.resetCaches()
mism, nComp, nMis = A.selfCheck()
A._coastalAt = keepCoastal
A.resetCaches()
who = {}
for m_ in mism:
    who[m_[0][len('FEATURE_PLATY_HZ_NW_'):]] = 1
names = list(who.keys())
names.sort()
check(nMis > 0 and 'TWELVE_APOSTLES' in names and 'SHANGRI_LA' in names and
      not [n for n in names if n not in A.HZ_COASTAL_ONLY + A.HZ_NO_COAST],
      'the same map with the old rule (CyPlot.isCoastal, size threshold): %d mismatches, for %s - this test can fail'
      % (nMis, ', '.join(names)))
p = mm.at(14, 5)     # Titan, next to the 1-plot lake
p.improvement = g.idx['IMPROVEMENT_MINE']
mm.at(13, 5).improvement = g.idx['IMPROVEMENT_MINE']
A.doSurvey((E3, Data(0)))
sh = g.hz('SHANGRI_LA')
check(p.feature != sh and len([q for q in mm.pl if q.feature == sh and q._coastal()]) == 0,
      'choice 3 never puts Shangri-La (bNoCoast) on a plot next to the small lake')

# RESERVE_SPACE = False: reserves for the Earth wonders only
g = GCtx(seed=153, earth=0)
fresh(g)
mm = Map(g, 20, 10, 0)
g.map = mm
ps = mm.at(10, 5)
ps.terrain = TIDX['LUNAR_HIGHLAND']
ps.improvement = g.idx['IMPROVEMENT_MINE']
A.RESERVE_SPACE = False
A.doSurvey((E3, Data(0)))
A.RESERVE_SPACE = True
check(ps.feature == -1 and ps.changes == [] and A.lastStats['reserves'] == 0,
      'RESERVE_SPACE False: the improved lunar plot stays as it is, Tycho is not placed')

# --------------------------------------------------------------------------------- 12. engine calls, 21,600 plots
say('')
say('== 12. engine calls on a 180 x 120 map (21,600 plots: 120 columns of Earth, 60 of space; 22 old wonders)')
gc = GCtx(seed=91)
fresh(gc)
m = makeMap(gc, 180, 120, 3)
nFree = len([p for p in m.pl if p.feature == -1])
say('        plots without a feature: %d' % nFree)
A._features()
for f in gc.earthIdx() + gc.spaceIdx():
    A._terrains(f)
CALLS.clear()
A.canDoSurvey((Data(1),))
say('        AI player, every turn: %d calls' % ncalls())


def report(what):
    keys = list(CALLS.keys())
    keys.sort()
    parts = []
    for k in keys:
        parts.append('%s %d' % (k, CALLS[k]))
    say('        %s: %d calls  (%s)' % (what, ncalls(), ', '.join(parts)))


CALLS.clear()
A.canDoSurvey((Data(0),))
report('human, no Horizons wonder (full scan)')
nScan = ncalls()
check(CALLS.get('Map.plots') == 1 and CALLS.get('Plot.getFeatureType') == 21600 and
      CALLS.get('Plot.getTerrainType') == nFree and CALLS.get('Map.plot', 0) == 0,
      'one pass: plots() once, the feature of each plot read once, the terrain only of featureless plots')
say('        = %.2f engine calls per plot' % (nScan / 21600.0))
CALLS.clear()
placed = A.placeMissing()
report('placeMissing (scan + %d placements)' % len(placed))
CALLS.clear()
A.canDoSurvey((Data(0),))
report('human, the next turn (wonders present)')
A.resetCaches()
CALLS.clear()
A._features()
for f in gc.earthIdx() + gc.spaceIdx():
    A._terrains(f)
report('once per session: feature and terrain tables')


def clock():
    try:
        import time
        return time.time()
    except ImportError:
        return None


def took(t0):
    # "[time]" lines are left out of the Python 3 / python24 comparison (timings differ between hosts)
    t1 = clock()
    if t0 is None or t1 is None:
        return '[time] not measurable in this host'
    return '[time] %.2f s in this host with fake objects (not the engine)' % (t1 - t0)


say('        choice 3 on the same kind of map, all open land farmed (21,600 plots):')
gc = GCtx(seed=92)
fresh(gc)
gc.coastRules = True
m = makeMap(gc, 180, 120, 4)
for q in m.pl:
    if not q.isWaterPlot() and q.feature < 0 and q.bonus < 0 and not q.city and not q.peak:
        q.improvement = gc.idx['IMPROVEMENT_FARM']
A._features()
for f in gc.earthIdx() + gc.spaceIdx():
    A._terrains(f)
CALLS.clear()
t0 = clock()
r = A.canDoSurvey((Data(0),))
report('canDoSurvey (normal case: open water for the water wonders - %s, no second pass); %s' % (r, took(t0)))
CALLS.clear()
t0 = clock()
h = A.getSurveyHelp((E3, Data(0)))
report('help line of choice 3 (%s); %s' % (h, took(t0)))
CALLS.clear()
t0 = clock()
A.doSurvey((E3, Data(0)))
report('choice 3 placement (%s); %s' % (fmtStats(A.lastStats), took(t0)))
check(not readdedImprovement(m), 'choice 3 on 21,600 plots: no improvement ever re-added')
gc = GCtx(seed=93)
fresh(gc)
gc.coastRules = True
m = makeMap(gc, 180, 120, 4)
CALLS.clear()
t0 = clock()
mism, nComp, nMis = A.selfCheck()
report('selfCheck, all 46 wonders on every plot without feature and improvement (%d comparisons, %d mismatches); %s'
       % (nComp, nMis, took(t0)))
check(mism == [] and nMis == 0, 'selfCheck on 21,600 plots: no mismatch in %d comparisons' % nComp)

say('')
if FAIL:
    say('RESULT: %d FAILED' % len(FAIL))
else:
    say('RESULT: all checks passed')
f = open(HZ_OUT, 'w')
f.write('\n'.join(LINES) + '\n')
f.close()
