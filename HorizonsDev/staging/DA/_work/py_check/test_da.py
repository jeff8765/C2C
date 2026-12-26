# Offline tests of batch DA (HzCrescendo.py + HzCrescendoData.py + wrappers_DA.py). Runs UNCHANGED under the game's
# own interpreter (python24.dll, Python 2.4.1, no standard library - run_py24.ps1) and under Python 3.
# The engine is faked by classes that have ONLY the bound methods HzCrescendo may use (verified against the compiled
# binding sources by verify_da.py); any other attribute is recorded in UNKNOWN and raises. Every fake engine call is
# counted, so the cost can be estimated with the measured 1-2.5 microseconds per real engine call (ENGINE_FACTS_R8_WORLD
# Q8). The expected values restate PYTHON_SPEC_R8.md; they are not imported from the module.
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

DA = HZ_DIR + '/staging/DA'
LIVE_CONTRIB = HZ_DIR + '/../Assets/Python/Contrib'

LINES = []
FAIL = []
UNKNOWN = []
TRACE = []
MSGS = []
ASKED = []          # names asked of getInfoTypeForString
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


class Strict(object):
    def __getattr__(self, name):
        UNKNOWN.append(self.__class__.__name__ + '.' + name)
        raise AttributeError(name)


# ---------------------------------------------------------------------------------------------------- the world
class World(object):
    pass


W = World()


class Info(Strict):
    def __init__(self, sType, **kw):
        self.t = sType
        self.kw = kw

    def getType(self):
        c()
        return self.t

    def getDescription(self):
        c()
        return UNICODE(self.t)


class BuildingInfo(Info):
    def getMaxGlobalInstances(self):
        c()
        return self.kw.get('glob', -1)

    def getPrereqAndTech(self):
        c()
        return self.kw.get('tech', -1)

    def getProductionCost(self):
        c()
        return self.kw.get('cost', 100)

    def getVictoryThreshold(self, iV):
        c()
        return self.kw.get('thr', {}).get(iV, 0)

    def isNoLimit(self):
        c()
        return self.kw.get('nolimit', False)


class TechInfo(Info):
    def getEra(self):
        c()
        return self.kw.get('era', 0)

    def getGridX(self):
        c()
        return self.kw.get('x', 0)

    def getGridY(self):
        c()
        return self.kw.get('y', 0)

    def getPrereqOrTechs(self):
        c()
        return list(self.kw.get('orp', ()))

    def getPrereqAndTechs(self):
        c()
        return list(self.kw.get('andp', ()))


class BuildInfo(Info):
    def getTechPrereq(self):
        c()
        return self.kw.get('tech', -1)


class SpeedInfo(Strict):
    def getSpeedPercent(self):
        c()
        return W.speed


class GC(Strict):
    def getGame(self):
        c()
        return GAME

    def getMap(self):
        c()
        return MAP

    def getPlayer(self, i):
        c()
        return W.players[i]

    def getTeam(self, i):
        c()
        if i < 0:
            raise IndexError('negative team')
        return W.teams[i]

    def getMAX_PC_PLAYERS(self):
        c()
        return len(W.players)

    def getMAX_PC_TEAMS(self):
        c()
        return len(W.teams)

    def getGameSpeedInfo(self, i):
        c()
        return SpeedInfo()

    def getCivilizationInfo(self, i):
        c()
        return Info('CIVILIZATION_FAKE_%d' % i)

    def getInfoTypeForString(self, s):
        c()
        ASKED.append(s)
        if s.startswith('COLOR_'):
            return 5
        return -1


def _kind(listname, infocls):
    def num(self):
        c()
        return len(getattr(W, listname))

    def get(self, i):
        c()
        return getattr(W, listname)[i]
    return num, get


for _n, _l in (('Building', 'buildings'), ('Tech', 'techs'), ('Terrain', 'terrains'), ('Build', 'builds'),
               ('Vote', 'votes'), ('VoteSource', 'sources'), ('Event', 'events'), ('EventTrigger', 'triggers'),
               ('Victory', 'victories'), ('Era', 'eras'), ('Property', 'properties')):
    _num, _get = _kind(_l, Info)
    setattr(GC, 'getNum%sInfos' % _n, _num)
    setattr(GC, 'get%sInfo' % _n, _get)


class Game(Strict):
    def getGameTurn(self):
        c()
        return W.turn

    def getTurnYear(self, t):
        c()
        return W.yearOf(t)

    def getGameSpeedType(self):
        c()
        return 3

    def isDiploVote(self, s):
        c()
        return s in W.activeSources

    def canHaveSecretaryGeneral(self, s):
        c()
        return s in W.secretarySources

    def getSecretaryGeneral(self, s):
        c()
        return W.secretary.get(s, -1)

    def isVotePassed(self, v):
        c()
        return v in W.passed

    def isVictoryValid(self, v):
        c()
        return True

    def isNetworkMultiPlayer(self):
        c()
        return False


class Team(Strict):
    def __init__(self, i):
        self.i = i
        self.techs = {}
        self.met = {}
        self.war = {}
        self.ob = {}
        self.npc = False
        self.minor = False
        self.granted = []

    def members(self):
        out = []
        for p in W.players:
            if p.team == self.i:
                out.append(p)
        return out

    def getBuildingCount(self, b):
        c()
        if W.raiseCount:
            raise RuntimeError('fake: getBuildingCount')
        n = 0
        for p in self.members():
            n += p.count(b)
        return n

    def isHasTech(self, t):
        c()
        return t in self.techs

    def setHasTech(self, t, bNew, iPlayer, bFirst, bAnnounce):
        c()
        self.granted.append((t, bNew, iPlayer, bFirst, bAnnounce))
        if bNew:
            self.techs[t] = 1

    def isAlive(self):
        c()
        for p in self.members():
            if p.alive:
                return True
        return False

    def isNPC(self):
        c()
        return self.npc

    def isMinorCiv(self):
        c()
        return self.minor

    def isHasMet(self, t):
        c()
        return t in self.met

    def isAtWarWith(self, t):
        c()
        return t in self.war

    def isOpenBorders(self, t):
        c()
        return t in self.ob

    def isHuman(self):
        c()
        for p in self.members():
            if p.human:
                return True
        return False

    def getVictoryCountdown(self, v):
        c()
        return W.countdown.get((self.i, v), -1)


class Props(Strict):
    def __init__(self, city):
        self.city = city

    def getValueByProperty(self, iProp):
        c()
        return self.city.prop.get(iProp, 0)


class City(Strict):
    def __init__(self, owner, x, y):
        self.owner = owner
        self.x = x
        self.y = y
        self.b = {}
        self.prop = {}
        self.pop = 10
        self.id = 1000 * owner + y

    def getProperties(self):
        c()
        return Props(self)

    def getPopulation(self):
        c()
        return self.pop

    def getID(self):
        c()
        return self.id

    def getX(self):
        c()
        return self.x

    def getY(self):
        c()
        return self.y

    def hasBuilding(self, i):
        c()
        return i in self.b

    def changeHasBuilding(self, i, bNew):
        c()
        if bNew:
            if i not in self.b:
                self.b[i] = W.yearOf(W.turn)
        elif i in self.b:
            del self.b[i]

    def getBuildingOriginalTime(self, i):
        c()
        return self.b.get(i, -2147483648)

    def getNumWorldWonders(self):
        c()
        n = 0
        for i in self.b.keys():
            kw = W.buildings[i].kw
            if kw.get('glob', -1) != -1 and not kw.get('nolimit', False):
                n += 1
        return n


class Player(Strict):
    def __init__(self, i, team):
        self.i = i
        self.team = team
        self.alive = True
        self.npc = False
        self.minor = False
        self.human = False
        self.cityList = []
        self.capital = None
        self.era = 9
        self.events = {}
        self.techScore = 0
        self.civ = i

    def getCivilizationType(self):
        c()
        return self.civ

    def count(self, b):
        n = 0
        for city in self.cityList:
            if b in city.b:
                n += 1
        return n

    def isAlive(self):
        c()
        return self.alive

    def isNPC(self):
        c()
        return self.npc

    def isMinorCiv(self):
        c()
        return self.minor

    def isHuman(self):
        c()
        return self.human

    def getTeam(self):
        c()
        return self.team

    def getCapitalCity(self):
        c()
        return self.capital

    def getBuildingCount(self, b):
        c()
        return self.count(b)

    def cities(self):
        c()
        return list(self.cityList)

    def getCity(self, iId):
        c()
        for city in self.cityList:
            if city.id == iId:
                return city
        return None

    def getCivilizationAdjective(self, i):
        c()
        return UNICODE('Civ%d' % self.i)

    def getCurrentEra(self):
        c()
        return self.era

    def canResearch(self, t, bNow, bSpecial):
        c()
        return t not in W.teams[self.team].techs and t not in W.disabledTechs

    def getTechScore(self):
        c()
        return self.techScore

    def getEventOccured(self, e):
        c()
        return self.events.get(e)


