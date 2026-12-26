# Offline test of HzWorldwright.py (batch KP, round 12). Runs UNCHANGED under the game's own interpreter (python24.dll,
# Python 2.4.1, no standard library beyond the builtins) and under Python 3:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\KP\_work\run_py24.ps1
#       -Script <HZ>\staging\KP\_work\test_worldwright.py -Dir <HZ> -Out <HZ>\staging\KP\_work\out_py24.txt
#   python test_worldwright.py <HZ> <HZ>\staging\KP\_work\out_py3.txt
# The engine is faked by classes that have ONLY the methods the module may call (anything else raises), counted per
# call. The world: a 200 x 200 map (40,000 plots), 35 cities of 6 players (the player's game: 35 cities), Mars, the
# Moon and Venus of the Giant C2C_Sol sizes (staging/KS/_work/body_counts.tsv: 97 / 89 / 69 plots).
# The save is BugData's pickle in the game; here the record goes through marshal (plain data only - the same rule).
import sys
import marshal
import time

if 'HZ_DIR' not in globals():
    HZ_DIR = sys.argv[1]
    HZ_OUT = sys.argv[2]
KP = HZ_DIR + "/staging/KP"
ModuleType = type(sys)


def clock():
    f = getattr(time, "perf_counter", None)
    if f is None:
        f = time.clock
    return f()


RESULTS = []
INFO = []


def check(name, ok, detail=""):
    RESULTS.append((name, not not ok, str(detail)))


def info(s):
    INFO.append(s)


CALLS = [0]
FLAGS = {"roadLooks": True, "moreLooks": True, "engine15": True, "turnApi": False, "sdBroken": False, "mapEvent": False, "layerCall": True}


class Counted(object):
    def __getattribute__(self, name):
        if name[0] != "_":
            CALLS[0] += 1
        return object.__getattribute__(self, name)

# ------------------------------------------------------------------ the generated tables


def loadSource(path, name):
    src = open(path).read().replace("\r\n", "\n")
    mod = ModuleType(name)
    exec(compile(src, path, "exec"), mod.__dict__)
    return mod


D = loadSource(KP + "/Python/Contrib/HzWorldwrightData.py", "HzWorldwrightData")
sys.modules["HzWorldwrightData"] = D

# ------------------------------------------------------------------ infos


class Info(Counted):
    def __init__(self, sType):
        self._t = sType

    def getType(self):
        return self._t


class FeatureInfo(Info):
    def getNumVarieties(self):
        if [1 for b, types in D.ROAD_COVERS if self._t in types] and FLAGS["roadLooks"]:
            if self._t in D.PLAIN_LOOKS and FLAGS["moreLooks"]:
                return max(D.PLAIN_LOOKS[self._t]) + 1
            return D.ROAD_COVER_VARIETIES
        return 3


class ImpInfo(Info):
    def __init__(self, sType, valid):
        Info.__init__(self, sType)
        self._valid = valid

    def getTerrainMakesValid(self, i):
        return i in self._valid

    def isHillsMakesValid(self):
        return False


class BonusInfo(Info):
    def __init__(self, sType, valid):
        Info.__init__(self, sType)
        self._valid = valid

    def isTerrain(self, i):
        return i in self._valid


class SpeedInfo(Counted):
    def __init__(self, p):
        self._p = p

    def getSpeedPercent(self):
        return self._p


REG = {}
IDX = {}


def reg(kind, sType, inf=None):
    if (kind, sType) in IDX:
        return IDX[(kind, sType)]
    lst = REG.setdefault(kind, [])
    if inf is None:
        inf = Info(sType)
    lst.append(inf)
    IDX[(kind, sType)] = len(lst) - 1
    return len(lst) - 1


def T(kind, sType):
    return IDX[(kind, sType)]


def registerInfos():
    REG.clear()
    IDX.clear()
    reg("build", "BUILD_FARM")
    for row in D.WORKS:
        reg("build", row[0])
    reg("build", "BUILD_HZ_NOT_INSTALLED_PROBE")
    for row in D.WORKS:
        if row[4]:
            reg("improvement", row[4], ImpInfo(row[4], ()))
    for fam in getattr(D, "CANALS", ()):
        for t in fam:
            reg("improvement", t, ImpInfo(t, ()))
    reg("improvement", "IMPROVEMENT_WATCHTOWER", ImpInfo("IMPROVEMENT_WATCHTOWER", ()))
    for t in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_MARSH", "TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_COAST",
              "TERRAIN_OCEAN", "TERRAIN_LAKE_SHORE", "TERRAIN_SPACE"):
        reg("terrain", t)
    for b in D.BODIES:
        for t in list(b[1]) + list(b[2]):
            reg("terrain", t)
        if b[3]:
            reg("terrain", b[3])
    reg("terrain", "TERRAIN_LUNAR_RILLE")
    reg("terrain", "TERRAIN_LUNAR_MARE")
    reg("improvement", "IMPROVEMENT_FARM", ImpInfo("IMPROVEMENT_FARM", ()))
    reg("improvement", "IMPROVEMENT_MARS_HABITAT", ImpInfo("IMPROVEMENT_MARS_HABITAT", (T("terrain", "TERRAIN_GREEN_MARS"),)))
    reg("improvement", "IMPROVEMENT_MARS_MINE", ImpInfo("IMPROVEMENT_MARS_MINE", ()))
    reg("bonus", "BONUS_MARTIAN_ORE", BonusInfo("BONUS_MARTIAN_ORE", ()))
    for s in D.STAGES:
        if s["kind"] == "feature":
            reg("feature", s["to"], FeatureInfo(s["to"]))
        if s["from_feature"]:
            reg("feature", s["from_feature"], FeatureInfo(s["from_feature"]))
    reg("feature", "FEATURE_FOREST", FeatureInfo("FEATURE_FOREST"))
    reg("feature", "FEATURE_PLATY_OLYMPUS_MONS", FeatureInfo("FEATURE_PLATY_OLYMPUS_MONS"))
    reg("route", "ROUTE_ROAD")
    for t, k in D.ROAD_KINDS:
        reg("route", t)
    for m in D.MARKERS:
        reg("building", m[1])
    for f in D.FEEDS:
        reg("building", f[0])
    for s in D.STAGES:
        for n in s["needs"]:
            alts = [n]
            if isinstance(n, list):
                alts = n
            for k, t in alts:
                if k in ("building", "ww"):
                    reg("building", t)
                elif k in ("project", "tech"):
                    reg(k, t)
        for p, alts in s["bonus"]:
            for k, t in alts:
                if k in ("building", "ww"):
                    reg("building", t)
                else:
                    reg(k, t)
        for t in s["seeds"]:
            reg("building", t)
    reg("building", "BUILDING_FILLER")
    for t in sorted(D.STORIES.keys()):
        reg("trigger", t)
        reg("event", "EVENT" + t[len("EVENTTRIGGER"):] + "_1")
    reg("trigger", "EVENTTRIGGER_HZ_KE_NOT_IN_TABLE")
    for e in D.SHARE_EVENTS:
        reg("event", e)
    for k in ("building", "build", "improvement", "terrain", "feature", "project", "tech", "trigger", "event", "bonus"):
        REG.setdefault(k, [])

# ------------------------------------------------------------------ the world


W = 200
H = 200
MAXPC = 40
MAXP = 50
WORLD = {}


def dist(x1, y1, x2, y2):
    dx = abs(x1 - x2)
    dy = abs(y1 - y2)
    if dx > dy:
        return dx
    return dy


class Plot(Counted):
    def __init__(self, x, y):
        self._x = x
        self._y = y
        self._pt = 2
        self._ter = 0
        self._feat = -1
        self._imp = -1
        self._bonus = -1
        self._owner = -1
        self._n = False
        self._w = False
        self._city = None
        self._var = -1
        self._upg = 0
        self._l1 = -1
        self._route = -1

    def __getattribute__(self, name):
        if name in ("updateIrrigated", "updatePlotGroup") and not FLAGS["engine15"]:
            raise AttributeError(name)
        if name == "changeImprovementInLayer" and not FLAGS["layerCall"] and WORLD.get("fromModule"):
            raise AttributeError(name)
        return Counted.__getattribute__(self, name)

    def getX(self):
        return self._x

    def getY(self):
        return self._y

    def isWater(self):
        return self._pt == 3

    def isHills(self):
        return self._pt == 1

    def getTerrainType(self):
        return self._ter

    def getFeatureType(self):
        return self._feat

    def getFeatureVariety(self):
        return self._var

    def getRouteType(self):
        return self._route

    def setFeatureType(self, f, v):
        WORLD["changes"].append(("F", self._x, self._y, f))
        if f != self._feat:
            self._pic = v                   # CvPlot::updateFeatureSymbol: a new picture only for a new feature type
        self._feat = f
        self._var = v

    def setTerrainType(self, t, a, b):
        WORLD["changes"].append(("T", self._x, self._y, t))
        self._ter = t

    def getImprovementType(self):
        return self._imp

    def getImprovementInLayer(self, i):
        if i == 0:
            return self._imp
        if i == 1:
            return self._l1
        return -1

    def changeImprovementInLayer(self, iLayer, iImp):
        """CvPlot::changeImprovementInLayer for the primary: the timer restarts (startLayerUpgradeTimer), the engine
        fires improvementBuilt / improvementDestroyed from inside (CvPlot.cpp 8393-8398); complementaries stay."""
        old = self._imp
        if old == iImp:
            return True
        setImp(self, iImp)
        self._upg = 0
        WORLD["layerChanges"][0] += 1
        if iImp >= 0:
            HW.onImprovementBuilt((iImp, self._x, self._y))
        else:
            HW.onImprovementDestroyed((old, self._owner, self._x, self._y))
        return True

    def setImprovementType(self, iImp):
        self._l1 = -1                   # rule G1 may take a complementary away: the module avoids this call
        return Plot.changeImprovementInLayer(self, 0, iImp)

    def getUpgradeTimeLeft(self, iImp, iPlayer):
        ut = WORLD["game"].getImprovementUpgradeTime(iImp)
        rem = 100 * ut
        if self._imp == iImp:
            rem = rem - self._upg
        return (rem + 99) // 100

    def changeImprovementUpgradeProgress(self, i):
        self._upg += 100 * i

    def getBonusType(self, iTeam):
        return self._bonus

    def getOwner(self):
        return self._owner

    def isCity(self):
        return self._city is not None

    def isNOfRiver(self):
        return self._n

    def isWOfRiver(self):
        return self._w

    def isRiver(self):
        if self._n or self._w:
            return True
        a = rawPlot(self._x, self._y + 1)
        b = rawPlot(self._x - 1, self._y)
        return (a is not None and a._n) or (b is not None and b._w)

    def getWorkingCity(self):
        if self._owner < 0:
            return None
        best = None
        for c in WORLD["players"][self._owner]._cities:
            d = dist(self._x, self._y, c._x, c._y)
            if d <= c._radius:
                if best is None or (d, c._id) < best[0]:
                    best = ((d, c._id), c)
        if best is None:
            return None
        return best[1]

    def _isRiverRaw(self):
        if self._n or self._w:
            return True
        a = rawPlot(self._x, self._y + 1)
        b = rawPlot(self._x - 1, self._y)
        return (a is not None and a._n) or (b is not None and b._w)

    def updateIrrigated(self):
        WORLD["repairCalls"][0] += 1

    def updatePlotGroup(self):
        WORLD["repairCalls"][1] += 1


def rawPlot(x, y):
    if x < 0 or y < 0 or x >= W or y >= H:
        return None
    return WORLD["plots"][y * W + x]


