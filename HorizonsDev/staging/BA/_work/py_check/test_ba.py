# Offline tests of batch BA (HzFirmament.py + wrappers_BA.py + the BA patch of round 7's HzTapestry.py). Runs
# UNCHANGED under the game's own interpreter (python24.dll, Python 2.4.1, no standard library - run_py24.ps1) and
# under Python 3:
#     C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File run_py24.ps1 -Script <this> -Dir <HZ> -Out <file>
#     python test_ba.py <HZ> <file>
# The engine is faked by classes that have ONLY the bound methods the code may use (verify_ba.py checks every method
# name against the compiled binding sources); any other attribute is recorded in UNKNOWN and raises. Every fake engine
# call is counted; every random number is recorded with its name and whether it was drawn inside an event callback.
# The round-7 module is the INSTALLED file (Assets\Python\Contrib\HzTapestry.py, read only), patched in memory with
# staging\BA\Python\patch_hztapestry_BA.md exactly as the anchors say. The 14 resources come from fixture_ba.py, which
# gen_ba.py writes from batch BR's XML. Expected values restate prospectors_BR.md; nothing is imported from the module.
import sys

if 'HZ_DIR' not in globals():
    HZ_DIR = sys.argv[1]
    HZ_OUT = sys.argv[2]

ModuleType = type(sys)
try:
    UNICODE = unicode
except NameError:
    UNICODE = str
try:
    import time
    clock = getattr(time, 'perf_counter', None) or time.clock
except:
    clock = None

BA = HZ_DIR + '/staging/BA'
LIVE_TAPESTRY = HZ_DIR + '/../Assets/Python/Contrib/HzTapestry.py'

LINES = []
FAIL = []
UNKNOWN = []
MSGS = []
CALLS = [0]


def say(s):
    LINES.append(s)


def check(cond, what):
    if cond:
        LINES.append('  ok    ' + what)
    else:
        LINES.append('  FAIL  ' + what)
        FAIL.append(what)


def c():
    CALLS[0] += 1


def readfile(path):
    f = open(path, 'r')
    try:
        return f.read()
    finally:
        f.close()


class Strict(object):
    def __getattr__(self, name):
        UNKNOWN.append(self.__class__.__name__ + '.' + name)
        raise AttributeError(name)


# Argument kinds of the real bindings (engine/c2c/Sources Cy*.h; listed in notes_BA.md 4): a fake call with an argument
# of the wrong kind raises TypeError as boost.python does ("Python argument types ... did not match C++ signature")
# and is recorded in SIGERR. i = int, b = bool (boost takes an int too), s = string, p = CyPlot, e = an enum value,
# t = tuple.
try:
    INTS = (int, long, bool)
except NameError:
    INTS = (int, bool)
STRS = (str, UNICODE)
SIGERR = []


class Enum(object):
    """an enum value of CvPythonExtensions (GameOptionTypes.X): not a plain int for boost.python"""
    def __init__(self, v):
        self.v = v

    def __int__(self):
        return self.v


def sig(name, args, kinds):
    if len(args) != len(kinds):
        SIGERR.append('%s: %d arguments, want %d' % (name, len(args), len(kinds)))
        raise TypeError('%s takes %d arguments' % (name, len(kinds)))
    for k in range(len(kinds)):
        a = args[k]
        want = kinds[k]
        good = ((want in 'ib' and isinstance(a, INTS)) or (want == 's' and isinstance(a, STRS)) or
                (want == 'p' and isinstance(a, Plot)) or (want == 'e' and isinstance(a, Enum)) or
                (want == 't' and isinstance(a, tuple)))
        if not good:
            SIGERR.append('%s: argument %d is %s, the binding wants %s' % (name, k + 1, type(a).__name__, want))
            raise TypeError('Python argument types in %s did not match C++ signature' % name)


# ---------------------------------------------------------------------------------------------------- tables
TERRAINS = ['TERRAIN_GRASS', 'TERRAIN_OCEAN', 'TERRAIN_ORBIT', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM',
            'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_LUNAR', 'TERRAIN_MARS']
T = {}
for _i in range(len(TERRAINS)):
    T[TERRAINS[_i]] = _i
ORBITAL = [T['TERRAIN_ORBIT'], T['TERRAIN_CISLUNAR_SPACE'], T['TERRAIN_INNER_SOLAR_SYSTEM'],
           T['TERRAIN_OUTER_SOLAR_SYSTEM'], T['TERRAIN_TRANSNEPTUNIAN_SPACE']]
FEATURES = ['FEATURE_ASTEROIDS', 'FEATURE_OORT_CLOUD', 'FEATURE_PLANETARY_RING', 'FEATURE_NW_HALLEY']
F = {}
for _i in range(len(FEATURES)):
    F[FEATURES[_i]] = _i
NOBONUS_FEATURES = (F['FEATURE_NW_HALLEY'],)
DX = (0, 0, 1, 1, 1, 0, -1, -1, -1, 0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1,
      0, 1, 2, 3, 3, 3, 2, 1, 0, -1, -2, -3, -3, -3, -2, -1)
DY = (0, 1, 1, 0, -1, -1, -1, 0, 1, 2, 2, 1, 0, -1, -2, -2, -2, -1, 0, 1, 2,
      3, 3, 2, 1, 0, -1, -2, -3, -3, -3, -2, -1, 0, 1, 2, 3)
EVENTS = ['EVENT_SOMETHING', 'EVENT_HZ_PROSPECTORS_1', 'EVENT_HZ_PROSPECTORS_2', 'EVENT_HZ_LODES_SURVEY_1',
          'EVENT_HZ_LODES_SURVEY_2']
OPT_MORE = 11
OPT_LARGER = 12
DRAW_NAMES = ('HzTapestry prospect', 'HzTapestry cluster', 'HzFirmament city', 'HzFirmament plot')


class World(object):
    pass


W = World()


# ---------------------------------------------------------------------------------------------------- the fakes
class Info(Strict):
    def __init__(self, sType):
        self.t = sType

    def getType(self):
        c()
        return self.t

    def getDescription(self):
        c()
        return UNICODE(self.t)


class BonusInfo(Info):
    def __init__(self, sType, cls, terrains, order, tiles, unique, grange=0, grand=0, features=(), fterrains=(),
                 const=100, rands=(25, 25, 25, 25), reveal=-1):
        Info.__init__(self, sType)
        self.cls = cls
        self.terrains = terrains
        self.order = order
        self.tiles = tiles
        self.unique = unique
        self.grange = grange
        self.grand = grand
        self.features = features
        self.fterrains = fterrains
        self.const = const
        self.rands = rands
        self.reveal = reveal

    def isTerrain(self, t):
        c()
        sig('CvBonusInfo.isTerrain', [t], 'i')
        return t in self.terrains

    def isFeatureTerrain(self, t):
        c()
        sig('CvBonusInfo.isFeatureTerrain', [t], 'i')
        return t in self.fterrains

    def getBonusClassType(self):
        c()
        return self.cls

    def getRandAppearance(self):
        c()
        if not W.inCallback:
            W.badDraws.append('getRandAppearance outside a callback')
        n = self.const
        for r in self.rands:
            n += mapRand(r)
        return n

    def getPercentPerPlayer(self):
        c()
        return 0

    def getTilesPer(self):
        c()
        return self.tiles

    def getUniqueRange(self):
        c()
        return self.unique

    def getGroupRange(self):
        c()
        return self.grange

    def getGroupRand(self):
        c()
        return self.grand

    def getMinLandPercent(self):
        c()
        return 0

    def getPlacementOrder(self):
        c()
        return self.order

    def getTechReveal(self):
        c()
        return self.reveal

    def getButton(self):
        c()
        return 'Art/' + self.t + '.dds'