class Plot(Strict):
    def __init__(self, terrain, team=-1, water=False):
        self.terrain = terrain
        self.team = team
        self.water = water

    def getTerrainType(self):
        c()
        return self.terrain

    def getTeam(self):
        c()
        return self.team

    def isWater(self):
        c()
        return self.water


class Map(Strict):
    def numPlots(self):
        c()
        return len(W.plots)

    def getGridWidth(self):
        c()
        return W.width

    def getGridHeight(self):
        c()
        return len(W.plots) // W.width

    def plots(self):
        c()
        return list(W.plots)

    def plotByIndex(self, i):
        c()
        return W.plots[i]


class Translator(Strict):
    def getText(self, key, args):
        c()
        return UNICODE(key + '|' + repr(tuple(args)))


class Interface(Strict):
    def addMessage(self, *args):
        c()
        if len(args) != 12:
            raise TypeError('addMessage takes 12 arguments, got %d' % len(args))
        MSGS.append(args)


class Data(object):
    def __init__(self, ePlayer, eTrigger=-1):
        self.ePlayer = ePlayer
        self.eTrigger = eTrigger


class Data2(object):
    """trigger data of a bPickCity story: the hooks read ePlayer and iCityId"""
    def __init__(self, ePlayer, iCityId):
        self.ePlayer = ePlayer
        self.iCityId = iCityId
        self.eTrigger = -1


GAME = Game()
MAP = Map()
ext = ModuleType('CvPythonExtensions')
ext.CyGlobalContext = GC
ext.CyTranslator = Translator
ext.CyInterface = Interface
sys.modules['CvPythonExtensions'] = ext

STORE = {}
sdk = ModuleType('SdToolKit')


def sdGetGlobal(mod, key):
    return STORE.get((mod, key))


def sdSetGlobal(mod, key, val):
    STORE[(mod, key)] = val


sdk.sdGetGlobal = sdGetGlobal
sdk.sdSetGlobal = sdSetGlobal
sys.modules['SdToolKit'] = sdk


def readfile(path):
    f = open(path, 'r')
    try:
        return f.read()
    finally:
        f.close()


def loadModule(name, path):
    src = readfile(path).replace('\r\n', '\n')
    code = compile(src, path, 'exec')
    mod = ModuleType(name)
    mod.__file__ = path
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


say('interpreter: Python %s' % sys.version.split()[0])
D = loadModule('HzCrescendoData', DA + '/Python/Contrib/HzCrescendoData.py')
HzT = loadModule('HzTapestry', LIVE_CONTRIB + '/HzTapestry.py')
H = loadModule('HzCrescendo', DA + '/Python/Contrib/HzCrescendo.py')
REI = loadModule('CvRandomEventInterface', DA + '/Python/wrappers_DA.py')
check(True, 'HzCrescendo.py, HzCrescendoData.py, wrappers_DA.py and the live HzTapestry.py compile and load')

# the stubbed tables of other batches, filled for the tests
DV_HALLS = ('BUILDING_HZ_DEPARTURE_DV_1', 'BUILDING_HZ_DEPARTURE_DV_2', 'BUILDING_HZ_DEPARTURE_DV_3',
            'BUILDING_HZ_DEPARTURE_DV_4', 'BUILDING_HZ_DEPARTURE_DV_5', 'BUILDING_HZ_DEPARTURE_DV_6')
D.DEPARTURE_HALLS = tuple(D.DEPARTURE_HALLS) + DV_HALLS
D.SECRETARY_VOTE = 'VOTE_HZ_FIRST_SPEAKER'
D.CHARTER_VOTES = ('VOTE_HZ_C1', 'VOTE_HZ_C2', 'VOTE_HZ_C3', 'VOTE_HZ_C4', 'VOTE_HZ_C5', 'VOTE_HZ_C6')
ERA_TYPES = ['C2C_ERA_PREHISTORIC'] + [e for e, g in D.ERA_GATEWAYS]
D.FILTERS = (
    (1, 'C2C_ERA_ATOMIC', 'EVENTTRIGGER_HZ_DF_W1', 'EVENTTRIGGER_HZ_DF_T1', ('EVENT_HZ_DF_W1_1',),
     'EVENT_HZ_DF_T1_1', 'EVENT_HZ_DF_T1_2', 'EVENT_HZ_DF_T1_3', (('tech', 'TECH_PREP_A'),)),
    (2, 'C2C_ERA_INFORMATION', 'EVENTTRIGGER_HZ_DF_W2', 'EVENTTRIGGER_HZ_DF_T2', ('EVENT_HZ_DF_W2_1',),
     'EVENT_HZ_DF_T2_1', 'EVENT_HZ_DF_T2_2', 'EVENT_HZ_DF_T2_3', (('building', 'BUILDING_PREP_B', 3),
                                                                   ('tech', 'TECH_NOT_IN_GAME'))),
    (3, 'C2C_ERA_NANOTECH', 'EVENTTRIGGER_HZ_DF_W3', 'EVENTTRIGGER_HZ_DF_T3', ('EVENT_HZ_DF_W3_1',),
     'EVENT_HZ_DF_T3_1', 'EVENT_HZ_DF_T3_2', 'EVENT_HZ_DF_T3_3', (('prep', 50),)),
)
D.PREPARED_LEVEL = 30
REAL_R8_TECHS = D.R8_TECHS


def stations():
    out = []
    for key, vic, rows in D.DESTINIES:
        for num, t, kind in rows:
            out.append((t, kind, vic))
    return out