class City(Counted):
    def __init__(self, owner, iID, x, y, radius):
        self._owner = owner
        self._id = iID
        self._x = x
        self._y = y
        self._radius = radius
        self._b = {}
        self._fresh = 0

    def __getattribute__(self, name):
        if name == "updateFreshWaterHealth" and not FLAGS["engine15"]:
            raise AttributeError(name)
        return Counted.__getattribute__(self, name)

    def getID(self):
        return self._id

    def getX(self):
        return self._x

    def getY(self):
        return self._y

    def getOwner(self):
        return self._owner

    def hasBuilding(self, i):
        return self._b.get(i, 0) > 0

    def changeHasBuilding(self, i, v):
        if v:
            self._b[i] = 1
        elif i in self._b:
            del self._b[i]

    def updateFreshWaterHealth(self):
        self._fresh += 1

    def getCityIndexPlot(self, i):
        if i == 0:
            return rawPlot(self._x, self._y)
        return rawPlot(self._x + CITY_DX[i - 1], self._y + CITY_DY[i - 1])


CITY_DX = (0, 1, 1, 1, 0, -1, -1, -1, 0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1)
CITY_DY = (1, 1, 0, -1, -1, -1, 0, 1, 2, 2, 1, 0, -1, -2, -2, -2, -1, 0, 1, 2)


class EventData(object):
    def __init__(self, t):
        self.iTurn = t


class Player(Counted):
    def __init__(self, iID, team):
        self._id = iID
        self._team = team
        self._alive = True
        self._human = False
        self._disabled = False
        self._npc = iID >= MAXPC
        self._cities = []
        self._nextID = 0
        self._auto = {}
        self._events = {}

    def __getattribute__(self, name):
        if name == "getEventOccuredTurn" and not FLAGS["turnApi"]:
            raise AttributeError(name)
        return Counted.__getattribute__(self, name)

    def isAlive(self):
        return self._alive

    def isHuman(self):
        return self._human and not self._disabled

    def isHumanDisabled(self):
        return self._disabled

    def isNPC(self):
        return self._npc

    def getTeam(self):
        return self._team

    def getNumCities(self):
        return len(self._cities)

    def cities(self):
        return list(self._cities)

    def getBuildingCount(self, i):
        n = 0
        for c in self._cities:
            if c._b.get(i, 0) > 0:
                n += 1
        return n

    def getImprovementCount(self, i):
        return WORLD["impCount"].get((self._id, i), 0)

    def setAutomatedCanBuild(self, i, v):
        self._auto[i] = v

    def getEventOccured(self, e):
        t = self._events.get(e)
        if t is None or WORLD["game"]._turn - t > 2:
            return None
        return EventData(t)

    def getEventOccuredTurn(self, e):
        return self._events.get(e, -1)


class Team(Counted):
    def __init__(self):
        self._techs = {}

    def isAlive(self):
        return True

    def isHasTech(self, i):
        return i in self._techs

    def getBuildingCount(self, i):
        n = 0
        for pl in WORLD["players"]:
            if pl._team == WORLD["teams"].index(self) and pl._alive:
                for c in pl._cities:
                    if c._b.get(i, 0) > 0:
                        n += 1
        return n


class Game(Counted):
    def __init__(self):
        self._turn = 0
        self._projects = {}
        self._speed = 600

    def getGameTurn(self):
        return self._turn

    def getProjectCreatedCount(self, i):
        return self._projects.get(i, 0)

    def getBuildingCreatedCount(self, i):
        n = 0
        for p in WORLD["players"]:
            for c in p._cities:
                if c._b.get(i, 0) > 0:
                    n += 1
        return n

    def getGameSpeedType(self):
        return 0

    def getImprovementUpgradeTime(self, i):
        t = REG["improvement"][i]._t
        if t.startswith("IMPROVEMENT_HZ_BARGE_CANAL"):
            return 10
        return 0


class Map(Counted):
    def getGridWidth(self):
        return W

    def getGridHeight(self):
        return H

    def isWrapX(self):
        return False

    def isWrapY(self):
        return False

    def numPlots(self):
        return W * H

    def plotByIndex(self, i):
        return WORLD["plots"][i]

    def plot(self, x, y):
        return WORLD["plots"][y * W + x]


class Unit(Counted):
    def __init__(self, owner, iID, plot):
        self._owner = owner
        self._id = iID
        self._plot = plot

    def plot(self):
        return self._plot

    def getOwner(self):
        return self._owner

    def getID(self):
        return self._id


class GlobalContext(Counted):
    def getGame(self):
        return WORLD["game"]

    def getMap(self):
        return WORLD["map"]

    def getPlayer(self, i):
        return WORLD["players"][i]

    def getTeam(self, i):
        return WORLD["teams"][i]

    def getMAX_PLAYERS(self):
        return MAXP

    def getMAX_PC_PLAYERS(self):
        return MAXPC

    def getMAX_TEAMS(self):
        return MAXP

    def getNUM_CITY_PLOTS(self):
        return 21

    def getGameSpeedInfo(self, i):
        return SpeedInfo(WORLD["game"]._speed)

    def getInfoTypeForString(self, s):
        return 7

    def getNumBuildingInfos(self):
        return len(REG["building"])

    def getBuildingInfo(self, i):
        return REG["building"][i]

    def getNumBuildInfos(self):
        return len(REG["build"])

    def getBuildInfo(self, i):
        return REG["build"][i]

    def getNumImprovementInfos(self):
        return len(REG["improvement"])

    def getImprovementInfo(self, i):
        return REG["improvement"][i]

    def getNumTerrainInfos(self):
        return len(REG["terrain"])

    def getTerrainInfo(self, i):
        return REG["terrain"][i]

    def getNumFeatureInfos(self):
        return len(REG["feature"])

    def getFeatureInfo(self, i):
        return REG["feature"][i]

    def getNumProjectInfos(self):
        return len(REG["project"])

    def getProjectInfo(self, i):
        return REG["project"][i]

    def getNumTechInfos(self):
        return len(REG["tech"])

    def getTechInfo(self, i):
        return REG["tech"][i]

    def getNumEventTriggerInfos(self):
        return len(REG["trigger"])

    def getEventTriggerInfo(self, i):
        return REG["trigger"][i]

    def getNumEventInfos(self):
        return len(REG["event"])

    def getEventInfo(self, i):
        return REG["event"][i]

    def getBonusInfo(self, i):
        return REG["bonus"][i]

    def getNumRouteInfos(self):
        return len(REG["route"])

    def getRouteInfo(self, i):
        return REG["route"][i]


MESSAGES = []


class Interface(Counted):
    def addMessage(self, iPlayer, bForce, iTime, text, sound, eType, icon, color, x, y, b1, b2):
        MESSAGES.append((WORLD["game"]._turn, iPlayer, text))


class Translator(Counted):
    def getText(self, key, args):
        return key				# no text file in the fake: the module's English fallback must be used


class Enum(object):
    pass


ext = ModuleType("CvPythonExtensions")
ext.CyGlobalContext = GlobalContext
ext.CyInterface = Interface
ext.CyTranslator = Translator
ext.InterfaceMessageTypes = Enum()
ext.InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT = 2
sys.modules["CvPythonExtensions"] = ext

SD = {}
sdtk = ModuleType("SdToolKit")


def sdGetGlobal(mod, var):
    if FLAGS["sdBroken"]:
        raise RuntimeError("BugData broken (test)")
    return SD.get((mod, var))


def sdSetGlobal(mod, var, val):
    if FLAGS["sdBroken"]:
        raise RuntimeError("BugData broken (test)")
    SD[(mod, var)] = val
    WORLD["stores"][0] += 1


sdtk.sdGetGlobal = sdGetGlobal
sdtk.sdSetGlobal = sdSetGlobal
sys.modules["SdToolKit"] = sdtk

NOTES = []
hist = ModuleType("HzHistory")


def histNote(iPlayer, sType, x=-1, y=-1):
    NOTES.append((iPlayer, sType, x, y))


hist.note = histNote
sys.modules["HzHistory"] = hist

try:
    import traceback
except ImportError:
    tb = ModuleType("traceback")
    tb.print_exc = lambda: None
    sys.modules["traceback"] = tb


class ErrSink(object):
    def __init__(self):
        self.lines = []

    def write(self, s):
        self.lines.append(s)


ERR = ErrSink()
OUTSINK = ErrSink()


def loadModule():
    m = loadSource(KP + "/Python/Contrib/HzWorldwright.py", "HzWorldwright")
    m.LOG_MAX = 1000000             # the tests compare whole logs; the cap itself is test E3
    sys.modules["HzWorldwright"] = m
    return m

# ------------------------------------------------------------------ building the world


def build(speed=600):
    registerInfos()
    WORLD.clear()
    WORLD["changes"] = []
    WORLD["repairCalls"] = [0, 0]
    WORLD["impCount"] = {}
    WORLD["stores"] = [0]
    WORLD["layerChanges"] = [0]
    WORLD["game"] = Game()
    WORLD["game"]._speed = speed
    WORLD["map"] = Map()
    WORLD["teams"] = []
    WORLD["players"] = []
    for i in range(MAXP):
        WORLD["teams"].append(Team())
        p = Player(i, i)
        p._alive = i < 6 or i in (40, 41)
        WORLD["players"].append(p)
    WORLD["players"][0]._human = True
    WORLD["players"][1]._human = True
    WORLD["players"][1]._disabled = True			# a human seat under AI autoplay
    plots = []
    grass = T("terrain", "TERRAIN_GRASSLAND")
    space = T("terrain", "TERRAIN_SPACE")
    ocean = T("terrain", "TERRAIN_OCEAN")
    coast = T("terrain", "TERRAIN_COAST")
    for y in range(H):
        for x in range(W):
            p = Plot(x, y)
            p._ter = grass
            if y < 10:
                p._pt = 3
                p._ter = ocean
                if y == 9:
                    p._ter = coast
            if x >= 140 and y >= 140:
                p._ter = space
            plots.append(p)
    WORLD["plots"] = plots
    SD.clear()
    del MESSAGES[:]
    del NOTES[:]
    # Earth cities: player 0 14, player 1-5 3 / 4 / 4 / 3 / 2 (+ the Sol cities below = 35)
    k = 0
    for j in range(4):
        for i in range(4):
            if k < 14:
                foundCity(0, 15 + 12 * i, 20 + 12 * j)
            k += 1
    spots = [(1, 4), (2, 3), (3, 4), (4, 3), (5, 2)]
    y0 = 80
    for owner, n in spots:
        for i in range(n):
            foundCity(owner, 15 + 12 * i, y0)
        y0 += 12
    makeBodies()
    foundCity(0, 158, 160)
    foundCity(2, 163, 157)
    foundCity(0, 185, 160)
    foundCity(4, 188, 164)
    foundCity(5, 170, 185)


def foundCity(owner, x, y, radius=2):
    p = WORLD["players"][owner]
    c = City(owner, p._nextID, x, y, radius)
    p._nextID += 1
    p._cities.append(c)
    rawPlot(x, y)._city = c
    for yy in range(y - 3, y + 4):
        for xx in range(x - 3, x + 4):
            q = rawPlot(xx, yy)
            if q is not None and q._owner < 0:
                q._owner = owner
    return c


def setImp(plot, imp):
    if plot._imp >= 0 and plot._owner >= 0:
        k = (plot._owner, plot._imp)
        WORLD["impCount"][k] = WORLD["impCount"].get(k, 0) - 1
    plot._imp = imp
    if imp >= 0 and plot._owner >= 0:
        k = (plot._owner, imp)
        WORLD["impCount"][k] = WORLD["impCount"].get(k, 0) + 1


BODY_CENTRES = {"MARS": (160, 160, 5.5), "MOON": (186, 160, 5.3), "VENUS": (170, 185, 4.6)}