class ClassInfo(Strict):
    def __init__(self, r):
        self.r = r

    def getUniqueRange(self):
        c()
        return self.r


def mapRand(n):
    W.mapSeed = (W.mapSeed * 1103515245 + 12345) % 2147483648
    if n <= 0:
        return 0
    return W.mapSeed % n


class GCClass(Strict):
    def getGame(self):
        c()
        return GAME

    def getMap(self):
        c()
        return MAP

    def getPlayer(self, i):
        c()
        sig('getPlayer', [i], 'i')
        return W.players[i]

    def getTeam(self, i):
        c()
        sig('getTeam', [i], 'i')
        if i < 0:
            raise IndexError('negative team')
        return W.teams[i]

    def getMAX_PLAYERS(self):
        c()
        return len(W.players)

    def getNumMapBonuses(self):
        c()
        return len(W.mapBonuses)

    def getMapBonus(self, i):
        c()
        sig('getMapBonus', [i], 'i')
        return W.mapBonuses[i]

    def getBonusInfo(self, i):
        c()
        sig('getBonusInfo', [i], 'i')
        return W.bonuses[i]

    def getBonusClassInfo(self, i):
        c()
        sig('getBonusClassInfo', [i], 'i')
        if i <= 0:
            return None			# as CyGlobalContext.getBonusClassInfo for class 0 (HzTapestry's comment)
        return W.classes[i]

    def getNumTerrainInfos(self):
        c()
        return len(TERRAINS)

    def getTerrainInfo(self, i):
        c()
        sig('getTerrainInfo', [i], 'i')
        return Info(TERRAINS[i])

    def getNumEventInfos(self):
        c()
        return len(EVENTS)

    def getEventInfo(self, i):
        c()
        sig('getEventInfo', [i], 'i')
        return Info(EVENTS[i])

    def getDefineINT(self, s):
        c()
        sig('getDefineINT', [s], 's')
        return 50

    def getInfoTypeForString(self, s):
        c()
        sig('getInfoTypeForString', [s], 's')
        if not s.startswith('COLOR_'):
            UNKNOWN.append('getInfoTypeForString(%s)' % s)
        return 7


class GameOptionTypes(object):
    GAMEOPTION_MAP_MORE_RESOURCES = Enum(OPT_MORE)
    GAMEOPTION_EXP_LARGER_CITIES = Enum(OPT_LARGER)