def newWorld(nPlayers=6, nCities=3, nWonders=40, mapW=40, mapH=30, nMars=60, extraBuildings=0, missing=()):
    """A fresh world: player i on team i, each with nCities cities (the first is the capital)."""
    W.turn = 100
    W.yearOf = lambda t: t
    W.speed = 100
    W.raiseCount = False
    W.disabledTechs = {}
    W.activeSources = {}
    W.secretarySources = {}
    W.secretary = {}
    W.passed = {}
    W.countdown = {}
    W.victories = [Info(t) for t in ['VICTORY_SCORE', 'VICTORY_DYSON_SWARM'] + list(D.VICTORIES) if t not in missing]
    vic = {}
    for i in range(len(W.victories)):
        vic[W.victories[i].t] = i
    W.vic = vic
    W.eras = [Info(t) for t in ERA_TYPES]
    W.properties = [Info('PROPERTY_CRIME')]
    if D.PREPAREDNESS_PROPERTY not in missing:
        W.properties.append(Info(D.PREPAREDNESS_PROPERTY))
    W.techs = []
    W.terrains = []
    W.builds = []
    W.votes = []
    W.sources = []
    W.events = []
    W.triggers = []
    W.buildings = []
    W.ids = {}

    def add(lst, info):
        if info.t in missing:
            return -1
        lst.append(info)
        W.ids[info.t] = len(lst) - 1
        return len(lst) - 1
    W.add = add
    for i in range(len(D.ERA_GATEWAYS)):
        add(W.techs, TechInfo(D.ERA_GATEWAYS[i][1], era=i + 1, x=i * 10))
    for t in ('TECH_PREP_A', 'TECH_PLANETARY_TERRAFORMING'):
        add(W.techs, TechInfo(t, era=10))
    for t in D.MARS_TERRAINS + ('TERRAIN_GRASSLAND', 'TERRAIN_OCEAN', 'TERRAIN_LUNAR_MARE'):
        add(W.terrains, Info(t))
    add(W.builds, BuildInfo(D.TERRAFORM_MARS_BUILD, tech=W.ids.get('TECH_PLANETARY_TERRAFORMING', -1)))
    add(W.sources, Info('DIPLOVOTE_UN'))
    add(W.sources, Info(D.ASSEMBLY_SOURCE))
    for t in (D.SECRETARY_VOTE,) + tuple(D.CHARTER_VOTES):
        add(W.votes, Info(t))
    for t in (D.PULSE_TRIGGER, D.BOOKS_TRIGGER, D.FILTER_OFFER_TRIGGER):
        add(W.triggers, Info(t))
    for t in D.BOOKS_EVENTS:
        add(W.events, Info(t))
    for row in D.FILTERS:
        add(W.triggers, Info(row[2]))
        add(W.triggers, Info(row[3]))
        for e in tuple(row[4]) + (row[5], row[6], row[7]):
            add(W.events, Info(e))
    for t, kind, v in stations():
        if kind == 'marker':
            add(W.buildings, BuildingInfo(t, cost=-1, thr={vic[v]: 1}))
        elif kind == 'finale':
            add(W.buildings, BuildingInfo(t, glob=1, cost=150000, thr={vic[v]: 1}))
        else:
            add(W.buildings, BuildingInfo(t, cost=5000, thr={vic[v]: 1}))
    for key, v, rows in D.EXTRA_DESTINIES:
        for num, t, kind in rows:
            if v in vic:
                add(W.buildings, BuildingInfo(t, glob=1, cost=160000, thr={vic[v]: 1}))
    for t in D.CAPSTONES_R8 + tuple([x[1] for x in D.CAPSTONES_R7]) + tuple(D.DEPARTURE_HALLS):
        add(W.buildings, BuildingInfo(t))
    for t in D.TERRAFORMED_WONDERS:
        add(W.buildings, BuildingInfo(t, glob=1, tech=W.ids['TECH_GALACTIC_LIFESTYLE']))
    for t in (D.ASSEMBLY_BUILDING, D.FILTER_ACCEPTED, D.FILTER_DECLINED, 'BUILDING_PREP_B'):
        add(W.buildings, BuildingInfo(t, cost=-1))
    for t in D.TRACKED:
        if t not in W.ids and t not in missing:
            add(W.buildings, BuildingInfo(t, cost=-1))
    add(W.triggers, Info(D.SWARM_EPILOGUE_TRIGGER))
    W.wonders = []
    for k in range(nWonders):
        iEra = k % 12 - 1                    # -1 = no technology; eras 0..10 by gateway technology
        tech = -1
        if iEra >= 0:
            tech = W.ids[D.ERA_GATEWAYS[iEra % len(D.ERA_GATEWAYS)][1]]
        W.wonders.append(add(W.buildings, BuildingInfo('BUILDING_WW_%d' % k, glob=1, tech=tech)))
    for k in range(extraBuildings):
        add(W.buildings, BuildingInfo('BUILDING_PLAIN_%d' % k))
    W.teams = [Team(i) for i in range(nPlayers + 2)]
    W.players = []
    for i in range(nPlayers + 2):
        p = Player(i, i)
        if i >= nPlayers:
            p.alive = False
        W.players.append(p)
        for k in range(nCities):
            city = City(i, i, k)
            p.cityList.append(city)
        if p.cityList:
            p.capital = p.cityList[0]
    W.players[0].human = True
    W.width = mapW
    W.plots = []
    iMars = W.ids.get('TERRAIN_MARTIAN_PLAINS', 0)
    iGrass = W.ids['TERRAIN_GRASSLAND']
    for k in range(mapW * mapH):
        if k < nMars:
            W.plots.append(Plot(iMars))
        else:
            W.plots.append(Plot(iGrass))
    D.R8_TECHS = REAL_R8_TECHS
    H.resetCaches()
    del MSGS[:]
    del ASKED[:]
    STORE.clear()


def bid(t):
    return W.ids[t]


def give(iPlayer, t, iCity=0):
    W.players[iPlayer].cityList[iCity].b[bid(t)] = W.yearOf(W.turn)


def pulse(iPlayer):
    return H.pulse((Data(iPlayer, W.ids[D.PULSE_TRIGGER]),))


def turnAll(nPlayers):
    for i in range(nPlayers):
        r = pulse(i)
        if r is not False:
            FAIL.append('pulse returned %r' % (r,))


def owns(iTeam, t):
    return W.teams[iTeam].getBuildingCount(bid(t))


def advance(n=1):
    W.turn += n


# ======================================================================================================= tests
say('')
say('1. the pulse: answer, memo, who is skipped')
newWorld()
check(pulse(0) is False, 'pulse returns False (the trigger never fires)')
n0 = CALLS[0]
pulse(0)
check(CALLS[0] - n0 <= 3, 'a second pulse of the same player in the same turn costs %d engine calls (memo)' % (CALLS[0] - n0))
W.players[1].npc = True
W.players[2].minor = True
W.players[3].alive = False
give(1, 'BUILDING_HZ_VOYAGE_PRECURSORS')
give(2, 'BUILDING_HZ_VOYAGE_PRECURSORS')
give(3, 'BUILDING_HZ_VOYAGE_PRECURSORS')
for p in (1, 2, 3):
    for k in range(4):
        give(p, D.DEPARTURE_HALLS[k])
advance()
turnAll(8)
check(owns(1, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0 and owns(2, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0 and
      owns(3, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0, 'NPC, minor and dead players get nothing')
check(H.pulse((Data(99, 0),)) is False and H.pulse((Data(-1, 0),)) is False, 'player ids out of range: False')

say('')
say('2. The Fleet Is Away (gate: Precursor Probe Program; four halls of different ships)')
newWorld()
for k in range(3):
    give(0, D.DEPARTURE_HALLS[k], k % 3)
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0, 'without the gate station: not granted')
give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS')
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0, 'three halls: not granted')
give(0, D.DEPARTURE_HALLS[0], 1)          # a second copy of the same hall does not count twice
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0, 'three different halls (one twice): not granted')
give(0, DV_HALLS[5], 2)
W.teams[1].met[0] = 1
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 1, 'four different halls (round 6 + DV): granted')
check(bid('BUILDING_HZ_VOYAGE_FLEET_AWAY') in W.players[0].capital.b, 'granted in the capital')
news = [m for m in MSGS if m[0] != 0]
check(not news, 'no world news from the pulse (the marker\'s chronicle event sends it): %d lines' % len(news))
for k in range(5):
    advance()
    turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 1 and len(H.grantLog) == 1, 'granted exactly once in six turns')
own = [m for m in MSGS if m[0] == 0]
check(len(own) == 1 and 'MARKER_OWN' in own[0][3], 'one message to the team')
rec0 = STORE[('Horizons', 'crescendo')][0]
check('BUILDING_HZ_VOYAGE_FLEET_AWAY' in rec0['g'], 'the grant is recorded for the player')

say('')
say('2b. Rule a: a lost grant follows the capital (from the record, even when the condition no longer holds)')
del MSGS[:]
for k in range(4):
    for city in W.players[0].cityList:
        city.b.pop(bid(D.DEPARTURE_HALLS[k]), None)                  # the halls are gone too
W.players[0].capital.b.pop(bid('BUILDING_HZ_VOYAGE_FLEET_AWAY'))     # the capital was taken: marker lost
W.players[0].capital = W.players[0].cityList[2]                      # a new capital
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 1 and bid('BUILDING_HZ_VOYAGE_FLEET_AWAY') in W.players[0].cityList[2].b,
      'given back to the new capital, though the halls are gone')
check(not MSGS, 'given back silently (no second announcement)')
give(0, 'BUILDING_HZ_LESSON_GRID', 2)        # a lesson, an Epilogue reward: tracked the same way
give(0, 'BUILDING_HZ_KEPT_SUN', 2)
advance()
turnAll(6)
W.players[0].cityList[2].b.pop(bid('BUILDING_HZ_LESSON_GRID'))
W.players[0].cityList[2].b.pop(bid('BUILDING_HZ_KEPT_SUN'))
W.players[0].capital = None
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_LESSON_GRID') == 0, 'no capital this turn: nothing given back, no error')
W.players[0].capital = W.players[0].cityList[1]
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_LESSON_GRID') == 1 and owns(0, 'BUILDING_HZ_KEPT_SUN') == 1,
      'a lesson and an Epilogue reward come back once there is a capital')
W.players[0].civ = 99                  # another civilization takes over the slot
W.players[0].cityList[1].b.pop(bid('BUILDING_HZ_LESSON_GRID'))
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_LESSON_GRID') == 0, 'a new civilization in the slot does not inherit the record')

say('')
say('2c. Rule b: every marker goes to each team member; a member that joins later gets a copy')
newWorld(nPlayers=6)
W.players[1].team = 0                  # players 0 and 1 form team 0
give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS')
for k in range(4):
    give(1, D.DEPARTURE_HALLS[k])
advance()
turnAll(6)
check(W.players[0].count(bid('BUILDING_HZ_VOYAGE_FLEET_AWAY')) == 1 and
      W.players[1].count(bid('BUILDING_HZ_VOYAGE_FLEET_AWAY')) == 1, 'both members get the marker on the same turn')
check(len([m for m in MSGS if 'MARKER_OWN' in m[3]]) == 2, 'one announcement (a message to each of the two members)')
W.players[2].team = 0                  # a third player joins the team
advance()
turnAll(6)
check(W.players[2].count(bid('BUILDING_HZ_VOYAGE_FLEET_AWAY')) == 1, 'a member that joins later gets its copy')