def makeBodies():
    for b in D.BODIES:
        sBody = b[0]
        cx, cy, r = BODY_CENTRES[sBody]
        stageT = [T("terrain", t) for t in b[1]]
        n = 0
        for y in range(cy - 7, cy + 8):
            for x in range(cx - 7, cx + 8):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                    p = rawPlot(x, y)
                    p._ter = stageT[(x * 7 + y * 3) % len(stageT)]
                    if sBody == "MARS" and abs(y - cy) >= 4:
                        p._ter = T("terrain", "TERRAIN_MARTIAN_ICE")
                    n += 1
        WORLD["body_" + sBody] = n
    p = rawPlot(161, 161)
    p._feat = T("feature", "FEATURE_PLATY_OLYMPUS_MONS")		# a natural wonder on Mars
    q = rawPlot(156, 161)
    q._owner = 0
    setImp(q, T("improvement", "IMPROVEMENT_MARS_MINE"))		# not valid on Green Mars
    q = rawPlot(157, 159)
    setImp(q, T("improvement", "IMPROVEMENT_MARS_HABITAT"))		# valid on Green Mars
    rawPlot(162, 162)._bonus = T("bonus", "BONUS_MARTIAN_ORE")	# not valid on Green Mars


def city(owner, k):
    return WORLD["players"][owner]._cities[k]


def endTurn():
    g = WORLD["game"]
    g._turn += 1
    HW.onBeginGameTurn((g._turn,))
    for i in range(MAXP):
        if WORLD["players"][i]._alive:
            HW.onBeginPlayerTurn((g._turn, i))


def saveLoad():
    blob = marshal.dumps(SD)
    SD.clear()
    SD.update(marshal.loads(blob))
    HW.onLoad(())
    return len(blob)


def rec():
    return SD.get(("Horizons", "worldwright"), {})


def step(unit, sBuild, bFinished):
    HW.onUnitBuildImprovement((unit, T("build", sBuild), bFinished))


MAPWORK = dict([(r[0], 1) for r in D.WORKS if r[2] in ("channel", "flood", "reclaim", "level")])


def mapWork(owner, sBuild, x, y):
    """rebuilt15 rc1: mapWorkCompleted [iBuild, iPlayer, iX, iY] (BUG hands the handler the list)."""
    HW.onMapWork([T("build", sBuild), owner, x, y])


def finish(unit, sBuild, x, y):
    """A finished build as the engine posts it: mapWorkCompleted for a map work (engine with the event), then
    unitBuildImprovement(bFinished)."""
    if FLAGS["mapEvent"] and sBuild in MAPWORK:
        mapWork(unit._owner, sBuild, x, y)
    step(unit, sBuild, True)


def dig(unit, side):
    x = unit._plot._x
    y = unit._plot._y
    if side == 0:
        rawPlot(x, y + 1)._n = True
    elif side == 1:
        rawPlot(x, y)._w = True
    elif side == 2:
        rawPlot(x, y)._n = True
    else:
        rawPlot(x - 1, y)._w = True
    finish(unit, "BUILD_HZ_DIG_CHANNEL", x, y)


def has(c, code):
    for m in D.MARKERS:
        if m[0] == code:
            return c._b.get(T("building", m[1]), 0) > 0
    return False


def cnt(owner, cityIdx, kind):
    c = city(owner, cityIdx)
    return HW.counts(owner)["cities"].get(c._id, {}).get(kind, 0)


def emp(owner, kind):
    return HW.counts(owner)["empire"].get(kind, 0)


sys.stderr = ERR
sys.stdout = OUTSINK