class Game(Strict):
    def getGameTurn(self):
        c()
        return W.turn

    def getActivePlayer(self):
        c()
        return 0

    def GetWorldBuilderMode(self):
        c()
        return W.worldBuilder

    def isNetworkMultiPlayer(self):
        c()
        return W.network

    def isOption(self, o):
        c()
        sig('CyGame.isOption', [o], 'e')
        return int(o) in W.options

    def countCivPlayersAlive(self):
        c()
        n = 0
        for p in W.players:
            if p.alive and not p.npc:
                n += 1
        return n

    def getSorenRandNum(self, n, s):
        c()
        sig('CyGame.getSorenRandNum', [n, s], 'is')
        W.draws.append((s, W.inCallback))
        if n <= 0:
            raise ValueError('getSorenRandNum(%d)' % n)
        W.seed = (W.seed * 1103515245 + 12345) % 2147483648
        return (W.seed // 7) % n


class Team(Strict):
    def __init__(self, i):
        self.i = i
        self.techs = {}

    def isHasTech(self, t):
        c()
        sig('CyTeam.isHasTech', [t], 'i')
        return t in self.techs


class City(Strict):
    def __init__(self, owner, x, y, name, culture=1, working=()):
        self.owner = owner
        self.x = x
        self.y = y
        self.name = name
        self.culture = culture
        self.working = dict.fromkeys(working, 1)

    def getX(self):
        c()
        return self.x

    def getY(self):
        c()
        return self.y

    def getOwner(self):
        c()
        return self.owner

    def getName(self):
        c()
        return UNICODE(self.name)

    def getCultureLevel(self):
        c()
        if W.raiseIn == 'getCultureLevel':
            raise RuntimeError('fake: getCultureLevel')
        return self.culture

    def isWorkingPlot(self, p):
        """CyCity.h 391: bool isWorkingPlot(const CyPlot& kPlot) - a plot, NOT an index; CvCity::isWorkingPlot(const
        CvPlot*) (CvCity.cpp 14135-14140) answers False for a plot outside the city's 37-plot cross"""
        c()
        sig('CyCity.isWorkingPlot', [p], 'p')
        if W.raiseIn == 'isWorkingPlot':
            raise RuntimeError('fake: isWorkingPlot')
        for i in range(37):
            if p.x == self.x + DX[i] and p.y == self.y + DY[i]:
                return i in self.working
        return False

    def getCityIndexPlot(self, i):
        """CyCity.cpp 100-107: a new CyPlot, or None where plotCity falls off the map"""
        c()
        sig('CyCity.getCityIndexPlot', [i], 'i')
        if i < 0 or i >= 37:
            raise IndexError('city plot index %d (FASSERT_BOUNDS in the engine)' % i)
        xx = self.x + DX[i]
        yy = self.y + DY[i]
        if xx < 0 or xx >= W.w or yy < 0 or yy >= W.h:
            return None
        return W.plots[yy * W.w + xx]


class Player(Strict):
    def __init__(self, i, human=False, alive=True, npc=False):
        self.i = i
        self.human = human
        self.alive = alive
        self.npc = npc
        self.cityList = []

    def isHuman(self):
        c()
        return self.human

    def isAlive(self):
        c()
        return self.alive

    def getTeam(self):
        c()
        return self.i

    def cities(self):
        c()
        return list(self.cityList)


class Plot(Strict):
    def __init__(self, x, y, terrain, area):
        self.x = x
        self.y = y
        self.terrain = terrain
        self.area = area
        self.feature = -1
        self.improvement = -1
        self.owner = -1
        self.bonus = -1
        self.city = None
        self.revealed = {0: 1, 1: 1, 3: 1}

    def getBonusType(self, team):
        c()
        sig('CyPlot.getBonusType', [team], 'i')
        if team != -1:
            UNKNOWN.append('Plot.getBonusType(team %d)' % team)
        return self.bonus

    def setBonusType(self, b):
        c()
        sig('CyPlot.setBonusType', [b], 'i')
        if not W.inCallback:
            W.badDraws.append('setBonusType outside a callback')
        if self.bonus >= 0:
            W.counts[self.bonus] -= 1
        self.bonus = b
        if b >= 0:
            W.counts[b] = W.counts.get(b, 0) + 1

    def getTerrainType(self):
        c()
        return self.terrain

    def getFeatureType(self):
        c()
        return self.feature

    def getImprovementType(self):
        c()
        return self.improvement

    def getOwner(self):
        c()
        return self.owner

    def isCity(self):
        c()
        return self.city is not None

    def isWater(self):
        c()
        return self.terrain == T['TERRAIN_OCEAN']

    def getArea(self):
        c()
        return self.area

    def isRevealed(self, team, bDebug):
        c()
        sig('CyPlot.isRevealed', [team, bDebug], 'ib')
        return team in self.revealed

    def canHaveBonus(self, b, bIgnoreLatitude):
        c()
        sig('CyPlot.canHaveBonus', [b, bIgnoreLatitude], 'ib')
        if self.bonus >= 0 or b < 0:
            return False
        if self.feature in NOBONUS_FEATURES:
            return False
        info = W.bonuses[b]
        if self.terrain in info.terrains:
            return True
        return self.feature >= 0 and self.feature in info.features and self.terrain in info.fterrains


class Map(Strict):
    def plots(self):
        c()
        return list(W.plots)

    def getGridWidth(self):
        c()
        return W.w

    def getGridHeight(self):
        c()
        return W.h

    def isWrapX(self):
        c()
        return False

    def isWrapY(self):
        c()
        return False

    def getNumBonuses(self, b):
        c()
        sig('CyMap.getNumBonuses', [b], 'i')
        return W.counts.get(b, 0)

    def getNumBonusesOnLand(self, b):
        c()
        sig('CyMap.getNumBonusesOnLand', [b], 'i')
        return W.counts.get(b, 0)

    def numPlots(self):
        c()
        return len(W.plots)

    def getWorldSize(self):
        c()
        return W.ws

    def plot(self, x, y):
        c()
        sig('CyMap.plot', [x, y], 'ii')
        return W.plots[y * W.w + x]


class Translator(Strict):
    def getText(self, key, args):
        c()
        sig('CyTranslator.getText', [key, args], 'st')
        return UNICODE(key + '|' + '|'.join([UNICODE(a) for a in args]))


def sendMessage(szTxt, iPlayer=None, iTime=16, szIcon=None, eColor=-1, iMapX=-1, iMapY=-1, bOffArrow=False,
                bOnArrow=False, eMsgType=0, szSound=None, bForce=True):
    MSGS.append((iPlayer, szTxt, iMapX, iMapY))


class Data(object):
    def __init__(self, ePlayer):
        self.ePlayer = ePlayer


GC = GCClass()
GAME = Game()
MAP = Map()
ext = ModuleType('CvPythonExtensions')
ext.CyGlobalContext = lambda: GC
ext.CyTranslator = Translator
ext.GameOptionTypes = GameOptionTypes
sys.modules['CvPythonExtensions'] = ext
cvutil = ModuleType('CvUtil')
cvutil.sendMessage = sendMessage
sys.modules['CvUtil'] = cvutil


# ---------------------------------------------------------------------------------------------------- loading
def mdBlocks(path):
    parts = readfile(path).replace('\r\n', '\n').split('```')
    out = []
    for k in range(1, len(parts), 2):
        nl = parts[k].find('\n')
        kind = parts[k][:nl].strip()
        if kind in ('anchor', 'insert-before', 'insert-after'):
            out.append((kind, parts[k][nl + 1:]))
    return out


def applyPatch(text, blocks):
    k = 0
    while k < len(blocks):
        anchor = blocks[k][1]
        kind, ins = blocks[k + 1]
        if blocks[k][0] != 'anchor' or text.count(anchor) != 1:
            raise ValueError('anchor not found exactly once: %r' % anchor[:60])
        if kind == 'insert-before':
            text = text.replace(anchor, ins + anchor)
        else:
            text = text.replace(anchor, anchor + ins)
        k += 2
    return text


def loadText(name, src, path):
    code = compile(src, path, 'exec')
    mod = ModuleType(name)
    mod.__file__ = path
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


say('interpreter: Python %s' % sys.version.split()[0])
TAP_SRC = readfile(LIVE_TAPESTRY).replace('\r\n', '\n')
TAP_PATCHED = applyPatch(TAP_SRC, mdBlocks(BA + '/Python/patch_hztapestry_BA.md'))
HzT0 = loadText('HzTapestry', TAP_SRC, 'HzTapestry (installed, unpatched)')
HzT = loadText('HzTapestry', TAP_PATCHED, 'HzTapestry (installed + BA patch)')
H = loadText('HzFirmament', readfile(BA + '/Python/Contrib/HzFirmament.py').replace('\r\n', '\n'), 'HzFirmament.py')
REI = loadText('CvRandomEventInterface', readfile(BA + '/Python/wrappers_BA.py').replace('\r\n', '\n'),
               'wrappers_BA.py')
FX = loadText('fixture_ba', readfile(BA + '/_work/py_check/fixture_ba.py').replace('\r\n', '\n'), 'fixture_ba.py')
check(True, 'HzFirmament.py, wrappers_BA.py, the installed HzTapestry.py with and without the BA patch compile and load')
check(TAP_PATCHED.count('# horizons-firmament begin') == 2 and TAP_PATCHED.count('# horizons-firmament end') == 2,
      'the BA patch inserts two fenced blocks into the installed HzTapestry.py')
check(len(FX.BR) == 14 and [b[0] for b in FX.BR] == list(H.LODES),
      'HzFirmament.LODES = the 14 Types of batch BR in file order (fixture written from BR\'s XML by gen_ba.py)')


def useTapestry(mod):
    sys.modules['HzTapestry'] = mod


EXC = []


def wrapLog(mod, name):
    """keep each module's _log (first failure per entry point into _errors) and also note the exception and its line
    numbers - python24.dll has no traceback module, so _log's own traceback is silent there"""
    old = mod._log

    def _log(where):
        t, v, tb = sys.exc_info()
        rows = []
        while tb is not None:
            rows.append(tb.tb_lineno)
            tb = tb.tb_next
        EXC.append('%s.%s: %s %s at lines %s' % (name, where, t, v, rows))
        old(where)
    mod._log = _log


wrapLog(H, 'HzFirmament')
wrapLog(HzT, 'HzTapestry')


# ---------------------------------------------------------------------------------------------------- the world
def zone(y, h):
    """terrain of a space row by its share of the map height; Earth on top."""
    f = float(y) / h
    if f < 0.25:
        return 'EARTH'
    if f < 0.30:
        return 'TERRAIN_ORBIT'
    if f < 0.48:
        return 'TERRAIN_CISLUNAR_SPACE'
    if f < 0.66:
        return 'TERRAIN_INNER_SOLAR_SYSTEM'
    if f < 0.83:
        return 'TERRAIN_OUTER_SOLAR_SYSTEM'
    return 'TERRAIN_TRANSNEPTUNIAN_SPACE'


BR_FIRST = 3        # bonus indices: 0-2 live, 3-16 BR (they load before TR: review of BR, section 1), 17-33 TR, 34 not a map bonus


def newWorld(w=60, h=40, ws=4, space=True, cities=None, trPresent=False, brPresent=(), turn=100, seed=1):
    W.w = w
    W.h = h
    W.ws = ws
    W.turn = turn
    W.seed = seed
    W.mapSeed = seed * 7 + 3
    W.draws = []
    W.badDraws = []
    W.inCallback = False
    W.worldBuilder = False
    W.network = False
    W.options = {}
    W.raiseIn = None
    W.counts = {}
    W.plots = []
    for y in range(h):
        for x in range(w):
            z = zone(y, h)
            if z == 'EARTH' or not space:
                if x < w // 6:
                    p = Plot(x, y, T['TERRAIN_OCEAN'], 3)
                else:
                    p = Plot(x, y, T['TERRAIN_GRASS'], 1)
            else:
                p = Plot(x, y, T[z], 2)
                if z == 'TERRAIN_INNER_SOLAR_SYSTEM' and (x * 7 + y * 3) % 9 == 0:
                    p.feature = F['FEATURE_ASTEROIDS']
                elif z == 'TERRAIN_TRANSNEPTUNIAN_SPACE' and (x + y) % 5 == 0:
                    p.feature = F['FEATURE_OORT_CLOUD']
                elif z == 'TERRAIN_ORBIT' and x % 6 == 0:
                    p.feature = F['FEATURE_PLANETARY_RING']
            W.plots.append(p)
    if space:
        for (x0, x1, y0, y1, t) in ((2, 5, int(h * 0.32), int(h * 0.32) + 3, 'TERRAIN_LUNAR'),
                                    (w - 10, w - 7, int(h * 0.52), int(h * 0.52) + 3, 'TERRAIN_MARS')):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    W.plots[y * w + x].terrain = T[t]
                    W.plots[y * w + x].feature = -1
        W.plots[(h - 2) * w + 7].feature = F['FEATURE_NW_HALLEY']
    # bonuses
    W.classes = {1: ClassInfo(3)}
    W.bonuses = [BonusInfo('BONUS_IRON', 1, (T['TERRAIN_GRASS'],), 2, 200, 2),
                 BonusInfo('BONUS_METALLIC_ASTEROID', 1, (), 5, 300, 2, features=(F['FEATURE_ASTEROIDS'],),
                           fterrains=(T['TERRAIN_INNER_SOLAR_SYSTEM'],)),
                 BonusInfo('BONUS_ORGANIC_VOLATILES', 0, (T['TERRAIN_OUTER_SOLAR_SYSTEM'],), 6, 900, 3)]
    for b in FX.BR:
        d = {}
        for k in range(len(FX.FIELDS)):
            d[FX.FIELDS[k]] = b[k]
        terr = tuple([T[t] for t in d['terrains']])
        W.bonuses.append(BonusInfo(d['type'], 0, terr, d['order'], d['tiles'], d['unique'], d['group_range'],
                                   d['group_rand'], const=d['const'], rands=tuple(d['rands']),
                                   reveal=100 + len(W.bonuses)))
    for k in range(17):
        W.bonuses.append(BonusInfo('BONUS_HZ_TR_%02d' % k, 0, (T['TERRAIN_GRASS'],), 9, 400, 2, reveal=200 + k))
    W.bonuses.append(BonusInfo('BONUS_HZ_MADE_GOODS', 0, (T['TERRAIN_GRASS'],), -1, 0, 0))
    W.mapBonuses = [i for i in range(len(W.bonuses)) if W.bonuses[i].order > -1]
    W.br = list(range(BR_FIRST, BR_FIRST + 14))
    W.tr = list(range(BR_FIRST + 14, BR_FIRST + 31))
    # players: 0 human, 1 AI, 2 dead, 3 barbarians (NPC)
    W.players = [Player(0, human=True), Player(1), Player(2, alive=False), Player(3, npc=True)]
    W.teams = [Team(0), Team(1), Team(2), Team(3)]
    for t in W.teams:
        for b in range(len(W.bonuses)):
            t.techs[W.bonuses[b].reveal] = 1
    if cities is None:
        cities = defaultCities(w, h)
    for (iOwner, x, y, name, own, culture, working) in cities:
        city = City(iOwner, x, y, name, culture, working)
        W.players[iOwner].cityList.append(city)
        p = W.plots[y * w + x]
        p.city = city
        p.owner = iOwner
        for i in range(1, 21):
            xx = x + DX[i]
            yy = y + DY[i]
            if 0 <= xx < w and 0 <= yy < h:
                q = W.plots[yy * w + xx]
                if own == 'all' or (own == 'half' and DX[i] != 2):
                    if q.owner < 0:
                        q.owner = iOwner
                if (xx + yy) % 2 == 0 and q.terrain in ORBITAL and own != 'none':
                    q.improvement = 1		# a habitat
    # live resources and, if asked, round 7's and round 9's own
    placeSome(0, 4)
    placeSome(1, 3)
    placeSome(2, 3)
    if trPresent:
        for b in W.tr:
            placeSome(b, 1)
    for b in brPresent:
        placeSome(b, 1)
    H.resetCaches()
    HzT.resetCaches()
    HzT0.resetCaches()
    H.setTestMode(False, 0)
    del MSGS[:]


def placeSome(b, n):
    """put n copies of bonus b on the first fitting free non-city plots from the bottom right (the engine's own
    placement of an earlier map)."""
    info = W.bonuses[b]
    N = len(W.plots)                    # 37 is prime and divides neither 2,400 nor 21,600: every plot is visited
    step = 0
    while n > 0 and step < N:
        p = W.plots[(N - 1 - 37 * step) % N]
        step += 1
        if p.city is None and p.bonus < 0 and (p.terrain in info.terrains or (p.feature in info.features and
                                                                                 p.terrain in info.fterrains)):
            p.bonus = b
            W.counts[b] = W.counts.get(b, 0) + 1
            n -= 1


def defaultCities(w, h):
    """(owner, x, y, name, owned radius, culture level, worked plot indices)"""
    yOrb = int(h * 0.30) + 1        # first cislunar row + 1: radius 2 reaches the orbit ring
    return [(0, w // 3, yOrb, 'Aurora', 'half', 1, (1, 2, 9)),
            (0, w // 2, int(h * 0.57), 'Ceres Ring', 'all', 1, (1,)),
            (0, w // 4, int(h * 0.74), 'Tethys', 'all', 2, (1, 25)),       # works a radius-3 plot: O'Neill radius
            (1, 3 * w // 4, int(h * 0.38), 'Hesperus', 'all', 1, ()),
            (3, 2 * w // 3, int(h * 0.92), 'Drift', 'none', 0, ()),
            (0, 3, int(h * 0.32) + 1, 'Tranquility', 'all', 1, ()),        # on Luna: not an orbital city
            (1, w - 9, int(h * 0.52) + 1, 'Ares', 'all', 1, ()),            # on Mars: not an orbital city
            (0, w // 2, h // 8, 'Memphis', 'all', 1, ())]                   # on Earth


def radius(city, n):
    out = []
    for i in range(1, n):
        xx = city.x + DX[i]
        yy = city.y + DY[i]
        if 0 <= xx < W.w and 0 <= yy < W.h:
            out.append(yy * W.w + xx)
    return out


def orbitalCities():
    out = []
    for p in W.players:
        if not p.alive:
            continue
        for city in p.cityList:
            if W.plots[city.y * W.w + city.x].terrain in ORBITAL:
                n = 21
                for i in range(21, 37):
                    if i in city.working:
                        n = 37
                if city.culture == -1 or OPT_LARGER in W.options:
                    n = 9
                    for i in range(9, 37):
                        if i in city.working:
                            n = 21
                    for i in range(21, 37):
                        if i in city.working:
                            n = 37
                out.append((city, radius(city, n)))
    return out


def canHave(p, b):
    info = W.bonuses[b]
    if p.bonus >= 0 or p.feature in NOBONUS_FEATURES or p.city is not None:
        return False
    return p.terrain in info.terrains or (p.feature in info.features and p.terrain in info.fterrains)


def eligibleCities(b):
    """the orbital cities whose radius holds a free plot for b (before placement)"""
    out = []
    for city, rad in orbitalCities():
        for j in rad:
            if canHave(W.plots[j], b):
                out.append((city, rad))
                break
    return out


def copiesOf(b):
    out = []
    for j in range(len(W.plots)):
        if W.plots[j].bonus == b:
            out.append(j)
    return out


def chebyshev(i, j):
    return max(abs(i % W.w - j % W.w), abs(i // W.w - j // W.w))


def snapshot():
    return [p.bonus for p in W.plots]


def callback(fn, *args):
    W.inCallback = True
    try:
        return fn(*args)
    finally:
        W.inCallback = False


def gateCalls(fn, *args):
    """(result, engine calls, random numbers drawn) of a test-time function (never inside a callback)"""
    n0 = CALLS[0]
    d0 = len(W.draws)
    r = fn(*args)
    return r, CALLS[0] - n0, len(W.draws) - d0


def lastLog():
    if H.surveyLog:
        return H.surveyLog[-1]
    return (-1, -1, 0, 0, {}, None, {}, {})


def survey(iPlayer=0):
    callback(REI.hzFirmamentDoSurvey, (3, Data(iPlayer)))


def prospect(iPlayer=0):
    callback(sys.modules['HzTapestry'].doProspect, (1, Data(iPlayer)))


def canSurvey(iPlayer=0):
    return REI.hzFirmamentCanSurvey((Data(iPlayer),))


def canProspect(iPlayer=0):
    return sys.modules['HzTapestry'].canProspect((Data(iPlayer),))


def nextTurn():
    W.turn += 1


def guaranteeChecks(label, before):
    """every BR resource that had an eligible orbital city before the placement now has a copy inside the radius of
    such a city; no copy on a city plot; copies only on the resource's own terrain"""
    bad = []
    nGuar = 0
    for b in W.br:
        el = before[b]
        copies = copiesOf(b)
        if el:
            nGuar += 1
            inside = 0
            for city, rad in el:
                for j in copies:
                    if j in rad:
                        inside = 1
            if not inside:
                bad.append(W.bonuses[b].t)
        for j in copies:
            p = W.plots[j]
            if p.city is not None or p.terrain not in W.bonuses[b].terrains:
                bad.append(W.bonuses[b].t + ' on a city or a wrong terrain')
    check(not bad, '%s: each of the %d resources that an orbital city can reach has a copy inside such a city\'s '
                   'radius; none on a city plot or a foreign terrain %s' % (label, nGuar, bad[:3]))


def spacingChecks(label):
    bad = []
    for b in W.br:
        r = W.bonuses[b].unique + W.ws
        cs = copiesOf(b)
        for a in range(len(cs)):
            for k in range(a + 1, len(cs)):
                if chebyshev(cs[a], cs[k]) <= r:
                    bad.append((W.bonuses[b].t, cs[a], cs[k]))
    check(not bad, '%s: copies of one resource keep the engine\'s spacing (own range + world size), the first copy '
                   'included %s' % (label, bad[:2]))


def drawChecks(label):
    names = {}
    outside = 0
    for s, inside in W.draws:
        names[s] = 1
        if not inside:
            outside += 1
    other = [s for s in names.keys() if s not in DRAW_NAMES]
    check(not other and not outside and not W.badDraws,
          '%s: random numbers only inside callbacks and only the named ones (%s); map RNG / setBonusType only in '
          'callbacks %s' % (label, ', '.join(sorted(names.keys())), (other, outside, W.badDraws[:2])))


# ================================================================================================ 1. the gate
say('')
say('1. The gate: a human, outside WorldBuilder, two thirds missing, ground, round 7 first')
newWorld(trPresent=True)
useTapestry(HzT)
r, n, d = gateCalls(canSurvey, 1)
check(r is False and d == 0, 'AI player: no (%d engine calls)' % n)
check(n <= 4, 'AI player: at most four engine calls (%d)' % n)
W.worldBuilder = True
check(canSurvey(0) is False, 'WorldBuilder: no')
W.worldBuilder = False
r, n, d = gateCalls(canSurvey, 0)
check(r is True and d == 0, 'human, round 7\'s resources on the map, round 9\'s missing: yes, no random number drawn '
                            '(%d engine calls, one scan)' % n)
r2, n2, d2 = gateCalls(canSurvey, 0)
check(r2 is True and n2 < n // 5, 'asked again in the same turn: the scan is remembered (%d engine calls)' % n2)
check(canProspect(0) is False, 'round 7\'s Prospectors stay silent (its 17 present: 14 of 31 missing is under two thirds)')
H.setTestMode(True, 0)
check(canSurvey(1) is False and canSurvey(0) is True, 'test switch: the ACTIVE player (0) is asked, an AI (1) is not')
H.setTestMode(True, 2)
check(REI.hzFirmamentCanSend((3, Data(0))) is False, 'test switch 2: choice 1 not possible (the AI takes choice 2)')
H.setTestMode(False, 0)
check(REI.hzFirmamentCanSend((3, Data(0))) is True, 'choice 1 possible when ground exists')
W.network = True
H.resetCaches()
r, n, d = gateCalls(canSurvey, 0)
check(r is True and n < 400, 'network game: yes without a map scan (%d engine calls; a scan costs thousands)' % n)
W.network = False
# ten of the fourteen present: under two thirds missing
newWorld(trPresent=True, brPresent=list(range(BR_FIRST, BR_FIRST + 10)))
useTapestry(HzT)
check(canSurvey(0) is False, 'ten of the 14 already on the map (4 missing, under two thirds): no')
newWorld(trPresent=True, brPresent=list(range(BR_FIRST, BR_FIRST + 4)))
useTapestry(HzT)
check(canSurvey(0) is True, 'four on the map (10 of 14 missing, at least two thirds): yes')

# help texts
newWorld(trPresent=True)
useTapestry(HzT)
h1 = REI.hzFirmamentSurveyHelp((3, Data(0)))
h2 = REI.hzFirmamentSurveyHelp((4, Data(0)))
check(h1.startswith('TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP|14') and h1.count(', ') == 13 and
      'BONUS_HZ_LAGRANGE_POINT' in h1 and h1.endswith('.'),
      'help of choice 1: 14 kinds, all 14 names (%s...)' % h1[:60])
check(h2 == 'TXT_KEY_EVENT_HZ_LODES_SURVEY_2_HELP|', 'help of choice 2: the question will not come again')
check(len(W.draws) == 0 and not W.badDraws, 'the gate, the help and choice 1\'s test drew no random number')

# ================================================================================================ 2. case table
say('')
say('2. The case table (prospectors_BR.md 1)')
# A. game begun with round 7 installed: round 7 never asks again, round 9 asks once
newWorld(trPresent=True, turn=300)
useTapestry(HzT)
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
check(canProspect(0) is False and canSurvey(0) is True, 'A (round 7\'s resources stand): round 7 silent, round 9 asks')
tr0 = snapshot()
survey(0)
log = lastLog()
check(log[2] >= 14 and log[3] == 14, 'A: choice 1 placed %d finds of %d kinds' % (log[2], log[3]))
guaranteeChecks('A', before)
spacingChecks('A')
wantOk = []
for b in W.br:
    t = W.bonuses[b].t
    if len(copiesOf(b)) != log[6].get(t, -1):
        wantOk.append((t, len(copiesOf(b)), log[6].get(t)))
check(not wantOk, 'A: every resource has exactly the engine\'s count of copies, the first copy counted among them %s'
      % wantOk[:3])
changed = [j for j in range(len(W.plots)) if tr0[j] != W.plots[j].bonus and W.plots[j].bonus not in W.br]
check(not changed, 'A: no other resource placed or moved')
check(len(log[7]) == len([b for b in W.br if before[b]]),
      'A: surveyLog names a first copy for each resource an orbital city reaches (%d)' % len(log[7]))
drawChecks('A')
asked = 0
for k in range(12):
    nextTurn()
    if canSurvey(0):
        asked += 1
H.resetCaches()
HzT.resetCaches()
if canSurvey(0):
    asked += 1
check(asked == 0, 'A: never again - 12 later turns and a reload: the gate stays false (copies on the map)')
check(canProspect(0) is False, 'A: round 7 still silent after the survey')
toHuman = [m for m in MSGS if m[0] == 0]
check(len(toHuman) == len(MSGS) and MSGS and MSGS[0][1].startswith('TXT_KEY_HZ_LODES_DONE|'),
      'A: the report goes to the player who chose: a summary line first (%s)' % (MSGS and MSGS[0][1] or ''))
near = [m for m in MSGS if m[1].startswith('TXT_KEY_HZ_LODES_NEAR|')]
found = [m for m in MSGS if m[1].startswith('TXT_KEY_HZ_LODES_FOUND|')]
check(len(near) == len(log[7]) and len(near) + len(found) == 14,
      'A: one line per resource: %d "found near <city>" (pointing at the first copy), %d "<n> found"'
      % (len(near), len(found)))
okAt = 1
for m in near:
    if m[2] < 0:
        okAt = 0
check(okAt, 'A: every "found near" line points at its plot')

# B. game older than round 7, round 7's question pending: round 7 asks; choice 1 places both sets with the guarantee
newWorld(trPresent=False, turn=50)
useTapestry(HzT)
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
check(canProspect(0) is True, 'B (nothing of rounds 7 and 9 on the map): round 7\'s question comes')
check(canSurvey(0) is False, 'B: round 9 waits in that turn (round 7\'s gate holds)')
check(canSurvey(0) is False, 'B: ... also when asked again in the same turn')
prospect(0)
guaranteeChecks('B: round 7\'s choice 1', before)
spacingChecks('B')
trPlaced = len([b for b in W.tr if copiesOf(b)])
check(trPlaced == 17, 'B: round 7\'s own 17 resources placed as well (%d)' % trPlaced)
drawChecks('B')
asked = 0
for k in range(10):
    nextTurn()
    if canSurvey(0):
        asked += 1
check(asked == 0, 'B: round 9 never asks afterwards (its resources stand)')
check(not HzT._errors and not H._errors, 'B: no failure logged (%s %s)' % (HzT._errors, H._errors))

# B2. the same game, round 7 declined: round 9 asks the next turn
newWorld(trPresent=False, turn=50)
useTapestry(HzT)
check(canProspect(0) is True and canSurvey(0) is False, 'B2: turn 50 - round 7 asks, round 9 waits')
nextTurn()
check(canProspect(0) is True, 'B2: turn 51 - round 7\'s gate still holds (its question was declined)')
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
check(canSurvey(0) is True, 'B2: turn 51 - round 9 asks')
survey(0)
guaranteeChecks('B2', before)
check(not [b for b in W.tr if copiesOf(b)], 'B2: round 9 placed none of round 7\'s resources')
nextTurn()
check(canSurvey(0) is False, 'B2: turn 52 - never again')

# B3. declined, then saved and reloaded before the next turn: the one-turn wait happens once more
newWorld(trPresent=False, turn=50)
useTapestry(HzT)
canProspect(0)
canSurvey(0)
nextTurn()
H.resetCaches()
HzT.resetCaches()
check(canSurvey(0) is False, 'B3: after a reload the wait happens once more (turn 51)')
nextTurn()
check(canSurvey(0) is True, 'B3: ... and the question comes at turn 52')
newWorld(trPresent=False, turn=80)
useTapestry(HzT)
canSurvey(0)
W.turn = 20
check(canSurvey(0) is False, 'B3: another (earlier) game loaded in the same session: it waits there as well')

# C. round 7 asked and answered long ago (declined): round 9 waits one turn, then asks once
newWorld(trPresent=False, turn=400)
useTapestry(HzT)
c1 = canSurvey(0)
nextTurn()
c2 = canSurvey(0)
survey(0)
nextTurn()
c3 = canSurvey(0)
check(c1 is False and c2 is True and c3 is False, 'C (round 7 declined long ago): waits one turn, asks once, never again')

# D. without round 7's module the survey is not possible; the wrappers never raise
newWorld(trPresent=True)
sys.modules['HzTapestry'] = None
check(canSurvey(0) is False, 'D: HzTapestry missing: no question (round 9 places with round 7\'s functions)')
survey(0)
check(not [b for b in W.br if copiesOf(b)], 'D: ... and a callback places nothing')
useTapestry(HzT)
sys.modules['HzFirmament'] = None
check(REI.hzFirmamentCanSurvey((Data(0),)) is False and REI.hzFirmamentCanSend((3, Data(0))) is False and
      REI.hzFirmamentSurveyHelp((3, Data(0))) == u'', 'D: HzFirmament missing: the wrappers return their defaults')
REI.hzFirmamentDoSurvey((3, Data(0)))
check(True, 'D: hzFirmamentDoSurvey without the module returns quietly')
sys.modules['HzFirmament'] = H

# ================================================================================================ 3. the guarantee
say('')
say('3. The first copy: which city, which plot')
LAG = BR_FIRST + 1        # BONUS_HZ_LAGRANGE_POINT, cislunar


def oneCity(own='all', culture=1, working=(), options=()):
    """a map with one cislunar habitat of player 0 and nothing near it but cislunar space"""
    newWorld(cities=[(0, 30, 15, 'Lone', own, culture, working)], trPresent=True)
    for o in options:
        W.options[o] = 1
    useTapestry(HzT)
    city = W.players[0].cityList[0]
    return city


def tierOf(j, owner):
    p = W.plots[j]
    k = 0
    if p.improvement >= 0:
        k = 4
    if p.owner != owner:
        k += 2
    if p.feature >= 0:
        k += 1
    return k


def runFirst(b):
    scan = HzT._scanFor([b])
    lPlaced = []
    got = callback(H.firstCopy, scan, b, lPlaced)
    return got, lPlaced


# tiers: shape the radius of the lone city so that tier k is the best present, for k = 0..7
tierOk = []
for want in range(8):
    city = oneCity()
    rad = radius(city, 21)
    for idx in range(len(rad)):
        j = rad[idx]
        p = W.plots[j]
        k = idx % 8                     # spread the 20 plots over the eight tiers
        p.improvement = -1
        p.owner = 0
        p.feature = -1
        if k >= 4:
            p.improvement = 1
        if k % 4 >= 2:
            p.owner = 1
        if k % 2 == 1:
            p.feature = F['FEATURE_PLANETARY_RING']
        if k < want:
            p.terrain = T['TERRAIN_LUNAR']      # not ground for the resource: the better tiers are empty
    got, lPlaced = runFirst(LAG)
    if got is None or tierOf(got[2], 0) != want:
        tierOk.append((want, got and tierOf(got[2], 0)))
check(not tierOk, 'tier order (owned unimproved, its feature plots, other unimproved, features, then the same '
                  'improved): with tiers 0..k-1 empty the plot comes from tier k, for k = 0..7 %s' % tierOk)
city = oneCity()
got, lPlaced = runFirst(LAG)
check(got is not None and got[2] != 15 * W.w + 30 and W.plots[got[2]].city is None, 'never the city\'s own plot')
check(lPlaced == [(got[2] % W.w, got[2] // W.w)], 'the copy is the first entry of the resource\'s list')
check(W.counts.get(LAG) == 1, 'placed with setBonusType: the map count is 1')
got2, l2 = runFirst(LAG)
check(got2 is None, 'a resource that has a copy gets no second "first copy"')
got3, l3 = runFirst(BR_FIRST + 14)     # first TR resource: not one of LODES
check(got3 is None and not l3, 'a resource outside LODES is left alone')
# radius rules
city = oneCity()
scan = HzT._scanFor([LAG])
check(len(H._cityPlots(city, scan)) == 20, 'radius: 20 plots around a city with a culture level (radius 2)')
city = oneCity(working=(1, 30))
scan = HzT._scanFor([LAG])
check(len(H._cityPlots(city, scan)) == 36, 'radius: 36 plots when the city works a radius-3 plot (the O\'Neill radius)')
city = oneCity(culture=-1)
scan = HzT._scanFor([LAG])
check(len(H._cityPlots(city, scan)) == 8, 'radius: 8 plots for a city without a culture level')
city = oneCity(culture=-1, working=(12,))
scan = HzT._scanFor([LAG])
check(len(H._cityPlots(city, scan)) == 20, '... 20 when it works a radius-2 plot')
city = oneCity(options=(OPT_LARGER,))
scan = HzT._scanFor([LAG])
check(len(H._cityPlots(city, scan)) == 8, 'radius: 8 plots with the "larger cities" option (the radius is unknown)')
# ground only on the third ring
city = oneCity()
for j in radius(city, 21):
    W.plots[j].terrain = T['TERRAIN_LUNAR']
got, l = runFirst(LAG)
check(got is None, 'ground only beyond radius 2 and the city works nothing there: no first copy')
city = oneCity(working=(25,))
for j in radius(city, 21):
    W.plots[j].terrain = T['TERRAIN_LUNAR']
got, l = runFirst(LAG)
check(got is not None and got[2] in radius(city, 37) and got[2] not in radius(city, 21),
      '... and with the O\'Neill radius in use: the copy goes on the third ring')
# non-orbital cities never count
newWorld(cities=[(0, 3, int(40 * 0.32) + 1, 'Tranquility', 'all', 1, ()), (0, 30, 5, 'Memphis', 'all', 1, ())],
         trPresent=True)
useTapestry(HzT)
got, l = runFirst(LAG)
check(got is None, 'a Luna city and an Earth city are not orbital cities: no first copy')
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
survey(0)
check(len([b for b in W.br if copiesOf(b)]) == 14 and not H._errors,
      '... the survey then places every resource uniformly, without an error')
# no orbital city at all, and the one eligible city of another player
newWorld(cities=[], trPresent=True)
useTapestry(HzT)
survey(0)
check(len([b for b in W.br if copiesOf(b)]) == 14 and not H._errors and lastLog()[7] == {},
      'no city anywhere: every resource placed uniformly, no first copy, no error')
newWorld(cities=[(3, 30, 15, 'Drift', 'none', 0, ())], trPresent=True)
useTapestry(HzT)
got, l = runFirst(LAG)
check(got is not None and got[0] == 3 and got[2] in radius(W.players[3].cityList[0], 21),
      'a barbarian habitat counts like any other (owner 3)')
newWorld(cities=[(2, 30, 15, 'Ghost', 'all', 1, ())], trPresent=True)
useTapestry(HzT)
got, l = runFirst(LAG)
check(got is None, 'a dead player\'s city does not count')
# a copy from the engine's own discovery: no first copy; the uniform copies keep their distance from it
newWorld(trPresent=True, brPresent=[LAG])
useTapestry(HzT)
had = copiesOf(LAG)
survey(0)
check(lastLog()[7].get('BONUS_HZ_LAGRANGE_POINT') is None and had[0] in copiesOf(LAG),
      'a resource the engine\'s discovery placed already: no first copy, its copy stays')
spacingChecks('with an earlier copy')
# the random city is drawn among ALL eligible cities: over many seeds every eligible city is chosen at least once
seen = {}
for s in range(1, 41):
    newWorld(trPresent=True, seed=s)
    useTapestry(HzT)
    got, l = runFirst(LAG)
    if got is not None:
        seen[got[1].name] = 1
check(sorted(seen.keys()) == sorted(['Aurora', 'Hesperus']),
      'over 40 seeds the first Lagrange Point went to each eligible habitat (%s), never elsewhere' % sorted(seen.keys()))

# ================================================================================================ 4. round 7's path
say('')
say('4. Round 7\'s Prospectors with and without the BA patch')
newWorld(trPresent=False, turn=50, seed=5)
useTapestry(HzT0)
prospect(0)
plain = snapshot()
newWorld(trPresent=False, turn=50, seed=5)
useTapestry(HzT)
sys.modules['HzFirmament'] = None
prospect(0)
noMod = snapshot()
sys.modules['HzFirmament'] = H
check(plain == noMod and not HzT._errors, 'patched round 7 without HzFirmament.py places exactly what the unpatched '
                                          'module places (same seed: every plot equal)')
# how often would plain uniform placement miss the habitats? (shows that the guarantee matters on this map)
newWorld(trPresent=False, turn=50, seed=5)
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
W2 = plain
miss = 0
for b in W.br:
    if before[b]:
        hit = 0
        for city, rad in before[b]:
            for j in rad:
                if W2[j] == b:
                    hit = 1
        if not hit:
            miss += 1
check(miss > 0, 'without the guarantee %d of the reachable resources land outside every habitat\'s radius '
                '(the test map discriminates)' % miss)
# the bench's fault (2026-11-16, S4): isWorkingPlot called with an index. The fakes now refuse that as the binding does
probe = W.players[0].cityList and W.players[0].cityList[0] or City(0, 30, 15, 'Probe')
nSig = len(SIGERR)
try:
    probe.isWorkingPlot(25)
    refused = False
except TypeError:
    refused = True
check(refused and len(SIGERR) == nSig + 1, 'the fake CyCity.isWorkingPlot refuses an index (TypeError, as the real '
                                         'binding isWorkingPlot(const CyPlot&) did in the game)')
del SIGERR[nSig:]
# the work-radius test fails in every habitat: the cities still count with the smaller, certain radius
newWorld(trPresent=False, turn=50, seed=5)
useTapestry(HzT)
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
W.raiseIn = 'isWorkingPlot'
nExc = len(EXC)
prospect(0)
W.raiseIn = None
check(len([b for b in W.br if copiesOf(b)]) == 14 and len([b for b in W.tr if copiesOf(b)]) == 17 and
      H._errors == ['work radius'] and len(EXC) - nExc == len(orbitalCities()),
      'every habitat\'s isWorkingPlot raises: round 7 still places all 31, logged once as "work radius", each of the '
      '%d habitats tried once (%s, %d)' % (len(orbitalCities()), H._errors, len(EXC) - nExc))
guaranteeChecks('... and the habitats still take the first copies (radius 2)', before)
del H._errors[:]
# a habitat whose engine calls fail before the radius: left out, the others count
newWorld(trPresent=True)
useTapestry(HzT)
W.players[0].cityList[0].getCultureLevel = None     # Aurora's binding broken: calling it raises TypeError
survey(0)
check(H._errors == ['orbital city'] and len(lastLog()[7]) >= 12,
      'one habitat whose engine calls fail is left out ("orbital city"), the others still take first copies (%d)'
      % len(lastLog()[7]))
del H._errors[:]
# every habitat fails: no first copy, all placed uniformly
newWorld(trPresent=False, turn=50, seed=5)
useTapestry(HzT)
W.raiseIn = 'getCultureLevel'
prospect(0)
W.raiseIn = None
check(len([b for b in W.br if copiesOf(b)]) == 14 and H._errors == ['orbital city'],
      'every habitat fails: no first copy, round 7 still places all 31, logged once (%s)' % H._errors)
del H._errors[:]
# the exception text reaches the log line (PythonErr.log in the game)
class Rec(object):
    def __init__(self):
        self.t = []

    def write(self, s):
        self.t.append(s)


rec = Rec()
oldErr = sys.stderr
sys.stderr = rec
try:
    try:
        raise TypeError('No registered converter')
    except:
        H._log('probe')
finally:
    sys.stderr = oldErr
check(''.join(rec.t).find('HzFirmament: probe failed (TypeError: No registered converter) - safe default used') >= 0,
      'the log line names the exception: %r' % ''.join(rec.t)[:90])
del H._errors[:]
check(not HzT._errors, '... and round 7 itself logged nothing')

# ================================================================================================ 5. no ground
say('')
say('5. Maps without ground')
newWorld(space=False, cities=[(0, 30, 20, 'Memphis', 'all', 1, ())], trPresent=True)
useTapestry(HzT)
r, n, d = gateCalls(canSurvey, 0)
check(r is False, 'a map without open space: no question (%d engine calls, one scan)' % n)
r, n2, d = gateCalls(canSurvey, 0)
nextTurn()
r3, n3, d = gateCalls(canSurvey, 0)
check(r is False and r3 is False and n2 < 100 and n3 < 100,
      '"no ground" is remembered for the session: no further scan (%d, %d engine calls)' % (n2, n3))
check(REI.hzFirmamentCanSend((3, Data(0))) is False, 'choice 1 not possible there')
check(REI.hzFirmamentSurveyHelp((3, Data(0))) == 'TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP_NONE|', 'help: no place for them')
survey(0)
check(not [b for b in W.br if copiesOf(b)] and MSGS and MSGS[0][1] == 'TXT_KEY_HZ_LODES_NONE|' and not H._errors,
      'a callback anyway: nothing placed, "found nothing" reported, no error')

# ================================================================================================ 6. the report
say('')
say('6. The report')
newWorld(trPresent=True)
useTapestry(HzT)
for b in W.br[:3]:
    del W.teams[0].techs[W.bonuses[b].reveal]
for p in W.plots:
    if p.y > int(W.h * 0.66):
        p.revealed = {}
survey(0)
lines = [m[1] for m in MSGS]
check(len(MSGS) == 1 + 11, 'three reveal technologies unknown: summary + 11 resource lines (%d)' % len(MSGS))
hidden = [m for m in MSGS if m[1].startswith('TXT_KEY_HZ_LODES_') and m[1].find('TNO') < 0 and
          (m[1].find('SCATTERED') >= 0 or m[1].find('HELIOPAUSE') >= 0 or m[1].find('GRAVITATIONAL') >= 0)]
check(len(hidden) == 3 and not [m for m in hidden if m[2] >= 0 or not m[1].startswith('TXT_KEY_HZ_LODES_FOUND|')],
      'resources whose plots the team has not revealed: "<n> found" without a pointer, no city named')
newWorld(trPresent=True)
useTapestry(HzT)
callback(REI.hzFirmamentDoSurvey, (3, Data(1)))
check(not MSGS and lastLog()[1] == 1, 'chosen by an AI (test runs): placed, no message')

# ================================================================================================ 7. cost
say('')
say('7. Cost on a map of the player\'s size (21,600 plots, 200 orbital cities, as the player\'s Large WorldBuilder map)')
bigCities = []
k = 0
for y in range(37, 120, 5):
    for x in range(4, 180, 15):
        if zone(y, 120) not in ('EARTH', 'TERRAIN_ORBIT') and k < 200:
            iOwner = 0
            if k >= 160:
                iOwner = 1
            bigCities.append((iOwner, x, y, 'Habitat %d' % k, 'all', 2, (1, 2, 3, 25)))
            k += 1
newWorld(w=180, h=120, ws=4, cities=bigCities, trPresent=True, turn=500)
useTapestry(HzT)
nOrb = len(orbitalCities())
before = {}
for b in W.br:
    before[b] = eligibleCities(b)
t0 = clock and clock()
r, nGate, d = gateCalls(canSurvey, 0)
t1 = clock and clock()
r2, nGate2, d2 = gateCalls(canSurvey, 0)
n0 = CALLS[0]
t2 = clock and clock()
survey(0)
t3 = clock and clock()
nCb = CALLS[0] - n0
log = lastLog()
say('  %d orbital cities; the question\'s turn: %d engine calls (one scan), asked again %d; the callback %d engine calls'
    % (nOrb, nGate, nGate2, nCb))
say('  at 2.5 microseconds per real engine call: question %.0f ms, callback %.0f ms (round 8 measured a 17-resource scan '
    'of these 21,600 plots at 310 ms)' % (nGate * 0.0025, nCb * 0.0025))
if clock:
    say('  fake-engine wall time: question %.0f ms, callback %.0f ms; finds %d of %d kinds, %d first copies'
        % ((t1 - t0) * 1000, (t3 - t2) * 1000, log[2], log[3], len(log[7])))
check(r is True and nGate * 0.0025 < 600 and nCb * 0.0025 < 1500,
      'question under 0.6 s and callback under 1.5 s (estimate)')
check(len(log[7]) == 14 and log[3] == 14, 'all 14 resources placed, each with a first copy near a habitat')
guaranteeChecks('cost map', before)
spacingChecks('cost map')
drawChecks('cost map')
nextTurn()
r, nAfter, d = gateCalls(canSurvey, 0)
check(r is False and nAfter <= 40, 'every later turn: %d engine calls for the human player (stored counts only)' % nAfter)
r, nAI, d = gateCalls(canSurvey, 1)
check(nAI <= 4, 'an AI player: %d engine calls per turn' % nAI)

say('')
check(not UNKNOWN, 'no API outside the fakes was used: %s' % sorted(dict.fromkeys(UNKNOWN).keys())[:10])
check(not SIGERR, 'every engine call had the argument kinds of the real binding (Cy*.h): %s' % SIGERR[:5])
check(not H._errors and not HzT._errors, 'no failure logged in the normal runs: %s %s' % (H._errors, HzT._errors))
say('  exceptions caught by the modules\' own handlers during the whole run (the one provoked in section 4 expected):')
for e in EXC:
    say('    ' + e)
say('')
say('RESULT: %d checks failed' % len(FAIL))
for f in FAIL:
    say('  FAILED: ' + f)
out = open(HZ_OUT, 'w')
out.write('\n'.join(LINES) + '\n')
out.close()