say('')
say('3. Word of Landfall (40 turns x speed percent / 100 after The Fleet Is Away; never early)')
for sLabel, yearOf, speed in (('1 year a turn, Normal', lambda t: t, 100), ('12 turns a year, Normal', lambda t: t // 12, 100),
                              ('1 year a turn, Snail (600)', lambda t: t, 600)):
    newWorld()
    W.yearOf = yearOf
    W.speed = speed
    give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS')
    for k in range(4):
        give(0, D.DEPARTURE_HALLS[k])
    advance()
    turnAll(6)
    tGrant = W.turn
    need = 40 * speed // 100
    tLand = None
    for k in range(need + 30):
        advance()
        turnAll(6)
        if tLand is None and owns(0, 'BUILDING_HZ_VOYAGE_LANDFALL'):
            tLand = W.turn
    check(tLand is not None and tLand - tGrant >= need and tLand - tGrant <= need + 11,
          '%s: Fleet at turn %d, Landfall at turn %s (%s turns, needed %d)' % (sLabel, tGrant, tLand,
                                                                             tLand and tLand - tGrant, need))

say('')
say('4. The Greening of Mars (scan turns only; gate: institute + terraforming technology; max(12, quarter))')
newWorld(nMars=446)
iGreen = bid('TERRAIN_GREEN_MARS')
give(0, 'BUILDING_HZ_GARDEN_INSTITUTE')
for k in range(112):
    W.plots[k].terrain = iGreen
    W.plots[k].team = 0
W.turn = 200
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 0, 'without the terraforming technology: not granted')
W.teams[0].techs[bid('TECH_PLANETARY_TERRAFORMING')] = 1
W.turn = 201
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 0, 'not a scan turn (turn % 5 != 0): not tested')
W.plots[111].team = 1
W.turn = 205
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 0, '111 green plots of 446 (need 112): not granted')
W.plots[111].team = 0
W.turn = 210
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 1, '112 green plots of 446: granted')
newWorld(nMars=20)
give(0, 'BUILDING_HZ_GARDEN_INSTITUTE')
W.teams[0].techs[bid('TECH_PLANETARY_TERRAFORMING')] = 1
for k in range(11):
    W.plots[k].terrain = bid('TERRAIN_GREEN_MARS')
    W.plots[k].team = 0
W.turn = 300
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 0, 'small Mars (20 plots): 11 green < 12: not granted')
W.plots[11].terrain = bid('TERRAIN_GREEN_MARS')
W.plots[11].team = 0
W.turn = 305
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 1, 'small Mars: 12 green: granted')
# another map of the same size loaded in the same session: the cached plot list must not be trusted
newWorld(nMars=40)
give(0, 'BUILDING_HZ_GARDEN_INSTITUTE')
W.teams[0].techs[bid('TECH_PLANETARY_TERRAFORMING')] = 1
W.turn = 400
turnAll(6)
iPlain = bid('TERRAIN_MARTIAN_PLAINS')
iGrass = bid('TERRAIN_GRASSLAND')
for k in range(len(W.plots)):          # the "other map": Mars moved to the end of the plot list
    W.plots[k].terrain = iGrass
for k in range(len(W.plots) - 400, len(W.plots)):
    W.plots[k].terrain = bid('TERRAIN_GREEN_MARS')
    W.plots[k].team = 0
H._lastTurn = None                    # same session, no reset of the module
W.turn = 405
turnAll(6)
counts, iLand = H._greenCounts()
check(iLand == 400 and counts.get(0) == 400, 'a different map of the same size: plot list rebuilt (land %d, green %s)'
      % (iLand, counts.get(0)))
newWorld(nMars=0)
give(0, 'BUILDING_HZ_GARDEN_INSTITUTE')
W.teams[0].techs[bid('TECH_PLANETARY_TERRAFORMING')] = 1
W.turn = 500
turnAll(6)
check(owns(0, 'BUILDING_HZ_GARDEN_GREEN_MARS') == 0, 'a map without Mars: never granted, no error')

say('')
say('5. Three Living Worlds (every fifth turn, staggered by player)')
newWorld()
give(1, 'BUILDING_HZ_GARDEN_INSTITUTE')
give(1, D.TERRAFORMED_WONDERS[0])
give(1, D.TERRAFORMED_WONDERS[1])
for k in range(5):
    advance()
    turnAll(6)
check(owns(1, 'BUILDING_HZ_GARDEN_LIVING_WORLDS') == 0, 'two: not granted')
give(1, D.TERRAFORMED_WONDERS[5])
tested = []
for k in range(5):
    advance()
    turnAll(6)
    if owns(1, 'BUILDING_HZ_GARDEN_LIVING_WORLDS') and not tested:
        tested.append(W.turn)
check(tested and (tested[0] + 1) % 5 == 0, 'three: granted on a turn with (turn + player) %% 5 == 0 (turn %s)' % tested)

say('')
say('6. First Speaker and the Charter of Sol')
newWorld()
iSrc = W.ids[D.ASSEMBLY_SOURCE]
W.secretary[iSrc] = 2
advance()
turnAll(6)
check(owns(2, 'BUILDING_HZ_CONCORD_SPEAKER') == 0, 'Assembly not active: no Speaker')
W.activeSources[iSrc] = 1
advance()
turnAll(6)
check(owns(2, 'BUILDING_HZ_CONCORD_SPEAKER') == 0, 'active but without a secretary vote (builder = head by default): no Speaker')
W.secretarySources[iSrc] = 1
advance()
turnAll(6)
check(owns(2, 'BUILDING_HZ_CONCORD_SPEAKER') == 1 and owns(1, 'BUILDING_HZ_CONCORD_SPEAKER') == 0,
      'elected head team 2: Speaker granted to team 2 only')
for v in D.CHARTER_VOTES[:3]:
    W.passed[W.ids[v]] = 1
advance()
turnAll(6)
check(owns(2, 'BUILDING_HZ_CONCORD_CHARTER') == 0, 'three Charter resolutions: no Charter')
W.passed[W.ids[D.CHARTER_VOTES[5]]] = 1
W.secretary[iSrc] = 3
advance()
turnAll(6)
check(owns(3, 'BUILDING_HZ_CONCORD_SPEAKER') == 1 and owns(3, 'BUILDING_HZ_CONCORD_CHARTER') == 0,
      'rule 8: team 3 qualifies for Speaker and Charter at once - only the Speaker this turn')
advance()
turnAll(6)
check(owns(2, 'BUILDING_HZ_CONCORD_CHARTER') == 0 and owns(3, 'BUILDING_HZ_CONCORD_CHARTER') == 1,
      'four resolutions: the Charter goes to the head of the day (team 3) one turn later, not to the former head')
check(owns(2, 'BUILDING_HZ_CONCORD_SPEAKER') == 1, 'the former head keeps its Speaker (never taken away)')

say('')
say('7. Open Skies (every fifth turn; no war with a major team; open borders with half of those met)')
newWorld(nPlayers=6)
give(0, 'BUILDING_HZ_CONCORD_ENVOYS')
T0 = W.teams[0]
for t in (1, 2, 3, 4):
    T0.met[t] = 1
T0.ob[1] = 1


def skies():
    return H._ruleSkies(0, W.players[0], 0, T0, -1)


check(not skies(), 'met 4, open borders 1: no')
T0.ob[2] = 1
check(skies(), 'met 4, open borders 2: yes')
T0.war[5] = 1
check(not skies(), 'at war with a living major team it has not met: no')
W.teams[5].npc = True
check(skies(), 'the war is with an NPC team: ignored')
W.teams[4].minor = True
T0.ob = {1: 1}
check(not skies(), 'met 3 majors (a minor ignored), open borders 1: no')
T0.ob = {1: 1, 2: 1}
check(skies(), 'met 3 majors, open borders 2: yes')
T0.met = {}
T0.ob = {}
check(not skies(), 'met nobody: no (at least one open border)')

say('')
say('8. The Crafts Remembered (twenty different capstones, rounds 7 and 8)')
newWorld()
give(4, 'BUILDING_HZ_CHRONICLE_HALL')
for k in range(10):
    give(4, D.CAPSTONES_R8[k])
for k in range(9):
    give(4, D.CAPSTONES_R7[k][1])
give(4, D.CAPSTONES_R7[0][1], 1)
for k in range(5):
    advance()
    turnAll(6)
check(owns(4, 'BUILDING_HZ_CHRONICLE_CRAFTS') == 0, '19 different (one of them twice): not granted')
give(4, D.CAPSTONES_R7[18][1])
for k in range(5):
    advance()
    turnAll(6)