# ================================================================== A. counters, markers, capture, raze, radius
build()
HW = loadModule()
endTurn()
check("A0 a quiet first turn: no work, no marker", rec().get("w") is None and HW.markerLog == [], HW.markerLog[:3])
A = city(0, 0)          # (15, 20)
wk = Unit(0, 1, rawPlot(14, 21))
dig(wk, 0)
wk._plot = rawPlot(16, 19)
dig(wk, 1)
wk._plot = rawPlot(15, 22)
dig(wk, 3)
check("A1 three channels recorded with their sides", len(rec()["w"]["CH"]) == 3 and
      sorted([c // 1000 % 4 for c in rec()["w"]["CH"]]) == [0, 1, 3], rec()["w"])
check("A2 not counted before the next turn start (deferred recount)", not has(A, "CH3"))
HW.onBeginPlayerTurn((WORLD["game"]._turn, 1))
check("A3 CH3 in the city at 3 segments, empire counter 3", has(A, "CH3") and cnt(0, 0, "CH") == 3 and
      emp(0, "CH") == 3, HW.counts(0))
# a channel outside every city's radius belongs to the builder's nearest city
wk._plot = rawPlot(21, 30)       # 3 from (15+12*... ) cities at (27,20)? nearest own city
dig(wk, 2)
endTurn()
cN = None
best = None
for c in WORLD["players"][0]._cities:
    d = dist(21, 30, c._x, c._y)
    if best is None or (d, c._y * 100000 + c._x) < best:
        best = (d, c._y * 100000 + c._x)
        cN = c
check("A4 a channel outside every radius counts for the builder's nearest city",
      HW.counts(0)["cities"].get(cN._id, {}).get("CH", 0) == 1, (cN._x, cN._y, HW.counts(0)["cities"]))
# a channel step that is not finished, and an ordinary build: nothing recorded, cheap
n0 = CALLS[0]
step(Unit(0, 9, rawPlot(15, 23)), "BUILD_FARM", False)
nFarm = CALLS[0] - n0
n0 = CALLS[0]
step(Unit(0, 9, rawPlot(15, 23)), "BUILD_FARM", True)
nFarmDone = CALLS[0] - n0
check("A5 an ordinary build step costs no engine call", nFarm == 0 and nFarmDone == 0, (nFarm, nFarmDone))
info("cost: unitBuildImprovement of an ordinary build: %d engine calls (step) / %d (finished)" % (nFarm, nFarmDone))
# reservoir: seen in progress, the worker moved off, a natural lake next to it (ambiguity) - the seen plot is taken
lake = rawPlot(18, 21)
lake._pt = 3
lake._ter = T("terrain", "TERRAIN_LAKE_SHORE")
rw = Unit(0, 2, rawPlot(17, 21))
step(rw, "BUILD_HZ_FLOOD_RESERVOIR", False)
step(rw, "BUILD_HZ_FLOOD_RESERVOIR", False)
tgt = rawPlot(17, 21)
tgt._pt = 3
tgt._ter = T("terrain", "TERRAIN_LAKE_SHORE")
rw._plot = rawPlot(17, 22)
step(rw, "BUILD_HZ_FLOOD_RESERVOIR", True)
rs = rec()["w"].get("RS", [])
check("A6 a reservoir: the plot seen in progress, not the natural lake beside it", len(rs) == 1 and
      rs[0] // 1000 == 21 * W + 17, rs)
# reclaim: a work boat empolders a coast plot and is moved to the next water plot (no progress seen: inferred)
cst = rawPlot(15, 9)
boat = Unit(0, 3, rawPlot(15, 9))
step(boat, "BUILD_HZ_EMPOLDER", False)
cst._pt = 2
cst._ter = T("terrain", "TERRAIN_MARSH")
boat._plot = rawPlot(15, 8)
step(boat, "BUILD_HZ_EMPOLDER", True)
boat2 = Unit(0, 4, rawPlot(16, 8))
c2 = rawPlot(16, 9)
c2._pt = 2
c2._ter = T("terrain", "TERRAIN_PLAINS")
step(boat2, "BUILD_HZ_LAND_FILL", True)          # finished in one step: no progress seen -> inferred
rc = sorted([c // 1000 for c in rec()["w"].get("RC", [])])
check("A7 two reclaimed plots (one seen in progress, one inferred next to the boat)",
      rc == [9 * W + 15, 9 * W + 16], rc)
check("A7b the inferred one is said so in the work log", [x for x in HW.workLog if x[5] == "inferred"] != [],
      HW.workLog[-2:])
check("A7c without mapWorkCompleted (an older engine) the fallback was used", HW._mapWorkEvent is False)
# from here on: rebuilt15 rc1, which posts mapWorkCompleted (DECISIONS_R12 18.7)
FLAGS["mapEvent"] = True
nat = rawPlot(18, 9)
nat._pt = 2
nat._ter = T("terrain", "TERRAIN_MARSH")       # a NATURAL marsh beside the polder: the inference would be ambiguous
c3 = rawPlot(17, 9)
c3._pt = 2
c3._ter = T("terrain", "TERRAIN_MARSH")
boat3 = Unit(0, 5, rawPlot(18, 8))             # finished in one step, the boat already moved off: no progress seen
nEmp = len([n for n in NOTES if n[1] == "BUILD_HZ_EMPOLDER"])
finish(boat3, "BUILD_HZ_EMPOLDER", 17, 9)
rc = sorted([c // 1000 for c in rec()["w"].get("RC", [])])
check("A8 mapWorkCompleted gives the exact plot (not the natural marsh beside it), counted once",
      rc == [9 * W + 15, 9 * W + 16, 9 * W + 17] and [x for x in HW.workLog if x[5] == "event"] != [] and
      len([n for n in NOTES if n[1] == "BUILD_HZ_EMPOLDER"]) == nEmp + 1, (rc, HW.workLog[-1:]))
c4 = rawPlot(19, 9)
c4._pt = 2
c4._ter = T("terrain", "TERRAIN_MARSH")
step(Unit(0, 5, rawPlot(19, 8)), "BUILD_HZ_EMPOLDER", True)
c4._pt = 3
c4._ter = T("terrain", "TERRAIN_COAST")
check("A8b on an engine with the event, a finished build without it (the map did not change) is not counted",
      len(rec()["w"].get("RC", [])) == 3, rec()["w"].get("RC"))
# level a hill, cut a canal (improvement event + build event: counted once), a ship canal upgrade on it
hill = rawPlot(14, 19)
hill._pt = 1
lv = Unit(0, 6, hill)
hill._pt = 2
finish(lv, "BUILD_HZ_CUT_AND_FILL", 14, 19)
can = rawPlot(15, 10)
setImp(can, T("improvement", "IMPROVEMENT_HZ_BARGE_CANAL"))
HW.onImprovementBuilt((can._imp, 15, 10))
step(Unit(0, 7, can), "BUILD_HZ_BARGE_CANAL", True)
setImp(can, T("improvement", "IMPROVEMENT_HZ_SHIP_CANAL"))
HW.onImprovementBuilt((can._imp, 15, 10))
desert = rawPlot(13, 21)
desert._ter = T("terrain", "TERRAIN_SCRUB")
step(Unit(0, 8, desert), "BUILD_HZ_GREEN_THE_DESERT", True)
check("A9 a levelled hill and one canal tile (built, then upgraded)", len(rec()["w"].get("LV", [])) == 1 and
      len(rec()["w"].get("CN", [])) == 1, rec()["w"])
kinds = {}
for n in NOTES:
    kinds[n[1]] = kinds.get(n[1], 0) + 1
check("A10 the History screen hears of every finished work (11 works of 7 builds)",
      sum(kinds.values()) == 11 and len(kinds) == 7 and kinds.get("BUILD_HZ_GREEN_THE_DESERT") == 1 and
      kinds.get("BUILD_HZ_DIG_CHANNEL") == 4, kinds)
endTurn()
check("A11 one of each work counted for player 0", emp(0, "CH") == 4 and emp(0, "RS") == 1 and emp(0, "RC") == 3
      and emp(0, "LV") == 1 and emp(0, "CN") == 1, HW.counts(0)["empire"])
check("A12 city markers at their thresholds: RS1, RC3 in the coastal city; CN2 not at 1 tile", has(A, "RS1") and
      has(A, "RC3") and not has(A, "CN2") and not has(A, "RS2"), sorted(A._b.keys()))
# feeds: Dujiangyan in city 1 (CH 3), Legacy Canals (empire only, CN 2) in city 2
B = city(0, 1)
B.changeHasBuilding(T("building", "BUILDING_HZ_DUJIANGYAN"), True)
city(0, 2).changeHasBuilding(T("building", "BUILDING_HZ_LEGACY_CANALS"), True)
HW.onBuildingBuilt((B, T("building", "BUILDING_HZ_DUJIANGYAN")))
HW.onBuildingBuilt((city(0, 2), T("building", "BUILDING_HZ_LEGACY_CANALS")))
endTurn()
check("A13 a live wonder feeds its city (Dujiangyan = 3 channels: CH3) and the empire", has(B, "CH3") and
      emp(0, "CH") == 7, HW.counts(0)["empire"])
check("A14 an empire-only feed: the Legacy Canals count 2 canal tiles for the empire, none for the city",
      emp(0, "CN") == 3 and cnt(0, 2, "CN") == 0 and has(A, "EM_CN4") is False, HW.counts(0)["empire"])
# thresholds both ways: up to 12 channels (EM_CH12 in EVERY city), then one edge lost -> withdrawn everywhere
for (x, y, s) in ((50, 21, 0), (52, 19, 1), (51, 22, 3), (53, 21, 2), (49, 19, 0)):
    wk._plot = rawPlot(x, y)
    dig(wk, s)
endTurn()
allCities = WORLD["players"][0]._cities
check("A15 12 channels: the empire marker EM_CH12 in all 16 cities of player 0", emp(0, "CH") == 12 and
      len([c for c in allCities if has(c, "EM_CH12")]) == 16, emp(0, "CH"))
check("A16 ... and in no city of another player", [c for p in WORLD["players"][1:] for c in p._cities if has(c, "EM_CH12")] == [])
rawPlot(50, 22)._n = False      # (50,21) side 0 = the north neighbour's isNOfRiver: a reservoir erased that edge
while WORLD["game"]._turn % 10 != 9:
    endTurn()
endTurn()
check("A17 an erased edge is dropped from the record at the periodic recount (no event needed)",
      len(rec()["w"]["CH"]) == 8 and emp(0, "CH") == 11, (len(rec()["w"]["CH"]), emp(0, "CH")))
check("A18 below the threshold the empire marker is withdrawn from every city",
      [c for c in allCities if has(c, "EM_CH12")] == [], len([c for c in allCities if has(c, "EM_CH12")]))
nMarkers = len(HW.markerLog)
endTurn()
HW.recount()
check("A19 idempotent: recounts without a change touch no marker", len(HW.markerLog) == nMarkers,
      HW.markerLog[nMarkers:])
# a second canal tile: 2 tiles + the Legacy Canals = 4 -> EM_CN4 in every city of player 0
can2 = rawPlot(14, 10)
setImp(can2, T("improvement", "IMPROVEMENT_HZ_BARGE_CANAL"))
HW.onImprovementBuilt((can2._imp, 14, 10))
step(Unit(0, 7, can2), "BUILD_HZ_BARGE_CANAL", True)
endTurn()
check("A19b canal tiles first seen by their improvement event get their builder from the build event",
      emp(0, "CN") == 4 and len([c for c in WORLD["players"][0]._cities if has(c, "EM_CN4")]) == 16, emp(0, "CN"))
# capture: city A (3 channel segments, a reservoir and a levelled hill in its radius) taken by player 2
before = (emp(0, "RC"), emp(2, "RC"))
p0 = WORLD["players"][0]
p2 = WORLD["players"][2]
p0._cities.remove(A)
newA = City(2, p2._nextID, A._x, A._y, A._radius)
p2._nextID += 1
newA._b = dict(A._b)            # buildings go with the city in the fake (markers included: the worst case)
p2._cities.append(newA)
rawPlot(A._x, A._y)._city = newA
for yy in range(A._y - 3, A._y + 4):
    for xx in range(A._x - 3, A._x + 4):
        q = rawPlot(xx, yy)
        if q is not None and q._owner == 0:
            q._owner = 2
HW.onCityChanged((0, 2, newA, True, False))
nMarkersBeforeCapture = len(HW.markerLog)
HW.onBeginPlayerTurn((WORLD["game"]._turn, 3))
nAI = len(HW.markerLog)
HW.onBeginPlayerTurn((WORLD["game"]._turn, 0))
check("A19c an AI player's turn start does not recount (the human seat's does - review KP note 5)",
      nAI == nMarkersBeforeCapture, (nAI, nMarkersBeforeCapture))
check("A20 capture: the works in the city's radius go to the new owner, the ones outside every radius stay with "
      "the builder's nearest city", emp(2, "CH") == 3 and emp(2, "RS") == 1 and emp(2, "LV") == 1 and
      emp(0, "RC") == 3 and emp(2, "RC") == 0 and HW.counts(2)["cities"].get(newA._id, {}).get("RS", 0) == 1,
      (HW.counts(2)["empire"], HW.counts(0)["empire"]))
check("A21 capture: the captured city keeps its own marker (RS1) and loses the old owner's empire marker (EM_CN4)",
      has(newA, "RS1") and not has(newA, "EM_CN4") and
      len([c for c in WORLD["players"][0]._cities if has(c, "EM_CN4")]) == 15, sorted(newA._b.keys()))
# raze: the city of player 0 that holds the 4 later channels is razed - they go to the builder's nearest city
Cz = None
for c in p0._cities:
    if c._x == 51 and c._y == 20:
        Cz = c
p0._cities.remove(Cz)
rawPlot(Cz._x, Cz._y)._city = None
HW.onCityChanged((Cz, 0))
endTurn()
check("A22 raze: the works of a razed city count for the builder's nearest city",
      emp(0, "CH") == 1 + 3 + 4, (emp(0, "CH"), HW.counts(0)["cities"]))
# radius change: a channel recorded for player 3 on a plot of city (39,32) (player 0) 3 plots from it - outside the
# radius it counts for player 3's nearest city; the city grows to radius 3 -> the periodic recount moves it there
cR = None
for c in p0._cities:
    if (c._x, c._y) == (39, 32):
        cR = c
dig(Unit(3, 50, rawPlot(42, 29)), 1)
endTurn()
before = (HW.counts(0)["cities"].get(cR._id, {}).get("CH", 0), emp(3, "CH"))
cR._radius = 3
while WORLD["game"]._turn % 10 != 9:
    endTurn()
endTurn()
after = (HW.counts(0)["cities"].get(cR._id, {}).get("CH", 0), emp(3, "CH"))
check("A23 a city's radius grows over a work: the periodic recount moves it there", before == (0, 1) and
      after == (1, 0), (before, after))
# save and load: same counts, no marker touched by the first recount after the load
snap = dict(HW.counts(0)["empire"])
nMarkers = len(HW.markerLog)
size = saveLoad()
endTurn()
check("A24 save / load: the same counts, no marker changed", HW.counts(0)["empire"] == snap and
      len(HW.markerLog) == nMarkers, (snap, HW.counts(0)["empire"], HW.markerLog[nMarkers:]))
info("record size after the counter tests (marshal): %d bytes for %d works" %
     (size, sum([len(v) for v in rec()["w"].values()])))
# an NPC city never holds a marker
npc = WORLD["players"][40]
cn = foundCity(40, 100, 150)
cn.changeHasBuilding(T("building", "BUILDING_HZ_DUJIANGYAN"), True)
cn.changeHasBuilding(T("building", "BUILDING_HZ_MARK_CHANNELS_3"), True)
HW.onCityChanged((cn,))
endTurn()
check("A25 an NPC city holds no marker (a stale one is withdrawn)", not has(cn, "CH3"), sorted(cn._b.keys()))
# the canal audit: a canal tile on the map that the record lacks (an event lost) is found and recorded
lost = rawPlot(16, 10)
lost._owner = 0
setImp(lost, T("improvement", "IMPROVEMENT_HZ_BARGE_CANAL"))
HW.recount()
for i in range(10):
    endTurn()
check("A26 canal tiles derived from the map: a tile the record lacked is audited in",
      len(rec()["w"]["CN"]) == 3 and [x for x in HW.workLog if x[5] == "audit"] != [], rec()["w"]["CN"])

# ================================================================== B. repair and automation default, once
build()
for x in range(14, 30):
    rawPlot(x, 21)._n = True            # a river along owned plots of player 0 (the edit of 2026-11-18, stale)
for x in range(100, 104):
    rawPlot(x, 60)._w = True            # and a river in unowned land (river trade uses it, CvPlot::isRiverNetwork)
FLAGS["engine15"] = False
HW = loadModule()
HW.onLoad(())
endTurn()
check("B1 without rebuilt15's calls the repair waits (nothing recorded, logged once)", "rep" not in rec() and
      HW.repairLog == [] and len([l for l in ERR.lines if "repair: the engine has no" in l]) == 1,
      [l for l in ERR.lines if "repair" in l])
auto0 = dict(WORLD["players"][0]._auto)
auto1 = dict(WORLD["players"][1]._auto)
auto2 = dict(WORLD["players"][2]._auto)
nOff = len([r for r in D.WORKS if r[5]])
check("B2 the new works are OFF for the human seat's automated workers", len(auto0) == nOff and
      [v for v in auto0.values() if v] == [], auto0)
check("B3 ... the same for a human seat under AI autoplay; an AI player untouched", len(auto1) == nOff and
      auto2 == {}, (len(auto1), auto2))
WORLD["players"][0]._auto[T("build", "BUILD_HZ_DIG_CHANNEL")] = True      # the player switches one back on
saveLoad()
FLAGS["engine15"] = True
endTurn()
check("B4 a later choice of the player is never touched again (after a reload)",
      WORLD["players"][0]._auto[T("build", "BUILD_HZ_DIG_CHANNEL")] is True)
nPlots = W * H
nLand = len([p for p in WORLD["plots"] if p._pt != 3])
nRiv = len([p for p in WORLD["plots"] if p._pt != 3 and p._isRiverRaw()])
check("B5 the first load on rebuilt15 repairs once: every land plot, every river plot (owned or not), every city",
      len(HW.repairLog) == 1 and WORLD["repairCalls"][0] == nLand and WORLD["repairCalls"][1] == nRiv and
      nRiv > 0 and
      len([c for p in WORLD["players"] for c in p._cities if c._fresh == 1]) == 35, (HW.repairLog,
      WORLD["repairCalls"]))
rep = HW.repairLog[0]
saveLoad()
endTurn()
saveLoad()
endTurn()
check("B6 never again: two more loads, no second repair", len(HW.repairLog) == 1 and WORLD["repairCalls"][0] == nLand
      and rec()["rep"] == rep[0], (WORLD["repairCalls"], rec().get("rep")))
info("repair (once per game): %d land plots, %d river plots, %d cities: %.3f s in the fake" %
     (rep[1], rep[2], rep[3], rep[4]))
build()
HW = loadModule()
HW.onGameStart(())
endTurn()
check("B7 a new game records the repair as not needed (-1) and never runs it", rec().get("rep") == -1 and
      WORLD["repairCalls"] == [0, 0], rec().get("rep"))

# ================================================================== C. the Sol process, 600 turns (every body finishes)


def solScenario(HWm, nTurns, saveAt=None):
    """The milestones on fixed turns; returns (changes per turn, messages)."""
    g = WORLD["game"]
    perTurn = []
    milestones = {
        3: ("project", "PROJECT_HZ_COMING_MARTIAN_SPRING"),       # before the gate: must NOT start
        8: ("project", "PROJECT_HZ_LIFE_DETECTION_SURVEY"),
        20: ("project", "PROJECT_HZ_LUNAR_WORKSHOP_NONE"),
        25: ("project", "PROJECT_HZ_LUNAR_WORLDHOUSE"),
        30: ("building", "BUILDING_HZ_VENUS_SUNSHADE"),
        50: ("building", "BUILDING_HZ_MARTIAN_POLAR_MIRROR"),
        60: ("project", "PROJECT_HZ_ECOPOIESIS_TRIALS"),
        80: ("project", "PROJECT_HZ_SKY_FOR_THE_MOON"),
        100: ("project", "PROJECT_HZ_GREAT_FREEZE_OUT"),
        120: ("building", "BUILDING_TERRAFORMED_MARS"),
        150: ("project", "PROJECT_HZ_DG_FIRST_SOWING"),
        200: ("building", "BUILDING_TERRAFORMED_VENUS"),
    }
    seedCity = city(0, 14)        # the player's Martian city (158, 160)
    seedCity.changeHasBuilding(T("building", "BUILDING_MARTIAN_CFC_GENERATOR"), True)
    costs = []
    for t in range(1, nTurns + 1):
        m = milestones.get(t)
        if m is not None and (m[0], m[1]) in IDX:
            if m[0] == "project":
                g._projects[T("project", m[1])] = 1
                HWm.onProjectBuilt((city(0, 0), T("project", m[1])))
            else:
                city(3, 0).changeHasBuilding(T("building", m[1]), True)
                HWm.onBuildingBuilt((city(3, 0), T("building", m[1])))
        del WORLD["changes"][:]
        g._turn = t
        c0 = CALLS[0]
        t0 = clock()
        HWm.onBeginGameTurn((t,))
        costs.append((CALLS[0] - c0, clock() - t0, t))
        perTurn.append(list(WORLD["changes"]))
        if saveAt is not None and t == saveAt:
            saveLoad()
    return perTurn, costs


build()
HW = loadModule()
HW.onGameStart(())
bodyPlots = {}
for b in D.BODIES:
    bodyPlots[b[0]] = WORLD["body_" + b[0]]
info("bodies in the fake (Giant C2C_Sol, staging/KS/_work/body_counts.tsv: Mars 97, Moon 89, Venus 69): %s" % bodyPlots)
iceT = T("terrain", "TERRAIN_MARTIAN_ICE")
startState = {}
for p in WORLD["plots"]:
    if p._x >= 140 and p._y >= 140:
        startState[(p._x, p._y)] = (p._ter, p._feat)
SOL_TURNS = 600
run1, costs1 = solScenario(HW, SOL_TURNS)
log1 = list(HW.solLog)
msgs = [m for m in MESSAGES]
check("C1 nothing starts before the gate (the Martian spring at turn 3, the survey at turn 8)",
      [x for x in log1 if x[0] < 8] == [] and [x for x in log1 if x[1] == "M1"][0][0] >= 8, log1[:2])
stagesSeen = {}
for x in log1:
    stagesSeen[x[1]] = stagesSeen.get(x[1], 0) + 1
check("C2 all nine stages ran", sorted(stagesSeen.keys()) == ["L1", "L2", "L3", "M1", "M2", "M3", "V1", "V2", "V3"],
      stagesSeen)
info("Sol, 600 Snail turns: plots changed per stage %s" % ", ".join(["%s %d" % (k, stagesSeen[k]) for k in
     sorted(stagesSeen.keys())]))
perPlayer = {}
for t, p, text in msgs:
    perPlayer.setdefault(p, []).append(text)
texts0 = perPlayer.get(0, [])
check("C3 ONE message per stage to each human seat (9 each, none twice; also the seat under autoplay; no AI), the "
      "English fallback",
      len(texts0) == 9 and len(dict([(x, 1) for x in texts0])) == 9 and "The thaw has begun on Mars." in texts0 and
      sorted(perPlayer.keys()) == [0, 1], (len(texts0), sorted(perPlayer.keys())))
badCity = []
badIce = []
badWonder = []
for t, sid, i in log1:
    x, y = i % W, i // W
    if rawPlot(x, y)._city is not None:
        badCity.append(i)
    if startState.get((x, y), (0, 0))[0] == iceT:
        badIce.append(i)
    if (x, y) == (161, 161):
        badWonder.append(i)
check("C4 never a city plot, an ice cap or a natural wonder", badCity == [] and badIce == [] and badWonder == [],
      (badCity, badIce, badWonder))
maxF = 0
maxT = 0
for ch in run1:
    nF = len([c for c in ch if c[0] == "F" and c[3] >= 0])
    nT = len([c for c in ch if c[0] == "T"])
    if nF > maxF:
        maxF = nF
    if nT > maxT:
        maxT = nT
check("C5 KS budget: at most %d feature and %d terrain changes in a turn" % (D.SOL["features"], D.SOL["terrains"]),
      maxF <= D.SOL["features"] and maxT <= D.SOL["terrains"], (maxF, maxT))
twice = {}
for t, sid, i in log1:
    twice[(t, i)] = twice.get((t, i), 0) + 1
check("C5b KS ORDER_OF_WORK: a plot changed this turn is not touched again this turn",
      max(twice.values()) == 1, [k for k, v in twice.items() if v > 1][:3])
order = {}
mono = True
rank = {}
for s in D.STAGES:
    rank[s["id"]] = int(s["id"][1])
for t, sid, i in log1:
    if sid == "HK":
        continue
    if order.get(i, 0) >= rank[sid]:
        mono = False
    order[i] = rank[sid]
check("C6 monotone: a plot only ever moves to a later stage", mono)
stageFeats = dict([(T("feature", x["to"]), 1) for x in D.STAGES if x["kind"] == "feature"])
featPlots = [q for q in WORLD["plots"] if q._feat in stageFeats]


def plainLook(q):
    """the plain look a stage feature must have on a plot, worked out here independently"""
    k = "012345".index(D.LOOK_TILE[12 * (q._y - q._y // 12 * 12) + q._x - q._x // 12 * 12])
    for t in D.PLAIN_LOOKS.keys():
        if q._feat == T("feature", t) and FLAGS["roadLooks"] and FLAGS["moreLooks"]:
            return D.PLAIN_LOOKS[t][k]
    return (0, 1, 2, 0, 1, 2)[k]


badVar = [(q._x, q._y, q._var) for q in featPlots if q._var != plainLook(q)]
check("C6b DECISIONS_R12 21: every stage feature placed with the plain look of LOOK_TILE (%d plots, varieties %s)" %
      (len(featPlots), sorted(dict([(q._var, 1) for q in featPlots]).keys())), featPlots != [] and badVar == [],
      badVar[:5])
green = T("terrain", "TERRAIN_GREEN_MARS")
greenMars = [p for p in WORLD["plots"] if p._ter == green]
mine = rawPlot(156, 161)
hab = rawPlot(157, 159)
ore = rawPlot(162, 162)
check("C7 stage 3 keeps plots whose improvement or resource is not valid on Green Mars; a valid one greens",
      mine._ter != green and ore._ter != green and hab._ter == green, (mine._ter, ore._ter, hab._ter, green))
rille = T("terrain", "TERRAIN_LUNAR_RILLE")
mare = T("terrain", "TERRAIN_LUNAR_MARE")
keepOk = True
keepInfo = []


def radiusOwned(c, tt, state):
    n = 0
    for i in range(21):
        q = c.getCityIndexPlot(i)
        if q is None or q._owner != c._owner:
            continue
        w = q.getWorkingCity()
        if w is None or w._id != c._id or w._owner != c._owner:
            continue
        if state(q) == tt:
            n += 1
    return n


for c in (city(0, 15), city(4, 3)):
    for tt in (rille, mare):
        had = radiusOwned(c, tt, lambda q: startState[(q._x, q._y)][0])
        now = radiusOwned(c, tt, lambda q: q._ter)
        keepInfo.append((c._owner, tt, had, now))
        if had > 0 and now < 1:
            keepOk = False
rmStart = [(x, y) for (x, y), st0 in startState.items() if st0[0] in (rille, mare)]
rmGreen = [(x, y) for (x, y) in rmStart if rawPlot(x, y)._ter != startState[(x, y)][0]]
heath = T("feature", "FEATURE_HZ_LUNAR_HEATH")
check("C8 DECISIONS_R12 18.4: no Rille or Mare plot turned green anywhere (%d such plots; they keep Lunar Heath)" %
      len(rmStart), rmStart != [] and rmGreen == [] and
      len([1 for (x, y) in rmStart if rawPlot(x, y)._feat == heath]) > 0, (len(rmStart), rmGreen[:3]))
firstM1 = [x for x in log1 if x[1] == "M1"][:3]
dSeed = [dist(i % W, i // W, 158, 160) for t, s, i in firstM1]
check("C9 the seed city's ring thaws first", max(dSeed) <= 3, (firstM1, dSeed))
m1 = [x for x in log1 if x[1] == "M1"]
scanDone = 8 + (W * H + HW.SOL_SCAN_CHUNK - 1) // HW.SOL_SCAN_CHUNK - 1
m1early = len([x for x in m1 if 8 < x[0] <= 48])
m1late = len([x for x in m1 if 50 < x[0] <= 60])
N1 = HW.solReport()[0]["M1"][5]
rate1 = max(100, 1000 * N1 // 75)
exp1 = (48 - scanDone + 1) * rate1 // 1000
check("C10 KS pace: N = %d reachable Mars plots, rate max(100, 1000 N // 75) = %d / 1000 per Snail turn: %d plots in "
      "turns %d-48 (expected %d); x1.5 with the mirror in turns 51-60 (%d)" % (N1, rate1, m1early, scanDone, exp1,
      m1late), abs(m1early - exp1) <= 1 and abs(m1late - 10 * rate1 * 3 // 2000) <= 1, (m1early, exp1, m1late))
eligible = {}
for (x, y), st0 in startState.items():
    p = rawPlot(x, y)
    for b in D.BODIES:
        if st0[0] in [T("terrain", t) for t in b[1]] and st0[1] == -1 and p._city is None:
            eligible[b[0]] = eligible.get(b[0], 0) + 1
check("C17 every stage-1 plot of every body was reached (Mars %d, Moon %d, Venus %d eligible)" %
      (eligible.get("MARS", 0), eligible.get("MOON", 0), eligible.get("VENUS", 0)),
      stagesSeen.get("M1") == eligible.get("MARS") and stagesSeen.get("L1") == eligible.get("MOON") and
      stagesSeen.get("V1") == eligible.get("VENUS"), (stagesSeen, eligible))
lastChange = max([x[0] for x in log1])
late = [c for c in costs1 if c[2] > lastChange + 3]
check("C18 finished bodies rest: after the last change (turn %d) a turn costs at most a few calls (dry stages; "
      "a look every %d turns)" % (lastChange, HW.SOL_DRY_RECHECK),
      max([c[0] for c in late if c[2] % HW.RECOUNT_PERIOD != 0] + [0]) <= 5 and len(late) > 50,
      [(c[2], c[0]) for c in late if c[0] > 5 and c[2] % HW.RECOUNT_PERIOD != 0][:8])
info("Sol: after the last change a turn costs %d engine calls; a turn with the periodic recount %d; a recheck turn "
     "(recount included) %d" % (max([c[0] for c in late if c[2] % HW.RECOUNT_PERIOD != 0] + [0]),
      max([c[0] for c in late if c[2] % HW.RECOUNT_PERIOD == 0 and c[2] % HW.SOL_DRY_RECHECK != 0] + [0]),
      max([c[0] for c in late if c[2] % HW.SOL_DRY_RECHECK == 0] + [0])))
# determinism: a second run from scratch, and a run with a save / load in the middle
build()
HW = loadModule()
HW.onGameStart(())
run2, costs2 = solScenario(HW, SOL_TURNS)
log2 = list(HW.solLog)
build()
HW = loadModule()
HW.onGameStart(())
run3, costs3 = solScenario(HW, SOL_TURNS, saveAt=137)
log3 = list(HW.solLog)
check("C11 deterministic: the same 600 turns twice give the same plots in the same order", log1 == log2,
      (len(log1), len(log2)))
check("C12 resumable: a save / load at turn 137 gives the same process", log1 == log3, (len(log1), len(log3)))
msgs3 = [m for m in MESSAGES if m[1] == 0]
check("C13 ... and no stage message is repeated after the load", len(msgs3) == 9, len(msgs3))
idle = [c for c in costs1 if c[2] < 8]
check("C14 cheap when nothing runs: a turn before the gate costs almost no engine call",
      max([c[0] for c in idle if c[2] not in (1, 3)] + [0]) <= 2, [(c[2], c[0]) for c in idle])
act = [c for c in costs1 if 16 <= c[2] <= 300]
info("Sol: engine calls per turn while active: mean %d, max %d (turn %d); fake time mean %.2f ms, max %.2f ms" %
     (sum([c[0] for c in act]) // len(act), max([c[0] for c in act]), [c[2] for c in act if c[0] ==
      max([d[0] for d in act])][0], 1000.0 * sum([c[1] for c in act]) / len(act), 1000.0 * max([c[1] for c in act])))
scan = [c for c in costs1 if 8 <= c[2] <= scanDone]
info("Sol: the one-time body scan (40,000 plots, chunks of %d): %s engine calls on turns %s" %
     (HW.SOL_SCAN_CHUNK, [c[0] for c in scan], [c[2] for c in scan]))
# the knob: stage 3 at 200 percent is twice as fast
build()
HW = loadModule()
HW.onGameStart(())
HW.STAGE3_RATE_PERCENT = 200
solScenario(HW, 300)
fast = len([x for x in HW.solLog if x[1] == "M3" and x[0] <= 200])
slow = len([x for x in log1 if x[1] == "M3" and x[0] <= 200])
check("C15 the stage-3 knob (STAGE3_RATE_PERCENT) doubles the green front", fast >= 2 * slow - 2 and slow > 0,
      (slow, fast))
# a map without the bodies (an Earth game): stages may start, nothing is said, nothing fails
build()
for p in WORLD["plots"]:
    if p._x >= 140 and p._y >= 140:
        p._ter = T("terrain", "TERRAIN_SPACE")
HW = loadModule()
HW.onGameStart(())
nErr = len(ERR.lines)
solScenario(HW, 40)
check("C19 a map without Mars, the Moon and Venus: no plot changed, no message, no failure",
      HW.solLog == [] and MESSAGES == [] and len([l for l in ERR.lines[nErr:] if "failed" in l]) == 0,
      (len(HW.solLog), MESSAGES[:2], ERR.lines[nErr:nErr + 2]))
# KS HOUSEKEEP and the wake of a resting stage
build()
HW = loadModule()
HW.onGameStart(())
solScenario(HW, 300)
g = WORLD["game"]
lich = T("feature", "FEATURE_HZ_LICHEN_FIELDS")
hk = None
for p in WORLD["plots"]:
    if p._feat == lich and p._city is None and hk is None:
        hk = p
hk._ter = T("terrain", "TERRAIN_GREEN_MARS")        # a hand Terraform build turned it green under the lichen
HW.onUnitBuildImprovement((Unit(0, 99, hk), T("build", "BUILD_FARM"), True))
mc = None
for c in WORLD["players"][2]._cities:
    if (c._x, c._y) == (163, 157):
        mc = c
WORLD["players"][2]._cities.remove(mc)
rawPlot(mc._x, mc._y)._city = None
HW.onCityChanged((mc, 0))
for t in range(301, 304):
    g._turn = t
    HW.onBeginGameTurn((t,))
hkDone = [x for x in HW.solLog if x[1] == "HK" and x[2] == hk._y * W + hk._x]
check("C20 KS HOUSEKEEP: a green plot that kept its lichen (hand Terraform) loses the feature the next turn",
      hkDone != [] and hk._feat == -1 and hkDone[0][0] == 301, (hkDone, hk._feat))
freed = [x for x in HW.solLog if x[1] == "M1" and x[2] == mc._y * W + mc._x]
check("C21 a razed Martian city frees its plot: the resting first stage wakes and thaws it the next turn",
      freed != [] and freed[0][0] == 301, (freed, HW.solReport()[0].get("M1")))
# Normal speed: six times the Snail rate
build(speed=100)
HW = loadModule()
HW.onGameStart(())
solScenario(HW, 40)
n100 = len([x for x in HW.solLog if x[1] == "M1" and x[0] <= 20])
exp100 = (20 - scanDone + 1) * (rate1 * 6) // 1000
check("C16 game speed: Normal is 6 x Snail (%d plots in turns %d-20, expected %d)" % (n100, scanDone, exp100),
      abs(n100 - exp100) <= 1, (n100, exp100))

# ================================================================== D. story pacer


class TD(object):
    def __init__(self, iTrigger, iPlayer):
        self.eTrigger = iTrigger
        self.ePlayer = iPlayer


build()
HW = loadModule()
HW.onGameStart(())
g = WORLD["game"]
ke = sorted(D.STORIES.items())
trig0, (era0, rank0) = ke[0]
it0 = T("trigger", trig0)
slot = (8 * rank0 + 3) % 48
okTurns = []
for t in range(0, 96):
    g._turn = t
    HW._storyMemo.clear()
    if HW.storyTurn((TD(it0, 0),)):
        okTurns.append(t)
check("D1 a story fires only on its slot (turn % 48 == 8 x rank + 3)", okTurns == [slot, slot + 48], okTurns)
g._turn = slot + 96
r11 = T("event", D.SHARE_EVENTS[0])
WORLD["players"][0]._events[r11] = g._turn - 1          # a round-11 story happened one turn ago (its slot)
HW._storyMemo.clear()
a = HW.storyTurn((TD(it0, 0),))
b = HW.storyTurn((TD(it0, 2),))
check("D2 shared pacing: a round-11 story one turn before makes the KE story wait; another player is not held",
      a is False and b is True, (a, b))
g._turn = slot + 144
WORLD["players"][0]._events[r11] = g._turn - 3
HW._storyMemo.clear()
check("D3 a round-11 story three turns before does not hold it", HW.storyTurn((TD(it0, 0),)) is True)
same = [x for x in ke if x[1][1] == rank0 and x[0] != trig0]
if same:
    HW._storyMemo.clear()
    g._turn = slot + 192
    x1 = HW.storyTurn((TD(it0, 3),))
    x2 = HW.storyTurn((TD(T("trigger", same[0][0]), 3),))
    check("D4 at most one KE story per player per turn", x1 is True and x2 is False, (x1, x2))
check("D5 a trigger that is not in the table never fires (logged once)",
      HW.storyTurn((TD(T("trigger", "EVENTTRIGGER_HZ_KE_NOT_IN_TABLE"), 0),)) is False and
      len([l for l in ERR.lines if "NOT_IN_TABLE" in l]) == 1)
check("D6 an error inside the pacer answers False", HW.storyTurn((None,)) is False)
FLAGS["turnApi"] = True
HW._shareMemo.clear()
HW._storyMemo.clear()
g._turn = slot + 240
WORLD["players"][0]._events[r11] = g._turn - 2
check("D7 with rebuilt15's getEventOccuredTurn the same rule (2 turns back still holds)",
      HW.storyTurn((TD(it0, 0),)) is False)
FLAGS["turnApi"] = False
# the real table: each story at most once per 48 turns; never two KE stories of a player on one turn
HW = loadModule()
fires = {}
for t in range(0, 480):
    g._turn = t
    for trig, v in ke:
        if HW.storyTurn((TD(T("trigger", trig), 0),)):
            fires.setdefault(t, []).append(trig)
per = max([len(v) for v in fires.values()] + [0])
check("D8 the 30 KE stories: never two on one turn for a player, every story gets slots",
      per == 1 and len(fires) > 0, (per, len(fires)))

# ================================================================== E. safety and cost
build()
HW = loadModule()
HW.onGameStart(())
FLAGS["sdBroken"] = True
ok = True
try:
    endTurn()
    dig(Unit(0, 1, rawPlot(14, 21)), 0)
    HW.onImprovementBuilt((T("improvement", "IMPROVEMENT_HZ_BARGE_CANAL"), 15, 10))
    HW.onUnitBuildImprovement((None, T("build", "BUILD_HZ_EMPOLDER"), True))
    HW.onBuildingBuilt(None)
    HW.onProjectBuilt(None)
except:
    ok = False
FLAGS["sdBroken"] = False
check("E1 no hook raises (broken BugData, bad arguments): failures are logged, nothing done", ok and
      len([l for l in ERR.lines if "failed" in l]) > 0)
# cost: the player's game size - 35 cities, 40,000 plots, 6 players; 200 recorded works, 40 feeds, 17 markers
build()
HW = loadModule()
HW.onGameStart(())
endTurn()
endTurn()
c0 = CALLS[0]
t0 = clock()
endTurn()            # turn 3: nothing dirty, not a recount turn, Sol off
idleCalls = CALLS[0] - c0
idleT = clock() - t0
k = 0
for c in [c for p in WORLD["players"] for c in p._cities][:30]:
    for (dx, dy, s) in ((1, 1, 0), (-1, 1, 1), (1, -1, 2), (-1, -1, 3), (2, 0, 0), (0, 2, 1), (-2, 0, 2)):
        u = Unit(c._owner, k, rawPlot(c._x + dx, c._y + dy))
        dig(u, s)
        k += 1
for fType, kind, n, scope in D.FEEDS[:12]:
    city(0, k % 14).changeHasBuilding(T("building", fType), True)
    k += 1
c0 = CALLS[0]
t0 = clock()
HW.recount()
recCalls = CALLS[0] - c0
recT = clock() - t0
c0 = CALLS[0]
t0 = clock()
HW.recount()
rec2Calls = CALLS[0] - c0
rec2T = clock() - t0
info("cost per game turn (35 cities, 40,000 plots, 8 living players): an ordinary turn %d engine calls (%.2f ms in "
     "the fake) for BeginGameTurn + BeginPlayerTurn of each living player" % (idleCalls, idleT * 1000.0))
info("cost of a recount (%d works, 12 feeds built, 17 markers x 35 cities): %d engine calls, %.1f ms in the fake "
     "(first, with marker changes); %d calls, %.1f ms (no change) - one per %d turns or after a work / city event"
     % (sum([len(v) for v in rec()["w"].values()]), recCalls, recT * 1000.0, rec2Calls, rec2T * 1000.0,
        HW.RECOUNT_PERIOD))
check("E2 an ordinary turn costs no engine call", idleCalls == 0, idleCalls)
HW.LOG_MAX = 5
for k in range(12):
    HW._logAdd(HW.solLog, (k,))
check("E3 the session logs keep their last LOG_MAX lines (review KP note 4)", HW.solLog == [(k,) for k in range(7, 12)],
      HW.solLog)

# ================================================================== F. canal looks (DECISIONS_R12 21)
build()
HW = loadModule()
HW.onGameStart(())
endTurn()
BARGE = "IMPROVEMENT_HZ_BARGE_CANAL"
SHIP = "IMPROVEMENT_HZ_SHIP_CANAL"


def canal(x, y, sImp=BARGE):
    q = rawPlot(x, y)
    q._owner = 0
    q.changeImprovementInLayer(0, T("improvement", sImp))


def flush():
    HW.onBeginPlayerTurn((WORLD["game"]._turn, 0))


def lk(x, y):
    i = rawPlot(x, y)._imp
    if i < 0:
        return "-"
    t = REG["improvement"][i]._t
    t = t.replace("IMPROVEMENT_HZ_", "").replace("_CANAL", "")
    return t


nNotes = len(NOTES)
for y in range(10, 15):                 # a straight run north from the sea (coast at y 9)
    canal(60, y)
    flush()
check("F1 straight north-south run from the sea: NS NS NS NS, the open end a cross",
      [lk(60, y) for y in range(10, 15)] == ["BARGE_NS", "BARGE_NS", "BARGE_NS", "BARGE_NS", "BARGE"],
      [lk(60, y) for y in range(10, 15)])
for x in range(88, 93):                 # an east-west run with a branch at 90 (a junction)
    canal(x, 40)
canal(90, 41)
flush()
check("F2 east-west run with a junction: ends and the junction crosses, the straight tiles EW, the branch a cross",
      [lk(x, 40) for x in range(88, 93)] + [lk(90, 41)] == ["BARGE", "BARGE_EW", "BARGE", "BARGE_EW", "BARGE", "BARGE"],
      [lk(x, 40) for x in range(88, 93)] + [lk(90, 41)])
canal(80, 40)
canal(80, 41)
canal(81, 41)
flush()
check("F3 a bend: three crosses", [lk(80, 40), lk(80, 41), lk(81, 41)] == ["BARGE", "BARGE", "BARGE"],
      [lk(80, 40), lk(80, 41), lk(81, 41)])
nSwapRun = len(HW.canalLog)
rawPlot(60, 12).changeImprovementInLayer(0, -1)      # pillaged to nothing in the middle of the run
flush()
check("F4 a tile removed from the middle of a run: its neighbours become ends (crosses), the rest stays",
      [lk(60, y) for y in range(10, 15)] == ["BARGE_NS", "BARGE", "-", "BARGE", "BARGE"],
      [lk(60, y) for y in range(10, 15)])
# progress and a watchtower kept through a swap
canal(70, 40)
canal(71, 40)
flush()
t71 = rawPlot(71, 40)
t71._upg = 700                          # 7 of its 10 upgrade turns done
t71._l1 = T("improvement", "IMPROVEMENT_WATCHTOWER")
canal(72, 40)
flush()
check("F5 the swap keeps the upgrade progress (7 turns) and the watchtower in the complementary layer",
      lk(71, 40) == "BARGE_EW" and t71._upg == 700 and t71._l1 == T("improvement", "IMPROVEMENT_WATCHTOWER"),
      (lk(71, 40), t71._upg, t71._l1))
# the engine upgrades Barge -> Ship (a Barge variant grows into the matching Ship variant, KA)
nWorks = len(rec()["w"]["CN"])
rawPlot(89, 40).changeImprovementInLayer(0, T("improvement", SHIP + "_EW"))
rawPlot(88, 40).changeImprovementInLayer(0, T("improvement", SHIP))
flush()
check("F6 Barge -> Ship upgrades in a run: a Ship tile only takes Ship looks; the run's looks unchanged",
      [lk(x, 40) for x in range(88, 93)] == ["SHIP", "SHIP_EW", "BARGE", "BARGE_EW", "BARGE"],
      [lk(x, 40) for x in range(88, 93)])
canal(93, 40, SHIP)
flush()
check("F7 a Ship canal cut on at the end of the run: the old end tile (Barge) becomes EW, the new Ship end a cross",
      lk(92, 40) == "BARGE_EW" and lk(93, 40) == "SHIP", (lk(92, 40), lk(93, 40)))
nTiles = len([q for q in WORLD["plots"] if q._imp >= 0 and REG["improvement"][q._imp]._t.find("_CANAL") > 0])
check("F8 a swap is no new work: one record per canal tile, no History entry, no work logged twice",
      len(rec()["w"]["CN"]) == nTiles and len(NOTES) == nNotes and
      len([x for x in HW.workLog if x[5] == "improvement"]) == len(rec()["w"]["CN"]) + 1, (len(rec()["w"]["CN"]),
      nTiles, len(NOTES) - nNotes))
before = HW.recount()
c1 = dict(HW.counts(0)["empire"])
nM = len(HW.markerLog)
rawPlot(61, 40).changeImprovementInLayer(0, T("improvement", BARGE))
rawPlot(61, 40).changeImprovementInLayer(0, -1)
flush()
HW.recount()
check("F9 the swaps change no counter and no marker", HW.counts(0)["empire"] == c1 and len(HW.markerLog) == nM,
      (c1, HW.counts(0)["empire"]))
nLayer = WORLD["layerChanges"][0]
nLog = len(HW.canalLog)
flush()
flush()
check("F10 no loop: the module's own swaps fire the engine's events but queue nothing; an empty queue costs nothing",
      WORLD["layerChanges"][0] == nLayer and len(HW.canalLog) == nLog and HW._canalTodo == [], (nLayer, nLog))
# a reclaim beside a canal: the water changes, so the look does
canal(100, 10)
canal(100, 11)
flush()
lookBefore = lk(100, 10)
cst = rawPlot(100, 9)
cst._pt = 2
cst._ter = T("terrain", "TERRAIN_MARSH")
mapWork(0, "BUILD_HZ_EMPOLDER", 100, 9)
step(Unit(0, 77, rawPlot(101, 8)), "BUILD_HZ_EMPOLDER", True)
check("F11 a polder beside a canal: the canal tile loses its water to the south and becomes an end (cross)",
      lookBefore == "BARGE_NS" and lk(100, 10) == "BARGE", (lookBefore, lk(100, 10)))
saveLoad()
rawPlot(60, 11)._imp = T("improvement", BARGE + "_NS")   # a look left wrong (an event lost before the save)
endTurn()
check("F12 at the first turn after a load every recorded canal is settled once",
      lk(60, 11) == "BARGE", lk(60, 11))
# r12-ka second pass (1): a swap through setImprovementType (an engine without the layer call) fires improvementBuilt
# of the variant - never a new tile
nCN = len(rec()["w"]["CN"])
FLAGS["layerCall"] = False
canal(120, 40)
canal(121, 40)
canal(122, 40)
WORLD["fromModule"] = True
flush()
FLAGS["layerCall"] = True
WORLD["fromModule"] = False
check("F13 a swap by setImprovementType fires improvementBuilt of the variant: still one tile per plot",
      lk(121, 40) == "BARGE_EW" and len(rec()["w"]["CN"]) == nCN + 3, (lk(121, 40), len(rec()["w"]["CN"]) - nCN))
# r12-ka second pass (2): a worker cuts a Barge Canal again on a tile that shows BARGE_EW: the engine places the base
nCN = len(rec()["w"]["CN"])
nNotes = len(NOTES)
rawPlot(121, 40).changeImprovementInLayer(0, T("improvement", BARGE))
after = lk(121, 40)
step(Unit(0, 88, rawPlot(121, 40)), "BUILD_HZ_BARGE_CANAL", True)     # the end of the build: the looks are settled
check("F14 a Barge Canal cut again on a BARGE_EW tile: no second tile, no History entry, swapped back to EW at the "
      "end of that build",
      after == "BARGE" and lk(121, 40) == "BARGE_EW" and len(rec()["w"]["CN"]) == nCN and len(NOTES) == nNotes,
      (after, lk(121, 40), len(rec()["w"]["CN"]) - nCN, len(NOTES) - nNotes))
canal(130, 40)
step(Unit(0, 89, rawPlot(130, 40)), "BUILD_HZ_BARGE_CANAL", True)
check("F15 ... while a NEW canal tile built by a unit is written into the History once", len(NOTES) == nNotes + 1,
      len(NOTES) - nNotes)
c0 = CALLS[0]
canal(110, 40)
nBuilt = CALLS[0] - c0
c0 = CALLS[0]
flush()
nFlush = CALLS[0] - c0
info("canal looks: %d swaps in the F tests; one canal tile built: %d engine calls in its event, %d to settle the five "
     "plots (incl. the human seat's recount it triggers)" % (len(HW.canalLog), nBuilt, nFlush))

# ================================================================== G. roads on the ground covers (Venus 2026-12-24, Mars and Moon 12-25)

STEP = ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1))
PATH = T("route", "ROUTE_LUNAR_PATH")
MAGLEV = T("route", "ROUTE_PLANETARY_MAGLEV")
HOP = T("route", "ROUTE_HZ_HOP_NETWORK")
NETS = [b for b, types in D.ROAD_COVERS]
COVERS_OF = dict([(b, [T("feature", t) for t in types]) for b, types in D.ROAD_COVERS])
COVERS = []
for b in NETS:
    COVERS += COVERS_OF[b]
stageCovers = {}
for s in D.STAGES:
    if s["kind"] == "feature":
        stageCovers.setdefault(s["body"], []).append(T("feature", s["to"]))
check("G0 every ground cover of every stage is in ROAD_COVERS, under its own body", stageCovers == COVERS_OF, (stageCovers, COVERS_OF))
BODY_TER = {}                         # terrain -> body
for b in D.BODIES:
    if b[0] in NETS:
        for t in b[2]:
            BODY_TER[T("terrain", t)] = b[0]
VX, VY = BODY_CENTRES["VENUS"][0], BODY_CENTRES["VENUS"][1]


def netPlots(sBody=None):
    return [q for q in WORLD["plots"] if q._ter in BODY_TER and (sBody is None or BODY_TER[q._ter] == sBody)]


def lookOf(v):
    """variety -> (kind, arms, look)"""
    for k in D.ROAD_LOOKS.keys():
        for arms, (first, n) in D.ROAD_LOOKS[k].items():
            if first <= v < first + n:
                return (k, arms, v - first)
    return ("plain", 0, v)


def engineArms(q):
    m = 0
    for i in range(8):
        a = rawPlot(q._x + STEP[i][0], q._y + STEP[i][1])
        if a is not None and a._route >= 0:
            m |= 1 << i
    return D.ROAD_ARMS[m]


def wanted(q):
    """what the cover of a plot must show, worked out here independently: (kind, arms)"""
    if q._route not in (PATH, MAGLEV, HOP):
        return ("plain", 0)
    if q._route == PATH:
        return ("path", engineArms(q))
    arms = engineArms(q)
    for i in range(8):
        a = rawPlot(q._x + STEP[i][0], q._y + STEP[i][1])
        if a is not None and a._route in (MAGLEV, HOP) and engineArms(a) >> ((i + 4) % 8) & 1:
            arms |= 1 << i
    return ("maglev", arms)


def wrongCovers(near=None):
    bad = []
    for q in netAll:
        if q._feat in COVERS and (near is None or dist(q._x, q._y, near._x, near._y) <= 4):
            if lookOf(q._var)[:2] != wanted(q) or q._pic != q._var:
                bad.append((q._x, q._y, q._var, q._pic, lookOf(q._var), wanted(q)))
    return bad


def strangers():
    """changes of a feature that went over 'no feature' or over a cover of another body"""
    return [c for c in WORLD["changes"] if c[0] == "F" and c[3] not in COVERS_OF[BODY_TER[rawPlot(c[1], c[2])._ter]]]


def lay(x, y, r):
    """CvPlot::setRouteType: the event only for a new road"""
    q = rawPlot(x, y)
    if q._route != r:
        q._route = r
        if r >= 0:
            HW.onRouteBuilt((r, x, y))


def covered(sBody):
    return [q for q in netPlots(sBody) if q._feat in COVERS]


nErr = len(ERR.lines)
SD.clear()
build()
HW.resetCaches()
netAll = netPlots()
for b in NETS:
    lay(BODY_CENTRES[b][0], BODY_CENTRES[b][1] + 1, PATH)
check("G1 no Sol process: roads on the three bodies are looked at and nothing happens", len(WORLD["changes"]) == 0)
# the process starts, covers are laid over roads that are there already
for b in NETS:
    x, y = BODY_CENTRES[b][0], BODY_CENTRES[b][1]
    for dx in range(-3, 4):
        lay(x + dx, y + 1, PATH)
    lay(x + 1, y - 1, MAGLEV)
    lay(x + 2, y - 2, MAGLEV)
HW.onGameStart(())
g = WORLD["game"]
for t in ("PROJECT_HZ_LIFE_DETECTION_SURVEY", "PROJECT_HZ_COMING_MARTIAN_SPRING", "PROJECT_HZ_LUNAR_WORLDHOUSE"):
    g._projects[T("project", t)] = 1
city(3, 0).changeHasBuilding(T("building", "BUILDING_HZ_VENUS_SUNSHADE"), True)
nLaid = []
for i in range(600):
    endTurn()
    nLaid = [len(covered(b)) for b in NETS]
    if min(nLaid) > 55:
        break
bad = wrongCovers()
nRoad = [len([q for q in covered(b) if q._route >= 0]) for b in NETS]
check("G2 covers laid over roads show them (covers on %s: %s, with a road %s)" % (NETS, nLaid, nRoad),
      min(nLaid) > 40 and min(nRoad) >= 6 and bad == [], (nLaid, nRoad, bad[:3]))
check("G3 covers without a road have the plain look of LOOK_TILE",
      [q for q in netAll if q._feat in COVERS and q._route < 0 and q._var != plainLook(q)] == [])
nTouch = 0                            # the tile itself, laid side by side: no equal looks beside each other, not even at a corner
for y in range(12):
    for x in range(12):
        for dx, dy in STEP:
            if D.LOOK_TILE[y * 12 + x] == D.LOOK_TILE[(y + dy) % 12 * 12 + (x + dx) % 12]:
                nTouch += 1
check("G3b LOOK_TILE: 144 digits 0-5, 24 of each, equal ones never touch", len(D.LOOK_TILE) == 144 and nTouch == 0 and
      [D.LOOK_TILE.count(c) for c in "012345"] == [24] * 6, nTouch)
# roads built and changed by hand, one after the other, in a pseudo-random order: right after every event
seed = 7
nBad = 0
nSwitch = 0
nEvents = 0
firstBad = None
odd = []
for k in range(1300):
    seed = (seed * 1103515245 + 12345) % 2147483648
    q = netAll[(seed // 65536) % len(netAll)]
    r = (PATH, MAGLEV, HOP, -1)[(seed // 4096) % 4]
    if q._city is not None:
        continue
    del WORLD["changes"][:]
    if r < 0 and q._route >= 0:
        q._route = -1
        HW.onUnitPillage((Unit(1, 5, q), -1, PATH, 1))
    else:
        lay(q._x, q._y, r)
    nEvents += 1
    nSwitch += len(WORLD["changes"])
    odd += strangers()
    if k % 40 == 0:
        bad = wrongCovers()           # all of them now and then, else those near the event
    else:
        bad = wrongCovers(q)
    if bad:
        nBad += 1
        if firstBad is None:
            firstBad = (k, q._x, q._y, r, bad[:2])
kinds = {}
for b in NETS:
    for q in covered(b):
        k = (b, lookOf(q._var)[0])
        kinds[k] = kinds.get(k, 0) + 1
check("G4 %d roads built, upgraded or pillaged at random: every cover right after every event, its picture new" % nEvents,
      nBad == 0 and wrongCovers() == [] and nSwitch > 1500 and len(kinds) == 9, (nBad, firstBad, nSwitch, kinds))
check("G5 a new look never goes through 'no feature' (that takes improvements away) nor over a cover of another body", odd == [], odd[:3])
# a road lost without any event (a spy, an event): the next turn
for b in NETS:
    gone = [q for q in covered(b) if q._route >= 0]
    gone[0]._route = -1
    gone[-1]._route = -1
bBefore = len(wrongCovers()) >= 6
g._turn = 1000 * HW.RECOUNT_PERIOD
endTurn()                             # turn 10001: not a turn of the full pass
check("G6 roads that vanished without an event are seen on the next turn", bBefore and wrongCovers() == [], wrongCovers()[:2])
# a save and a reload; a save from before the road looks (varieties 0-2 on roads)
for q in netAll:
    if q._feat in COVERS and q._route >= 0:
        q._var = (q._y * W + q._x) % 3
        q._pic = q._var
bBefore = wrongCovers() != []
saveLoad()
endTurn()
check("G7 a save from before the road looks: right on the first turn", bBefore and wrongCovers() == [], wrongCovers()[:2])
for q in netAll:                      # a save from before the mixture: all covers plot index mod 3
    if q._feat in COVERS and q._route < 0:
        q._var = (q._y * W + q._x) % 3
        q._pic = q._var
bBefore = [q for q in netAll if q._feat in COVERS and q._route < 0 and q._var != plainLook(q)] != []
saveLoad()
endTurn()
check("G7b a save from before the mixture: every plain cover has the look of LOOK_TILE after the first turn, picture new", bBefore and
      [q for q in netAll if q._feat in COVERS and q._route < 0 and (q._var != plainLook(q) or q._pic != q._var)] == [])
# settled covers cost nothing extra; those with roads little
c0 = CALLS[0]
HW.coversSettle(False)
nRoadTurn = CALLS[0] - c0
c0 = CALLS[0]
HW.coversSettle()
nAll = CALLS[0] - c0
c0 = CALLS[0]
del WORLD["changes"][:]
lay(VX - 1, VY - 1, -1)
lay(20, 100, PATH)
nFar = CALLS[0] - c0
nRoads = len([q for q in netAll if q._feat in COVERS and q._route >= 0])
info("covers of the three bodies: %d plots with a road: %d engine calls a turn; the full pass over %d plots %d; a road built on Earth %d" %
     (nRoads, nRoadTurn, len(netAll), nAll, nFar))
for q in netAll:
    q._route = -1
HW.coversSettle()
c0 = CALLS[0]
HW.coversSettle(False)
check("G8 without roads a turn costs no engine call; a road on Earth at most 3", CALLS[0] - c0 == 0 and nFar <= 3,
      (CALLS[0] - c0, nFar))
check("G9 all roads gone: every cover plain again, the look of LOOK_TILE again",
      [q for q in netAll if q._feat in COVERS and (q._var != plainLook(q) or q._pic != q._var)] == [])
# a new city: its road comes while the city is being made; the neighbours are settled by cityBuilt
q = rawPlot(VX - 2, VY - 1)
for dx in range(-1, 3):
    lay(VX + dx, VY - 1, PATH)
del WORLD["changes"][:]
q._feat = -1
q._var = 0
q._city = city(5, 0)
lay(q._x, q._y, PATH)
nIn = len(WORLD["changes"])
HW.onCityChanged((q._city,))
check("G10 a city founded on Venus: nothing is touched while it is made, right after cityBuilt", nIn == 0 and
      wrongCovers() == [], (nIn, wrongCovers()[:2]))
# looks: straight lines take their three pictures in turn
q._city = None
okTurns = True
nLines = 0
for b in NETS:
    for sLine, (dx, dy) in (("E W", (1, 0)), ("N S", (0, 1)), ("NE SW", (1, 1)), ("SE NW", (1, -1))):
        for q in netAll:
            q._route = -1
        for c in covered(b):          # a stretch of three covers in this direction, the line goes on over its ends
            row = [rawPlot(c._x + k * dx, c._y + k * dy) for k in range(-1, 2)]
            if [q for q in row if q._feat not in COVERS or q._city is not None] == []:
                break
        else:
            okTurns = False
            info("no stretch for %s on %s" % (sLine, b))
            continue
        for k in range(-3, 4):
            lay(c._x + k * dx, c._y + k * dy, MAGLEV)
        looks = [lookOf(q._var) for q in row]
        nLines += 1
        if sorted([r[2] for r in looks]) != [0, 1, 2] or len(dict([(r[1], 1) for r in looks])) != 1:
            okTurns = False
            info("line %s on %s: %s" % (sLine, b, looks))
        for k in range(-3, 4):
            rawPlot(c._x + k * dx, c._y + k * dy)._route = -1
check("G11 three plots of a straight line in a row show three different grounds (%d lines: four directions, three bodies)" % nLines, okTurns)
HW.coversSettle()
# an art define without the road looks (an older install): the plain looks only, nothing refused
FLAGS["roadLooks"] = False
HW.resetCaches()
for q in netAll:
    if q._feat in COVERS:
        q._var = (q._y * W + q._x) % 3
        q._route = PATH
endTurn()
check("G12 without the road varieties in the XML everything keeps its plain look",
      [q for q in netAll if q._feat in COVERS and q._var > 2] == [])
FLAGS["roadLooks"] = True
FLAGS["moreLooks"] = False            # road varieties, but not the three more plain looks
HW.resetCaches()
HW.coversSettle()
check("G12b without the three more looks in the XML: looks 0, 1, 2 and those with a road, nothing beyond the list",
      [q for q in netAll if q._feat in COVERS and (q._var >= D.ROAD_COVER_VARIETIES or (q._route < 0 and q._var != plainLook(q)))] == [])
FLAGS["moreLooks"] = True
for q in netAll:
    q._route = -1
HW.resetCaches()
HW.coversSettle()
# the later stages come while there are roads: every turn every cover shows its road, on the new cover too
seed = 11
for q in netAll:
    seed = (seed * 1103515245 + 12345) % 2147483648
    if q._city is None and (seed // 65536) % 10 < 4:
        q._route = (PATH, MAGLEV)[(seed // 4096) % 2]
HW.coversSettle()
for t in ("PROJECT_HZ_ECOPOIESIS_TRIALS", "PROJECT_HZ_SKY_FOR_THE_MOON", "PROJECT_HZ_GREAT_FREEZE_OUT"):
    g._projects[T("project", t)] = 1
second = [COVERS_OF[b][1] for b in NETS]
nWrong = 0
odd = []
for i in range(900):
    del WORLD["changes"][:]
    endTurn()
    odd += strangers()
    if wrongCovers():
        nWrong += 1
    if min([len([q for q in netAll if q._feat == t]) for t in second]) > 50:
        break
nSecond = [len([q for q in netAll if q._feat == t]) for t in second]
nShown = [len([q for q in netAll if q._feat == t and lookOf(q._var)[0] != "plain"]) for t in second]
check("G15 the second stage spreads over a net of roads (%s covers, %s with a road, %d turns): every cover right on every turn" % (nSecond, nShown, i + 1),
      nWrong == 0 and min(nSecond) > 40 and min(nShown) >= 10 and odd == [], (nWrong, odd[:3], wrongCovers()[:2]))
for t in ("BUILDING_TERRAFORMED_MARS", "BUILDING_TERRAFORMED_LUNA", "BUILDING_TERRAFORMED_VENUS"):
    city(3, 0).changeHasBuilding(T("building", t), True)
greens = (T("terrain", "TERRAIN_GREEN_MARS"), T("terrain", "TERRAIN_GREEN_MOON"))
for i in range(900):
    endTurn()
    if wrongCovers():
        nWrong += 1
    if min([len([q for q in WORLD["plots"] if q._ter == t]) for t in greens]) > 50:
        break
endTurn()
nGreen = [len([q for q in WORLD["plots"] if q._ter == t]) for t in greens]
known = list(HW._roadCovers.keys())
known.sort()
want = [q._y * W + q._x for q in WORLD["plots"] if q._feat in COVERS and lookOf(q._var)[0] != "plain"]
check("G16 the third stage turns ground green (%s plots): no cover left there, only covers with a road are remembered" % nGreen,
      nWrong == 0 and min(nGreen) > 40 and [q for q in WORLD["plots"] if q._ter in greens and q._feat in COVERS] == [] and known == want,
      (nWrong, nGreen, len(known), len(want)))
# covers with six plain looks (lakes and none): mixed about half and half, all after LOOK_TILE, none counted as a road
for sType in sorted(D.PLAIN_LOOKS.keys()):
    iType = T("feature", sType)
    b = [b for b in NETS if iType in COVERS_OF[b]][0]
    here = [q for q in netPlots(b) if q._city is None and q._ter not in greens]
    for q in netPlots():
        q._route = -1
    for q in here:
        q._feat, q._var, q._pic = iType, 0, 0
    HW.coversSettle()
    nLake = len([q for q in here if q._var < 3])
    nMeadow = len([q for q in here if q._var >= D.ROAD_COVER_VARIETIES])
    check("G14 all of %s %s: %d tiles with water, %d without, all after LOOK_TILE, none counted as a road" % (b, sType, nLake, nMeadow),
          len(here) > 20 and abs(nLake - nMeadow) < 0.35 * len(here) and nLake + nMeadow == len(here) and
          HW._roadCovers == {} and [q for q in here if q._var != plainLook(q)] == [], (nLake, nMeadow, len(here), len(HW._roadCovers)))
failed = [l for l in ERR.lines[nErr:] if l.find("failed") >= 0]
check("G13 no hook logged a failure during these tests", failed == [], failed[:2])

# ------------------------------------------------------------------ report
sys.stderr = sys.__stderr__
sys.stdout = sys.__stdout__
out = open(HZ_OUT, "w")
out.write("Python %s\n" % sys.version.split()[0])
nFail = 0
for name, ok, detail in RESULTS:
    if ok:
        out.write("PASS %s\n" % name)
    else:
        nFail += 1
        out.write("FAIL %s  -- %s\n" % (name, detail[:600]))
for s in INFO:
    out.write("INFO %s\n" % s)
errs = [l.strip() for l in ERR.lines if l.strip()]
out.write("INFO module log lines (stderr) during the tests: %d, first: %s\n" % (len(errs), errs[:1]))
out.write("RESULT: %d checks failed of %d\n" % (nFail, len(RESULTS)))
out.close()