check(owns(4, 'BUILDING_HZ_CHRONICLE_CRAFTS') == 1, '20 different: granted')

say('')
say('9. The Wonders Kept (30 World Wonders, two or more from each of nine eras)')
newWorld(nWonders=200)
give(5, 'BUILDING_HZ_CHRONICLE_HALL')
T5 = W.teams[5]
byEra = {}
for i in W.wonders:
    e = W.buildings[i].kw.get('tech', -1)
    era = -1
    if e >= 0:
        era = W.techs[e].kw['era']
    byEra.setdefault(era, []).append(i)
eras = sorted([e for e in byEra.keys() if e >= 0])


def setWonders(perEra, nEras, nNoTech):
    for city in W.players[5].cityList:
        for i in W.wonders:
            city.b.pop(i, None)
    for e in eras[:nEras]:
        for i in byEra[e][:perEra]:
            W.players[5].cityList[0].b[i] = 1
    for i in byEra[-1][:nNoTech]:
        W.players[5].cityList[0].b[i] = 1


setWonders(2, 9, 12)
check(H._ruleWonders(5, W.players[5], 5, T5, -1), '18 from nine eras + 12 without a technology = 30: yes')
setWonders(2, 9, 11)
check(not H._ruleWonders(5, W.players[5], 5, T5, -1), '29: no')
setWonders(4, 8, 0)
for i in byEra[eras[8]][:1]:
    W.players[5].cityList[0].b[i] = 1
check(not H._ruleWonders(5, W.players[5], 5, T5, -1), '33 but only eight eras with two or more: no')
setWonders(2, 9, 11)
iNoLimit = W.add(W.buildings, BuildingInfo('BUILDING_WW_NOLIMIT', glob=1, nolimit=True))
H.resetCaches()
W.players[5].cityList[0].b[iNoLimit] = 1
check(not H._ruleWonders(5, W.players[5], 5, T5, -1), '29 + one bNoLimit wonder (the engine does not count it): no')
setWonders(3, 10, 0)
for k in range(5):
    advance()
    turnAll(6)
check(owns(5, 'BUILDING_HZ_CHRONICLE_WONDERS') == 1, '30 from ten eras: granted by the pulse')

say('')
say('9b. Rule 8: one new marker per team per turn; a held-back one comes the next turn, not five turns later')
newWorld(nWonders=200)
give(5, 'BUILDING_HZ_CHRONICLE_HALL')
for t in D.CAPSTONES_R8:
    give(5, t)
for e in eras[:10]:
    for i in [x for x in W.wonders if W.buildings[x].kw.get('tech', -1) >= 0 and
              W.techs[W.buildings[x].kw['tech']].kw['era'] == e][:3]:
        W.players[5].cityList[0].b[i] = 1
got = {}
for k in range(8):
    advance()
    turnAll(6)
    for t in ('BUILDING_HZ_CHRONICLE_CRAFTS', 'BUILDING_HZ_CHRONICLE_WONDERS'):
        if owns(5, t) and t not in got:
            got[t] = W.turn
tC = got.get('BUILDING_HZ_CHRONICLE_CRAFTS')
tW = got.get('BUILDING_HZ_CHRONICLE_WONDERS')
check(tC is not None and tW == tC + 1, 'Crafts and Wonders due on the same fifth turn: Crafts at turn %s, Wonders at %s'
      % (tC, tW))

say('')
say('10. Types missing from the game, players without a capital, failures')
missing = ('BUILDING_HZ_VOYAGE_LANDFALL', 'BUILDING_HZ_CHRONICLE_HALL', D.TERRAFORMED_WONDERS[3], DV_HALLS[0],
           'TERRAIN_GREEN_MARS', D.ASSEMBLY_SOURCE, D.CHARTER_VOTES[0], D.CAPSTONES_R8[0])
newWorld(missing=missing)
give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS')
for k in range(4):
    give(0, D.DEPARTURE_HALLS[k])
give(0, 'BUILDING_HZ_GARDEN_INSTITUTE')
W.teams[0].techs[bid('TECH_PLANETARY_TERRAFORMING')] = 1
for k in range(60):
    advance()
    turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 1, 'with eight Types missing the rest still works (Fleet granted)')
check(not [a for a in ASKED if not a.startswith('COLOR_')], 'getInfoTypeForString never asked for a Type (%s)' % ASKED[:3])
check(not TRACE and 'pulse' not in H._errors, 'no exception')
newWorld()
W.players[0].capital = None
W.players[6].alive = True
W.players[6].team = 0                 # a second member of team 0, with a capital
give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS', 1)
for k in range(4):
    give(0, D.DEPARTURE_HALLS[k], 2)
advance()
turnAll(7)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 1 and bid('BUILDING_HZ_VOYAGE_FLEET_AWAY') in W.players[6].capital.b,
      'leader without a capital: granted in the capital of the other team member')
newWorld()
W.players[0].capital = None
give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS', 1)
for k in range(4):
    give(0, D.DEPARTURE_HALLS[k], 2)
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 0, 'a team without any capital: nothing granted, no error')
W.players[0].capital = W.players[0].cityList[1]
advance()
turnAll(6)
check(owns(0, 'BUILDING_HZ_VOYAGE_FLEET_AWAY') == 1, '... and granted once it has a capital again')
newWorld()
W.raiseCount = True
r = pulse(0)
W.raiseCount = False
check(r is False and 'pulse' in H._errors, 'an engine failure inside the pulse: False, logged once')

say('')
say('11. Story pacer (round-8 stories of an era: period 8n, slot 8r+4)')
newWorld()
for t in ('EVENTTRIGGER_HZ_ZA_E05_OLD', 'EVENTTRIGGER_HZ_ZD_E05_ONE', 'EVENTTRIGGER_HZ_ZE_E05_TWO',
          'EVENTTRIGGER_HZ_ZB_E05_OLD2', 'EVENTTRIGGER_HZ_ZG_E05_THREE', 'EVENTTRIGGER_HZ_ZF_E09_SOLO',
          'EVENTTRIGGER_HZ_ZD_EXX_BAD', 'EVENTTRIGGER_HZ_ZD_E05_'):
    W.add(W.triggers, Info(t))
H.resetCaches()
r8 = [W.ids[t] for t in ('EVENTTRIGGER_HZ_ZD_E05_ONE', 'EVENTTRIGGER_HZ_ZE_E05_TWO', 'EVENTTRIGGER_HZ_ZG_E05_THREE')]
hits = {}
for turn in range(0, 48):
    W.turn = turn
    for i in r8 + [W.ids['EVENTTRIGGER_HZ_ZF_E09_SOLO']]:
        if H.storyTurn((Data(0, i),)):
            hits.setdefault(i, []).append(turn)
check([hits.get(i) for i in r8] == [[4, 28], [12, 36], [20, 44]], 'era 5: three stories, slots 4 / 12 / 20 of a 24-turn cycle: %s'
      % [hits.get(i) for i in r8])
check(hits.get(W.ids['EVENTTRIGGER_HZ_ZF_E09_SOLO']) == [4, 12, 20, 28, 36, 44], 'era 9: one story, every 8 turns at slot 4')
r7 = H._stories().get(W.ids['EVENTTRIGGER_HZ_ZA_E05_OLD'])
check(r7 is None, 'round-7 stories (ZA, ZB) are not paced here')
check(H.storyTurn((Data(0, W.ids['EVENTTRIGGER_HZ_ZD_EXX_BAD']),)) is True and
      H.storyTurn((Data(0, W.ids['EVENTTRIGGER_HZ_ZD_E05_']),)) is True, 'malformed Types: True (not paced)')
check(H.storyTurn((Data(0, 99999),)) is True, 'a trigger index out of range: True')
H.resetCaches()
saved = W.triggers
W.triggers = []
check(H.storyTurn((Data(0, 3),)) is True, 'a session without stories: True')
W.triggers = saved

say('')
say('12. Old Books 2 (round-8 technologies only; Stellar destiny ones only in the Stellar era; prerequisites held)')
newWorld()
T = {}


def tech(t, era=3, x=0, orp=(), andp=()):
    T[t] = W.add(W.techs, TechInfo(t, era=era, x=x, orp=tuple([T[p] for p in orp]), andp=tuple([T[p] for p in andp])))


tech('T_OLD0', x=1)
tech('T_NOT', x=1)
tech('R8_A', x=2, andp=('T_OLD0',))
tech('R8_B', x=3, andp=('R8_A',))
tech('R8_C', x=2, orp=('T_OLD0',))
tech('R8_S', x=2, andp=('T_OLD0',))
tech('R8_D', x=2, andp=('T_NOT',))
tech('R8_E', x=2, andp=('T_OLD0',))
tech('R8_X', x=2)
tech('T_OLD1', x=4, andp=('R8_A',))
tech('T_OLD2', x=5, andp=('R8_B',))
tech('T_X', x=1)
tech('T_OLD3', x=5, orp=('R8_C', 'T_X'))
tech('T_OLD4', x=5, andp=('R8_S',))
tech('T_OLD5', x=5, andp=('R8_D',))
tech('T_OLD6', x=5, orp=('R8_E', 'T_OLD0'))
D.R8_TECHS = (('R8_A', 'CA', 'ANCIENT', False), ('R8_B', 'CA', 'ANCIENT', False), ('R8_C', 'CB', 'ANCIENT', False),
              ('R8_S', 'DV', 'STELLAR', True), ('R8_D', 'CC', 'ANCIENT', False), ('R8_E', 'CD', 'ANCIENT', False),
              ('R8_X', 'CE', 'ANCIENT', False), ('R8_NOT_IN_GAME', 'CF', 'ANCIENT', False))
H.resetCaches()
for p in W.players:
    if p.alive:
        tm = W.teams[p.team]
        for t in ('T_OLD0', 'T_OLD1', 'T_OLD2', 'T_OLD3', 'T_OLD4', 'T_OLD5', 'T_OLD6'):
            tm.techs[T[t]] = 1
W.players[0].era = 9
lTypes = [W.techs[i].t for i in H._grantable(W.players[0], W.teams[0])]
check(lTypes == ['R8_A', 'R8_C', 'R8_B'], 'Transhuman player: A, C, then B (B needs A); not S (Stellar), not D (its prerequisite '
      'is not held), not E (OR list already held), not X (nothing needs it): %s' % lTypes)
W.players[0].era = ERA_TYPES.index('C2C_ERA_GALACTIC')
H.resetCaches()
lTypes = [W.techs[i].t for i in H._grantable(W.players[0], W.teams[0])]
check(lTypes == ['R8_A', 'R8_C', 'R8_S', 'R8_B'], 'Stellar player: S too: %s' % lTypes)
W.players[0].era = 9
H.resetCaches()
trig = W.ids[D.BOOKS_TRIGGER]
check(H.canOldBooks((Data(0, trig),)) is True, 'human with 3 grantable: offered')
check(H.canOldBooks((Data(1, trig),)) is False, 'AI while the human has not chosen: waits')
W.players[0].events[W.ids[D.BOOKS_EVENTS[1]]] = object()
check(H.canOldBooks((Data(1, trig),)) is True, 'AI after the human chose: offered')
check(H.canDefer((W.ids[D.BOOKS_EVENTS[1]], Data(0, trig))) is True and
      H.canDefer((W.ids[D.BOOKS_EVENTS[1]], Data(1, trig))) is False, 'choice 2 for humans only')
help1 = H.getOldBooksHelp((W.ids[D.BOOKS_EVENTS[0]], Data(0, trig)))
help2 = H.getOldBooksHelp((W.ids[D.BOOKS_EVENTS[1]], Data(0, trig)))
check('OLD_BOOKS_2_1_HELP|(3,)' in help1 and 'R8_A' in help1 and '2_2_HELP' in help2, 'help texts of both choices')
H.doOldBooks((W.ids[D.BOOKS_EVENTS[0]], Data(1, trig)))
g = W.teams[1].granted
check([W.techs[x[0]].t for x in g] == ['R8_A', 'R8_C', 'R8_B'] and not [x for x in g if x[3] or x[4] or not x[1]],
      'grant: in order, setHasTech(tech, True, player, bFirst False, bAnnounce False)')
check(H.canOldBooks((Data(1, trig),)) is False, 'after the grant: nothing left to offer')
D.R8_TECHS = (('R8_NOT_IN_GAME', 'CF', 'ANCIENT', False),)
H.resetCaches()
check(H.canOldBooks((Data(0, trig),)) is False, 'a table whose Types are all missing: not offered, no error')
check('canOldBooks' not in H._errors and 'doOldBooks' not in H._errors, 'no exception in the Old Books 2')

say('')
say('13. Great Filters (offer, warnings, trials, record, prepared)')
newWorld()
G = D.ERA_GATEWAYS


def know(iTeam, era):
    for e, g in G:
        W.teams[iTeam].techs[W.ids[g]] = 1
        if e == era:
            break


def forget(iTeam, era):
    W.teams[iTeam].techs.pop(W.ids[dict(G)[era]], None)


offer = W.ids[D.FILTER_OFFER_TRIGGER]
check(not H.filterOffer((Data(0, offer),)), 'offer: before the Atomic gateway: no')
know(0, 'C2C_ERA_ATOMIC')
check(H.filterOffer((Data(0, offer),)), 'offer: Atomic gateway known, no answer yet: yes')
W.turn = 100
give(0, D.FILTER_ACCEPTED)
check(not H.filterOffer((Data(0, offer),)), 'offer: answered (ACCEPTED marker): no')
w1 = W.ids['EVENTTRIGGER_HZ_DF_W1']
t1 = W.ids['EVENTTRIGGER_HZ_DF_T1']
w2 = W.ids['EVENTTRIGGER_HZ_DF_W2']
W.turn = 124
check(not H.filterWarn((Data(0, w1),)), 'warning 1 at offer + 24: no')
W.turn = 125
check(H.filterWarn((Data(0, w1),)), 'warning 1 at offer + 25: yes')
check(not H.filterWarn((Data(1, w1),)), 'warning 1 for a player who did not accept: no')
check(not H.filterTrial((Data(0, t1),)), 'trial 1 before its warning: no')
know(0, 'C2C_ERA_INFORMATION')
check(not H.filterWarn((Data(0, w2),)), 'warning 2 before filter 1 began (gateway known): no')
H.filterRecord((W.ids['EVENT_HZ_DF_W1_1'], Data(0, w1)))
check(STORE.get(('Horizons', 'crescendo'))[0]['f'] == {1: [125, None]}, 'warning recorded: %s'
      % STORE.get(('Horizons', 'crescendo'))[0]['f'])
check(not H.filterWarn((Data(0, w1),)), 'warning 1 again: no')
W.turn = 134
check(not H.filterTrial((Data(0, t1),)), 'trial 1 at warning + 9: no')
W.turn = 135
check(H.filterTrial((Data(0, t1),)), 'trial 1 at warning + 10: yes')
check(not H.filterWarn((Data(0, w2),)), 'warning 2 while filter 1 is unresolved: no')
check(not H.filterCanReady((W.ids['EVENT_HZ_DF_T1_1'], Data(0, t1))), '"we were ready" without the alternative: no')
W.teams[0].techs[W.ids['TECH_PREP_A']] = 1
check(H.filterCanReady((W.ids['EVENT_HZ_DF_T1_1'], Data(0, t1))), '"we were ready" with the technology: yes')
H.filterRecord((W.ids['EVENT_HZ_DF_T1_1'], Data(0, t1)))
check(not H.filterTrial((Data(0, t1),)), 'trial 1 again: no')
W.turn = 159
check(not H.filterWarn((Data(0, w2),)), 'warning 2 at trial 1 + 24: no')
W.turn = 160
check(H.filterWarn((Data(0, w2),)), 'warning 2 at trial 1 + 25: yes')
check(not H.filterCanReady((W.ids['EVENT_HZ_DF_T2_1'], Data(0, w2))), 'filter 2 ready: 0 of 3 buildings, missing tech: no')
for k in range(3):
    give(0, 'BUILDING_PREP_B', k)
check(H.filterCanReady((W.ids['EVENT_HZ_DF_T2_1'], Data(0, w2))), 'filter 2 ready: 3 copies: yes')
# an old game: filter 1 left behind (the Nanotech gateway = Atomic + 2 is known), so filter 2 counts from the offer
newWorld()
know(2, 'C2C_ERA_NANOTECH')
W.turn = 50
give(2, D.FILTER_ACCEPTED)
W.turn = 80
check(not H.filterWarn((Data(2, w1),)), 'old game: warning 1 of an era left behind: no')
check(H.filterWarn((Data(2, w2),)), 'old game: warning 2 (filter 1 left behind, offer + 30): yes')
check(H.filterCanDecline((0, Data(0, offer))) and not H.filterCanDecline((0, Data(1, offer))), 'decline: humans only')
# the Preparedness alternative: mean of the five most populous cities
P2 = W.players[2]
for k in range(7):
    P2.cityList.append(City(2, 2, 10 + k))
pops = [5, 40, 30, 20, 10, 50, 60, 1, 2, 3]
vals = [0, 60, 50, 40, 30, 70, 80, 99, 99, 99]
for k in range(10):
    P2.cityList[k].pop = pops[k]
    P2.cityList[k].prop[1] = vals[k]
check(H._meanPreparedness(P2, 5) == 60, 'mean Preparedness of the five most populous cities: %s (want 60)'
      % H._meanPreparedness(P2, 5))
check(H.filterPrepared(2, 3), 'filter 3 ("prep>=50"): ready')
P2.cityList[6].prop[1] = 20
check(not H.filterPrepared(2, 3), 'filter 3 with the largest city at 20 (mean 48): not ready')

say('')
say('13b. hzCrescendoPrepared (prepared-city story choices, level %d)' % D.PREPARED_LEVEL)
city = W.players[0].cityList[1]
city.prop[1] = 30
check(H.prepared((7, Data2(0, city.id))), 'Preparedness 30: prepared')
city.prop[1] = 29
check(not H.prepared((7, Data2(0, city.id))), 'Preparedness 29: not prepared')
check(not H.prepared((7, Data2(0, -1))), 'no city in the trigger data: not prepared')
city.prop[1] = 99
D.PREPARED_LEVEL = None
check(not H.prepared((7, Data2(0, city.id))), 'level not fixed by batch YP yet: never prepared')
D.PREPARED_LEVEL = 30
newWorld(missing=(D.PREPAREDNESS_PROPERTY,))
W.players[0].cityList[1].prop[1] = 99
check(not H.prepared((7, Data2(0, W.players[0].cityList[1].id))), 'no Preparedness property in the game: never prepared')
check(REI.hzCrescendoPrepared((7, Data2(0, -1))) is False, 'wrapper hzCrescendoPrepared')
check('prepared' not in H._errors, 'no exception in prepared()')
sys.modules['SdToolKit'] = None
check(not H.filterWarn((Data(2, w2),)), 'SdToolKit cannot be imported: no warning (safe default), logged')
sys.modules['SdToolKit'] = sdk

say('')
say('14. selfCheck')


def completeWorld(missing=()):
    newWorld(missing=missing)
    W.secretarySources[W.ids[D.ASSEMBLY_SOURCE]] = 1
    W.add(W.techs, TechInfo('TECH_NOT_IN_GAME'))     # the filter test's deliberately missing alternative
    D.R8_TECHS = ()
    H.resetCaches()


completeWorld()
n = H.selfCheck()
check(n == 0, 'a complete world: 0 problems (got %d)' % n)
completeWorld()
for b in W.buildings:
    th = b.kw.get('thr', {})
    if W.vic['VICTORY_HZ_GARDEN'] in th:
        del th[W.vic['VICTORY_HZ_GARDEN']]
W.buildings[bid('BUILDING_HZ_CONCORD_SPEAKER')].kw['cost'] = 500
n = H.selfCheck()
check(n == 3, 'Garden without carriers + a buildable marker (as a marker and as a granted building): 3 problems '
      '(got %d)' % n)
completeWorld()
W.secretarySources = {}
check(H.selfCheck() == 1, 'an Assembly without a secretary vote is reported')
completeWorld(missing=('BUILDING_HZ_CAPSTONE_MIND', D.CHARTER_VOTES[2]))
check(H.selfCheck() == 2, 'a missing capstone and a missing Charter vote are reported')

say('')
say('15. Wrappers (loaded from wrappers_DA.py as CvRandomEventInterface)')
newWorld()
check(REI.hzCrescendoPulse((Data(0, 0),)) is False, 'hzCrescendoPulse -> False')
saved = sys.modules['HzCrescendo']
sys.modules['HzCrescendo'] = None
check(REI.hzCrescendoPulse((Data(0, 0),)) is False and REI.hzCrescendoStoryTurn((Data(0, 0),)) is True and
      REI.hzFilterWarn((Data(0, 0),)) is False and REI.hzCrescendoOldBooksHelp((0, Data(0, 0))) == u"",
      'HzCrescendo cannot be imported: the safe defaults')
sys.modules['HzCrescendo'] = saved
missingWrappers = [w for w in H.WRAPPERS if not hasattr(REI, w)]
check(not missingWrappers, 'every wrapper HzCrescendo.WRAPPERS names exists: %s' % missingWrappers)

say('')
say('17. destinyReport / destinyRows and the victory-screen block (taken from patch_victory_screen_DA.md)')
newWorld()
give(0, 'BUILDING_HZ_VOYAGE_CARTOGRAPHY')
give(0, 'BUILDING_HZ_VOYAGE_PRECURSORS')
give(1, 'BUILDING_HZ_CHRONICLE_HALL')
W.countdown[(0, W.vic['VICTORY_DYSON_SWARM'])] = 0
rep = H.destinyReport(0)
check([r[0] for r in rep] == ['VOYAGE', 'GARDEN', 'CONCORD', 'CHRONICLE', 'SWARM'], 'five destinies, the Dyson Swarm last: %s'
      % [r[0] for r in rep])
check(rep[4][3] is True and rep[0][3] is False, '"fulfilled" = victory countdown >= 0 (Swarm yes, Voyage no)')
check([x[3] for x in rep[0][4]] == [1, 1, 0, 0, 0], 'Voyage stations owned: %s' % [x[3] for x in rep[0][4]])
rows = H.destinyRows(0, 1)
check(rows[0][0] == 0 and 'VICTORY_HZ_VOYAGE' in rows[0][1] and 'STATIONS|(2, 5)' in rows[0][2] and
      'STATIONS|(0, 5)' in rows[0][3], 'Voyage row: own 2 of 5, rival 0 of 5: %s / %s / %s' % (rows[0][1], rows[0][2],
                                                                                               rows[0][3]))
check(len(rows) == 5 + 19 + len(D.EXTRA_DESTINIES[0][2]), 'one row per destiny and per station: %d' % len(rows))
sw = [r for r in rows if r[0] == 0 and 'DYSON' in r[1]]
check(sw and 'FULFILLED' in sw[0][2], 'the Swarm row says Fulfilled')
check(not [r for r in H.destinyRows(0, -1) if r[3]], 'no rival known: the rival column stays empty')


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


class FakeScreen(object):
    def __init__(self):
        self.rows = 0
        self.cells = []

    def appendTableRow(self, t):
        self.rows += 1
        return self.rows - 1

    def setTableText(self, t, col, row, text, *rest):
        self.cells.append((row, col, text))


vs = mdBlocks(DA + '/Python/patch_victory_screen_DA.md')
check(len(vs) == 2 and vs[0][0] == 'anchor' and vs[1][0] == 'insert-before', 'victory-screen patch: one anchor, one block')
live = readfile(HZ_DIR + '/../Assets/Python/Screens/CvVictoryScreen.py').replace('\r\n', '\n')
check(live.count(vs[0][1]) == 1, 'its anchor occurs exactly once in the live CvVictoryScreen.py')
block = '\n'.join([ln[5:] for ln in vs[1][1].split('\n')])
code = compile(block, 'patch_victory_screen_DA', 'exec')


def runScreen(bMet):
    scr = FakeScreen()
    env = {'screen': scr, 'szTable': 'T', 'iRow': 0, 'iTeamAct': 0, 'iBestTeam': 1, 'bMetHuman': bMet,
           'ufont3b': u'<3b>', 'ufont2b': u'<2b>', 'ufont2': u'<2>', 'eWidGen': 0, 'TRNSLTR': Translator()}
    exec(code, env)
    return scr


scr = runScreen(True)
check(scr.rows == 1 + len(rows) + 1, 'the block appends a heading, %d rows and a blank row (got %d)' % (len(rows), scr.rows))
check([cell for cell in scr.cells if cell[1] == 3], 'rival column filled when the rival is met')
scr = runScreen(False)
check(not [cell for cell in scr.cells if cell[1] == 3], 'rival column empty when the rival is not met')
saved = sys.modules['HzCrescendo']
sys.modules['HzCrescendo'] = None
scr = runScreen(True)
sys.modules['HzCrescendo'] = saved
check(scr.rows == 0, 'HzCrescendo missing: the screen is left exactly as it was')

say('')
say('18. The HzTapestry patch (taken from patch_hztapestry_DA.md, applied to the live HzTapestry.py)')
tp = mdBlocks(DA + '/Python/patch_hztapestry_DA.md')
check(len(tp) == 6, 'three anchors with their blocks')
srcT = readfile(LIVE_CONTRIB + '/HzTapestry.py').replace('\r\n', '\n')
patched = applyPatch(srcT, tp)
modP = ModuleType('HzTapestryPatched')
exec(compile(patched, 'HzTapestry (patched)', 'exec'), modP.__dict__)
check(True, 'the patched HzTapestry.py compiles and loads')
newWorld()
r7type = D.R7_TECHS[0]
T7 = W.add(W.techs, TechInfo(r7type, era=3, x=3))
T8 = W.add(W.techs, TechInfo('TECH_HZ_R8_TEST', era=3, x=3))
TO = W.add(W.techs, TechInfo('TECH_OWNED_TEST', era=3, x=4, andp=(T7, T8)))
W.teams[0].techs[TO] = 1
HzT.resetCaches()
modP.resetCaches()
gOld = [W.techs[i].t for i in HzT._ordered(HzT._gaps(W.players[0], W.teams[0]))]
gNew = [W.techs[i].t for i in modP._ordered(modP._gaps(W.players[0], W.teams[0]))]
check(sorted(gOld) == sorted([r7type, 'TECH_HZ_R8_TEST']), 'unpatched round 7 offers the round-8 technology too: %s' % gOld)
check(gNew == [r7type], 'patched round 7 offers only its own: %s' % gNew)
for t in ('EVENTTRIGGER_HZ_ZA_E05_OLD', 'EVENTTRIGGER_HZ_ZD_E05_NEW'):
    W.add(W.triggers, Info(t))
HzT.resetCaches()
modP.resetCaches()
check(len(HzT._stories()) == 2 and len(modP._stories()) == 1 and W.ids['EVENTTRIGGER_HZ_ZA_E05_OLD'] in modP._stories(),
      'patched round-7 pacer counts only ZA / ZB / ZC stories')
sys.modules['HzCrescendoData'] = None
modQ = ModuleType('HzTapestryPatched2')
exec(compile(patched, 'HzTapestry (patched)', 'exec'), modQ.__dict__)
gQ = [W.techs[i].t for i in modQ._ordered(modQ._gaps(W.players[0], W.teams[0]))]
check(sorted(gQ) == sorted(gOld) and len(modQ._stories()) == 2, 'patched, but HzCrescendoData missing: exactly as before')
sys.modules['HzCrescendoData'] = D

say('')
say('19. The offer is asked only once: the record keeps the answer')
newWorld()
know(0, 'C2C_ERA_ATOMIC')
W.turn = 200
give(0, D.FILTER_DECLINED)
advance()
turnAll(6)                                   # the pulse records the answer
W.players[0].capital.b.pop(bid(D.FILTER_DECLINED))
W.players[0].capital = None                  # lost with the capital, and no capital to give it back to
check(not H.filterOffer((Data(0, offer),)), 'answer lost with the capital: the offer is NOT asked again')
check(H.filterOffer((Data(1, offer),)) is False, 'a player without the gateway: no offer')
know(3, 'C2C_ERA_ATOMIC')
check(H.filterOffer((Data(3, offer),)), 'a player who never answered: offered')
W.players[0].capital = W.players[0].cityList[1]
advance()
turnAll(6)
check(owns(0, D.FILTER_DECLINED) == 1, 'the answer comes back with the next capital')
newWorld()
know(4, 'C2C_ERA_ATOMIC')
W.turn = 300
give(4, D.FILTER_ACCEPTED)
W.turn = 310
turnAll(6)                                   # recorded at 310, though built in year 300
W.turn = 334
check(not H.filterWarn((Data(4, w1),)), 'with the record: counts from the recorded turn (310 + 25 = 335): not at 334')
W.turn = 335
check(H.filterWarn((Data(4, w1),)), '... and at 335: yes')
H.filterRecord((W.ids['EVENT_HZ_DF_W1_1'], Data(4, w1)))
W.turn = 345
give(4, 'BUILDING_HZ_LESSON_HOTLINE')        # the ready choice grants the lesson, then the callback records it
H.filterRecord((W.ids['EVENT_HZ_DF_T1_1'], Data(4, t1)))
check('BUILDING_HZ_LESSON_HOTLINE' in STORE[('Horizons', 'crescendo')][4]['g'],
      'the lesson granted by a trial choice is recorded by the callback at once')

say('')
say('20. The Swarm\'s Epilogue: 5 turns x speed after the pulse first sees the Coordinator')
for sLabel, speed, need in (('Normal', 100, 5), ('Snail', 600, 30)):
    newWorld()
    W.speed = speed
    epi = W.ids[D.SWARM_EPILOGUE_TRIGGER]
    W.turn = 500
    turnAll(6)
    check(not H.swarmEpilogue((Data(1, epi),)), '%s: without the Coordinator: no' % sLabel)
    give(1, D.SWARM_COORDINATOR)
    turned = None
    for k in range(need + 3):
        advance()
        turnAll(6)                           # the pulse first, then the Epilogue's test (file order DA < DS)
        if turned is None and H.swarmEpilogue((Data(1, epi),)):
            turned = W.turn
    check(turned == 501 + need, '%s: first seen at turn 501, Epilogue possible from turn %s (want %d)'
          % (sLabel, turned, 501 + need))
newWorld()
sys.modules['SdToolKit'] = None
W.turn = 600
give(2, D.SWARM_COORDINATOR)
W.turn = 604
r4 = H.swarmEpilogue((Data(2, W.ids[D.SWARM_EPILOGUE_TRIGGER]),))
W.turn = 605
r5 = H.swarmEpilogue((Data(2, W.ids[D.SWARM_EPILOGUE_TRIGGER]),))
sys.modules['SdToolKit'] = sdk
check(not r4 and r5, 'without SdToolKit: from the Coordinator\'s build year (600 + 5)')
check(REI.hzSwarmEpilogue((Data(9, 0),)) is False, 'wrapper hzSwarmEpilogue')

say('')
say('16. Cost: 25 players, 161 cities for player 0, 1,300 World Wonders among 5,000 buildings, 21,600 plots, 446 Martian')
newWorld(nPlayers=25, nCities=10, nWonders=1300, mapW=180, mapH=120, nMars=446, extraBuildings=3300)
for k in range(151):
    W.players[0].cityList.append(City(0, 0, 100 + k))
for p in range(25):
    for t in ('BUILDING_HZ_VOYAGE_PRECURSORS', 'BUILDING_HZ_GARDEN_INSTITUTE', 'BUILDING_HZ_CONCORD_ENVOYS',
              'BUILDING_HZ_CHRONICLE_HALL'):
        give(p, t)
    W.teams[p].techs[bid('TECH_PLANETARY_TERRAFORMING')] = 1
    for q in range(25):
        if q != p:
            W.teams[p].met[q] = 1
    for k in range(12):
        W.players[p].cityList[0].b[W.wonders[(p * 7 + k * 50) % 1300]] = 1
W.activeSources[W.ids[D.ASSEMBLY_SOURCE]] = 1
W.secretarySources[W.ids[D.ASSEMBLY_SOURCE]] = 1
W.turn = 1000
c0 = CALLS[0]
t0 = clock and clock()
turnAll(25)                 # the first turn of a session: name tables, Mars plot list, wonder table
first = CALLS[0] - c0
t1 = clock and clock()
perTurn = []
times = []
for k in range(10):
    W.turn += 1
    c0 = CALLS[0]
    ta = clock and clock()
    turnAll(25)
    tb = clock and clock()
    perTurn.append(CALLS[0] - c0)
    if clock:
        times.append(tb - ta)
check(not H.grantLog, 'worst case (every gate open, no condition met): no grant')
avg = sum(perTurn) / 10.0
say('  engine calls: first turn of a session %d; then per game turn min %d, max %d, mean %.0f = %.0f per player'
    % (first, min(perTurn), max(perTurn), avg, avg / 25))
say('  at 2.5 microseconds per real engine call: heaviest turn %.1f ms, mean %.2f ms per player per turn, first turn %.0f ms'
    % (max(perTurn) * 0.0025, avg / 25 * 0.0025, first * 0.0025))
if clock and times:
    say('  fake-engine wall time: first turn %.1f ms, heaviest later turn %.1f ms, mean %.2f ms per player per turn'
        % ((t1 - t0) * 1000, max(times) * 1000, sum(times) / len(times) / 25 * 1000))
check(max(perTurn) * 0.0025 < 30, 'heaviest turn under 30 ms (estimate)')
check(avg / 25 * 0.0025 < 1, 'mean under 1 ms per player per turn (estimate)')

say('')
check(not UNKNOWN, 'no API outside the fakes was used: %s' % sorted(dict.fromkeys(UNKNOWN).keys())[:10])
say('')
say('RESULT: %d checks failed' % len(FAIL))
for f in FAIL:
    say('  FAILED: ' + f)
out = open(HZ_OUT, 'w')
out.write('\n'.join(LINES) + '\n')
out.close()
