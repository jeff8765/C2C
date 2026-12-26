# Stub test of batch TX (HzTapestry.py + the patched mod files). Runs UNCHANGED inside the game's own interpreter
# (python24.dll, Python 2.4.1, no standard library; started by run_tests_tx.py through QP's run_py24.ps1, the game is
# not started) and under Python 3. Fake CyGlobalContext / tech infos / teams / players / game with only the methods
# of the real API that HzTapestry may use (a missing one raises AttributeError, which the tests notice; an index the
# real DLL would not guard raises IndexError). Every engine call of the fakes is counted.
#   HZ_DIR  folder prepared by run_tests_tx.py: HzTapestry.py, the PATCHED mod files (and the originals as *.orig.py),
#           the inserted blocks as block_*.txt, and - if the plan is readable - plan_graph.txt (the woven tree)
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
try:
    xrange
except NameError:
    xrange = range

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


def ncalls(prefix=None):
    n = 0
    for k in CALLS.keys():
        if prefix is None or k.startswith(prefix):
            n += CALLS[k]
    return n


def readfile(name):
    f = open(HZ_DIR + '/' + name, 'r')
    s = f.read()
    f.close()
    return s


def exists(name):
    try:
        f = open(HZ_DIR + '/' + name, 'r')
        f.close()
        return True
    except IOError:
        return False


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
    return '[time] %.3f s in this host with fake objects (not the engine)' % (t1 - t0)


class Rand(object):
    def __init__(self, seed):
        self.s = seed

    def next(self, n):
        self.s = (self.s * 1103515245 + 12345) % 2147483648
        if n <= 0:
            return 0
        return (self.s // 65536) % n


class Capture(object):
    def __init__(self):
        self.lines = []

    def write(self, s):
        self.lines.append(s)

    def flush(self):
        pass


# --------------------------------------------------------------------------------------------------------- fakes
class TechInfo(object):
    def __init__(self, sType, x, y, disabled, era):
        self.t = sType
        self.x = x
        self.y = y
        self.disabled = disabled
        self.era = era
        self.ors = []
        self.ands = []

    def getType(self):
        c('TechInfo.getType')
        return self.t

    def getDescription(self):
        c('TechInfo.getDescription')
        return UNICODE('Name of ' + self.t[5:])

    def getGridX(self):
        c('TechInfo.getGridX')
        return self.x

    def getGridY(self):
        c('TechInfo.getGridY')
        return self.y

    def getPrereqOrTechs(self):
        c('TechInfo.getPrereqOrTechs')
        return list(self.ors)

    def getPrereqAndTechs(self):
        c('TechInfo.getPrereqAndTechs')
        return list(self.ands)


class EventTriggerInfo(object):
    def __init__(self, sType):
        self.t = sType

    def getType(self):
        c('EventTriggerInfo.getType')
        return self.t


class CivicOptionInfo(object):
    def __init__(self, sType, sName):
        self.t = sType
        self.n = sName

    def getType(self):
        return self.t

    def getDescription(self):
        return UNICODE(self.n)


class CivicInfo(object):
    def __init__(self, iCivic, sName, iTech):
        self.id = iCivic
        self.n = sName
        self.tech = iTech
        self.bad = False

    def getTechPrereq(self):
        c('CivicInfo.getTechPrereq')
        if self.bad:
            raise RuntimeError('fake: civic info')
        return self.tech

    def getDescription(self):
        return UNICODE(self.n)


class Team(object):
    def __init__(self, gc, iTeam):
        self.gc = gc
        self.id = iTeam
        self.techs = {}
        self.calls = []
        self.failOn = {}

    def _chk(self, i):
        if i < 0 or i >= len(self.gc.infos):
            raise IndexError('fake: tech index %r is out of range (the DLL does not guard it)' % (i,))

    def isHasTech(self, i):
        c('Team.isHasTech')
        self.gc.boom()
        self._chk(i)
        return i in self.techs

    def setHasTech(self, i, bNewValue, iPlayer, bFirst, bAnnounce):
        c('Team.setHasTech')
        self.gc.boom()
        self._chk(i)
        self.calls.append((i, bNewValue, iPlayer, bFirst, bAnnounce))
        if i in self.failOn:
            raise RuntimeError('fake: setHasTech')
        if bNewValue and i not in self.techs:
            self.techs[i] = 1
            for p in self.gc.players:
                if p.alive and p.team == self.id:
                    p.score += 1 + self.gc.infos[i].era         # CvPlayer::processTech -> changeTechScore

    def isHuman(self):
        c('Team.isHuman')
        self.gc.boom()
        for p in self.gc.players:
            if p.alive and p.team == self.id and p.human:
                return True
        return False

    def getNumAdjacentResearch(self):           # only the bench scenario (section 16) uses it
        return 0


class Player(object):
    def __init__(self, gc, i, iTeam, human=False, alive=True, npc=False):
        self.gc = gc
        self.id = i
        self.team = iTeam
        self.human = human
        self.alive = alive
        self.npc = npc
        self.score = 0
        self.forbidden = {}
        self.asked = []

    def isAlive(self):
        c('Player.isAlive')
        self.gc.boom()
        return self.alive

    def isNPC(self):
        c('Player.isNPC')
        return self.npc

    def isHuman(self):
        c('Player.isHuman')
        return self.human

    def getTeam(self):
        c('Player.getTeam')
        return self.team

    def getTechScore(self):
        c('Player.getTechScore')
        return self.score

    # ---- only the bench scenario (section 16) uses these
    def trigger(self, eTrigger):
        self.gc.dll.trigger(self.id, eTrigger)

    def isHumanDisabled(self):
        return False

    def getCivilizationShortDescription(self, iForm):
        return 'Civ%d' % self.id

    def getCurrentEra(self):
        return 3

    def getNumCities(self):
        return 5

    def getCurrentResearch(self):
        return -1

    def getLengthResearchQueue(self):
        return 0

    def getEventOccured(self, iEvent):
        return getattr(self, 'occurred', {}).get(iEvent)

    def canEver(self, i):
        return not self.gc.infos[i].disabled and i not in self.forbidden

    def canResearch(self, i, bRightNow, bSpecialRequirements):
        # CvPlayer::canResearch (CvPlayer.cpp 8386-8426)
        c('Player.canResearch')
        self.gc.boom()
        if i < 0 or i >= len(self.gc.infos):
            raise IndexError('fake: tech index %r is out of range (the DLL does not guard it)' % (i,))
        self.asked.append((i, bRightNow, bSpecialRequirements))
        techs = self.gc.teams[self.team].techs
        if i in techs or not self.canEver(i):
            return False
        if bRightNow:
            info = self.gc.infos[i]
            if info.ors:
                bOk = False
                for j in info.ors:
                    if j in techs:
                        bOk = True
                        break
                if not bOk:
                    return False
            for j in info.ands:
                if self.canEver(j) and j not in techs:
                    return False
        return True


class Game(object):
    def __init__(self, gc):
        self.gc = gc
        self.turn = 100
        self.network = False
        self.active = 0
        self.wb = False
        self.options = {}
        self.soren = Rand(4242)             # the synchronised random number generator
        self.sorenDraws = 0
        self.mapr = Rand(777)               # the map random number generator
        self.mapDraws = 0
        self.civs = 8
        self.autoplay = {}

    def setAIAutoPlay(self, iPlayer, n):        # only the bench scenario (section 16): the seat is run by the AI
        self.autoplay[iPlayer] = n
        self.gc.players[iPlayer].human = False

    def getAIAutoPlay(self, iPlayer):
        return self.autoplay.get(iPlayer, 0)

    def getSorenRandNum(self, n, msg):
        c('Game.getSorenRandNum')
        self.sorenDraws += 1
        return self.soren.next(n)

    def mapRand(self, n):
        self.mapDraws += 1
        return self.mapr.next(n)

    def countCivPlayersAlive(self):
        c('Game.countCivPlayersAlive')
        return self.civs

    def GetWorldBuilderMode(self):
        c('Game.GetWorldBuilderMode')
        return self.wb

    def getGameTurn(self):
        c('Game.getGameTurn')
        self.gc.boom()
        return self.turn

    def isNetworkMultiPlayer(self):
        c('Game.isNetworkMultiPlayer')
        return self.network

    def getElapsedGameTurns(self):              # only the bench scenario (section 16)
        return getattr(self, 'elapsed', 0)

    def isOption(self, eOption):
        c('Game.isOption')
        return eOption in self.options

    def getActivePlayer(self):
        c('Game.getActivePlayer')
        return self.active


class GCtx(object):
    """The fake CyGlobalContext. spec: [(Type, x, y, 'OR types', 'AND types', disabled, era)]."""

    def __init__(self, spec, nPlayers=6):
        self.broken = False
        self.idx = {}
        self.infos = []
        for row in spec:
            self.idx[row[0]] = len(self.infos)
            self.infos.append(TechInfo(row[0], row[1], row[2], row[5], row[6]))
        i = 0
        for row in spec:
            for n in row[3].split():
                self.infos[i].ors.append(self.idx[n])
            for n in row[4].split():
                self.infos[i].ands.append(self.idx[n])
            i += 1
        self.game = Game(self)
        self.maxPC = nPlayers
        self.teams = []
        for t in range(nPlayers + 1):
            self.teams.append(Team(self, t))
        self.players = []
        self.options = []
        self.civics = []
        self.triggers = []
        self.events = []
        self.dll = None
        self.map = None
        self.bonuses = []
        self.mapBonuses = []
        self.bonusClasses = []
        self.colors = {'COLOR_TECH_TEXT': 7, 'EVENTTRIGGER_HZ_OLD_BOOKS': 3, 'EVENT_HZ_OLD_BOOKS_1': 5,
                       'EVENT_HZ_OLD_BOOKS_2': 6}

    def boom(self):
        if self.broken:
            raise RuntimeError('fake: engine failure')

    def addPlayer(self, iTeam, human=False, alive=True, npc=False):
        p = Player(self, len(self.players), iTeam, human, alive, npc)
        self.players.append(p)
        return p

    def own(self, iTeam, names):
        """the team owns exactly these techs; its living members' tech score is the sum of 1 + era"""
        t = self.teams[iTeam]
        t.techs = {}
        n = 0
        for nm in names.split():
            t.techs[self.idx[nm]] = 1
            n += 1 + self.infos[self.idx[nm]].era
        for p in self.players:
            if p.team == iTeam:
                p.score = n

    def names(self, lTechs):
        out = []
        for i in lTechs:
            out.append(self.infos[i].t[len('TECH_HZ_'):])
        return ' '.join(out)

    # ---- the API
    def getNumTechInfos(self):
        c('GC.getNumTechInfos')
        self.boom()
        return len(self.infos)

    def getTechInfo(self, i):
        c('GC.getTechInfo')
        self.boom()
        if i < 0 or i >= len(self.infos):
            return None
        return self.infos[i]

    def getPlayer(self, i):
        c('GC.getPlayer')
        self.boom()
        if i < 0 or i >= len(self.players):
            return None
        return self.players[i]

    def getTeam(self, i):
        c('GC.getTeam')
        self.boom()
        if i < 0:
            raise IndexError('fake: GC.getTeam(%r) - CyGlobalContext.getTeam does not guard a negative index' % (i,))
        return self.teams[i]

    def getGame(self):
        c('GC.getGame')
        self.boom()
        return self.game

    def getMAX_PC_PLAYERS(self):
        c('GC.getMAX_PC_PLAYERS')
        return self.maxPC

    def getInfoTypeForString(self, s):
        c('GC.getInfoTypeForString')
        return self.colors.get(s, -1)

    def getNumCivicOptionInfos(self):
        return len(self.options)

    def getCivicOptionInfo(self, i):
        c('GC.getCivicOptionInfo')
        if i < 0 or i >= len(self.options):
            return None
        return self.options[i]

    # ---- the map and its resources (section 15)
    def getMap(self):
        c('GC.getMap')
        self.boom()
        return self.map

    def getNumMapBonuses(self):
        c('GC.getNumMapBonuses')
        return len(self.mapBonuses)

    def getMapBonus(self, i):
        c('GC.getMapBonus')
        return self.mapBonuses[i]

    def getBonusInfo(self, i):
        c('GC.getBonusInfo')
        if i < 0 or i >= len(self.bonuses):
            return None
        return self.bonuses[i]

    def getBonusClassInfo(self, i):
        # as the DLL's binding: class 0 cannot be read (CyGlobalContext.cpp 164-167 tests "i > 0")
        c('GC.getBonusClassInfo')
        if i > 0 and i < len(self.bonusClasses):
            return self.bonusClasses[i]
        return None

    def getDefineINT(self, name):
        c('GC.getDefineINT')
        return {'BONUS_COUNT_PERCENTAGE_MODIFIER_ON_MORE_RESOURCES': 25}[name]

    def getNumTerrainInfos(self):
        c('GC.getNumTerrainInfos')
        return len(TERRAIN_NAMES)

    def getNumEventTriggerInfos(self):
        c('GC.getNumEventTriggerInfos')
        self.boom()
        return len(self.triggers)

    def getEventTriggerInfo(self, i):
        c('GC.getEventTriggerInfo')
        if i < 0 or i >= len(self.triggers):
            return None
        return self.triggers[i]

    # ---- only the bench scenario (section 16) uses these
    def getNumEventInfos(self):
        return len(self.events)

    def getEventInfo(self, i):
        return self.events[i]

    def getTerrainInfo(self, i):
        return EventTriggerInfo('TERRAIN_' + TERRAIN_NAMES[i])


CUR = [None]
TEXTS = {'TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP': 1, 'TXT_KEY_HZ_TAPESTRY_AND_MORE': 1,
         'TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME': 1, 'TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP': 1,
         'TXT_KEY_HZ_TAPESTRY_OLD_BOOKS_DONE': 1, 'TXT_KEY_PEDIA_FAV_CIVIC': 1,
         'TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP': 1, 'TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP_NONE': 1,
         'TXT_KEY_HZ_TAPESTRY_PROSPECT_DONE': 1, 'TXT_KEY_HZ_TAPESTRY_PROSPECT_NONE': 1,
         'TXT_KEY_HZ_TAPESTRY_PROSPECT_FOUND': 1}
ABBR = {}
BROKEN_TEXT = [False]
BROKEN_MSG = [False]
REAL_TEXT = [False]             # section 16: texts as a player reads them (no key in them), with their arguments


def CyGlobalContext():
    return CUR[0]


class CyTranslator(object):
    def getText(self, key, args):
        c('Translator.getText')
        if BROKEN_TEXT[0]:
            raise RuntimeError('fake: translator')
        if key in ABBR:
            return UNICODE(ABBR[key])
        if key not in TEXTS:
            return UNICODE(key)                 # the game returns the key itself for a text it does not know
        if REAL_TEXT[0]:
            return UNICODE(key[len('TXT_KEY_'):].lower() + ' ' + ' '.join([str(a) for a in args]))
        return UNICODE(key + '|' + repr(tuple(args)))


def sendMessage(*args, **kw):
    if BROKEN_MSG[0]:
        raise RuntimeError('fake: sendMessage')
    MSGS.append((args, kw))


ext = ModuleType('CvPythonExtensions')
ext.CyGlobalContext = CyGlobalContext
ext.CyTranslator = CyTranslator


class GameOptionTypes(object):
    GAMEOPTION_NO_EVENTS = 77
    GAMEOPTION_MAP_MORE_RESOURCES = 78


ext.GameOptionTypes = GameOptionTypes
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
    """stands in for EventTriggeredData: the hooks read only ePlayer and eTrigger (the bench scenario also iTurn)"""
    def __init__(self, ePlayer, eTrigger=-1, iTurn=0):
        self.ePlayer = ePlayer
        self.eTrigger = eTrigger
        self.iTurn = iTurn


def loadModule(name, fname):
    src = readfile(fname)
    code = compile(src, fname, 'exec')
    mod = ModuleType(name)
    mod.__file__ = fname
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


# ------------------------------------------------------------------------------------------- the made-up tech tree
# old techs first, the new ones appended (as the module file is); TECH_HZ_ND is disabled; era = column // 5
def E(x):
    return x // 5


SPEC = [
    ('TECH_A0', 1, 1, '', '', False, E(1)),
    ('TECH_A1', 2, 1, 'TECH_A0', '', False, E(2)),
    ('TECH_A2', 4, 1, 'TECH_A1', 'TECH_HZ_N1', False, E(4)),                # a new tech added to an AND list
    ('TECH_A3', 6, 1, 'TECH_HZ_N2', '', False, E(6)),                       # its OR arrow replaced by a new tech
    ('TECH_A4', 8, 1, 'TECH_A3', 'TECH_HZ_N3', False, E(8)),
    ('TECH_A5', 10, 1, 'TECH_A4 TECH_HZ_N5', '', False, E(10)),             # an OR list with an old and a new entry
    ('TECH_A6', 12, 1, 'TECH_A5', 'TECH_HZ_ND', False, E(12)),              # needs a DISABLED new tech
    ('TECH_A7', 14, 1, 'TECH_A6', 'TECH_HZ_N6 TECH_HZ_N7', False, E(14)),
    ('TECH_B0', 1, 5, '', '', False, E(1)),
    ('TECH_B1', 2, 5, 'TECH_B0', 'TECH_HZ_N8', False, E(2)),
    ('TECH_DUMMY', 0, 0, '', '', True, 0),
    ('TECH_HZ_N1', 3, 1, 'TECH_A0', '', False, E(3)),
    ('TECH_HZ_N2', 5, 1, 'TECH_HZ_N2A', '', False, E(5)),                   # a chain of new techs through OR lists
    ('TECH_HZ_N2A', 5, 3, 'TECH_A2', '', False, E(5)),
    ('TECH_HZ_N3', 7, 1, 'TECH_A3', 'TECH_HZ_N4', False, E(7)),             # a chain of new techs through an AND list
    ('TECH_HZ_N4', 3, 5, 'TECH_A1', '', False, E(3)),
    ('TECH_HZ_N5', 9, 3, 'TECH_A4', '', False, E(9)),
    ('TECH_HZ_ND', 11, 1, 'TECH_A5', 'TECH_HZ_NX', True, E(11)),
    ('TECH_HZ_NX', 3, 7, 'TECH_A0', '', False, E(3)),                       # only the disabled tech requires it
    ('TECH_HZ_N6', 13, 3, 'TECH_A6', '', False, E(13)),
    ('TECH_HZ_N7', 13, 1, 'TECH_HZ_N6', 'TECH_HZ_N4', False, E(13)),        # left of N6 in the grid, but needs it
    ('TECH_HZ_N8', 2, 7, 'TECH_B0', '', False, E(2)),
    ('TECH_HZ_N9', 15, 1, 'TECH_A7', '', False, E(15)),                     # beyond everything owned
]
LATE = 'TECH_A0 TECH_A1 TECH_A2 TECH_A3 TECH_A4 TECH_A5 TECH_A6 TECH_A7'


def world(spec=SPEC):
    """player 0 human (team 0); 1 AI (team 1); 2 and 3 AI (both team 2); 4 AI on the human's team 0; 5 dead (team 3);
    6 an NPC beyond MAX_PC_PLAYERS (team 6)"""
    gc = GCtx(spec, 6)
    gc.addPlayer(0, human=True)
    gc.addPlayer(1)
    gc.addPlayer(2)
    gc.addPlayer(2)
    gc.addPlayer(0)
    gc.addPlayer(3, alive=False)
    gc.addPlayer(6, npc=True)
    return gc


def refGaps(gc, iPlayer):
    """The definition, written again as a plain fixpoint over ALL techs (independent of HzTapestry's graph tables)."""
    p = gc.players[iPlayer]
    owned = gc.teams[p.team].techs
    gaps = {}
    changed = True
    while changed:
        changed = False
        for s in range(len(gc.infos)):
            if s not in owned and s not in gaps:
                continue
            info = gc.infos[s]
            cands = []
            for j in info.ands:
                cands.append(j)
            if info.ors:
                bOwned = False
                for j in info.ors:
                    if j in owned:
                        bOwned = True
                if not bOwned:
                    for j in info.ors:
                        cands.append(j)
            for j in cands:
                if gc.infos[j].t.startswith('TECH_HZ_') and j not in owned and j not in gaps and p.canEver(j):
                    gaps[j] = 1
                    changed = True
    out = list(gaps.keys())
    out.sort()
    return out


def orderOk(gc, lOrder):
    """every prerequisite (OR or AND entry) that is itself in the list comes earlier"""
    pos = {}
    for k in range(len(lOrder)):
        pos[lOrder[k]] = k
    for i in lOrder:
        for j in gc.infos[i].ors + gc.infos[i].ands:
            if j in pos and pos[j] > pos[i]:
                return False
    return len(pos) == len(lOrder)


say('interpreter: Python %s' % sys.version.split()[0])
say('')
say('== 1. compile under this interpreter')
names = ['HzTapestry.py']
if PY24:
    names = names + ['CvRandomEventInterface.py', 'CvCivicsScreen.py', 'CvForeignAdvisor.py', 'DynamicCivNames.py',
                     'CvRandomEventInterface.orig.py', 'CvCivicsScreen.orig.py', 'CvForeignAdvisor.orig.py',
                     'DynamicCivNames.orig.py', 'CvRandomEventInterface.ay_tx.py', 'DynamicCivNames.live_tx.py']
    if exists('tapestry_probe.py'):
        names.append('tapestry_probe.py')
for nm in names:
    ok = True
    try:
        compile(readfile(nm), nm, 'exec')
    except:
        ok = False
        say('        %s: %s' % (nm, sys.exc_info()[1]))
    check(ok, 'compiles: %s' % nm)
if not PY24:
    say('  (the patched mod files use Python 2 syntax: compiled and executed only in the python24 run)')

CUR[0] = world()
T = loadModule('HzTapestry', 'HzTapestry.py')
ERR = Capture()
OUT = Capture()
sys.stderr = ERR
sys.stdout = OUT


def fresh(gc):
    CUR[0] = gc
    T.GC = gc
    T.resetCaches()
    del T._errors[:]
    del MSGS[:]
    del ERR.lines[:]
    del OUT.lines[:]
    CALLS.clear()
    BROKEN_TEXT[0] = False
    BROKEN_MSG[0] = False
    sys.modules['HzTapestry'] = T


def gapsOf(gc, iPlayer):
    """HzTapestry's gap list of a player's team (grant order), computed anew"""
    p = gc.players[iPlayer]
    return T._ordered(T._gaps(p, gc.teams[p.team]))


# ------------------------------------------------------------------------------------------------- 2. the gaps
say('')
say('== 2. the gap closure on the made-up tree (11 old techs, 12 new ones)')
gc = world()
fresh(gc)
g = T._graph()
check(g[0] == len(SPEC) and len(g[1]) == 12 and sorted(g[2].keys()) == g[3],
      'who requires whom: %d techs read, %d new, %d techs name a new one as a prerequisite' % (g[0], len(g[1]), len(g[2])))
nBuild = ncalls()
T._graph()
check(ncalls() == nBuild + 1, 'the table is built once per session (%d engine calls), then 1 call per use' % nBuild)

gc.own(1, '')
check(gapsOf(gc, 1) == [], 'a team that owns nothing: no gap')
gc.own(1, 'TECH_A0 TECH_A1')
check(gapsOf(gc, 1) == [], 'owns A0 A1 (nothing that needs a new tech): no gap')
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2')
check(gc.names(gapsOf(gc, 1)) == 'N1', 'owns A2, whose AND list names N1: one gap [N1]')
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2 TECH_A3 TECH_HZ_N1')
check(gc.names(gapsOf(gc, 1)) == 'N2A N2', 'owns A3, whose only OR entry is N2, which needs N2A: two gaps, the chain '
      'followed backwards [%s]' % gc.names(gapsOf(gc, 1)))
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2 TECH_A3')
check(gc.names(gapsOf(gc, 1)) == 'N1 N2A N2', 'the same without N1: three gaps [%s]' % gc.names(gapsOf(gc, 1)))
gc.own(1, LATE)
late = gapsOf(gc, 1)
check(gc.names(late) == 'N1 N4 N2A N2 N3 N6 N7', 'owns A0..A7: seven gaps [%s]' % gc.names(late))
check(orderOk(gc, late), 'grant order: every prerequisite that is itself a gap comes first (N2A before N2, N4 before '
      'N3, N6 and N4 before N7 although N7 stands left of N6 in the grid); otherwise tree order')
check(gc.idx['TECH_HZ_N5'] not in late, 'A5 lists "A4 or N5" and A4 is owned: N5 is NOT a gap (the OR list is satisfied)')
check(gc.idx['TECH_HZ_ND'] not in late and gc.idx['TECH_HZ_NX'] not in late,
      'the disabled new tech ND is never a gap, and NX, which only ND requires, is not reached through it')
check(gc.idx['TECH_HZ_N8'] not in late and gc.idx['TECH_HZ_N9'] not in late,
      'N8 (needed by a tech the team lacks) and N9 (needed by nothing owned) are not gaps')
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2 TECH_A3 TECH_A5')
check(gc.names(gapsOf(gc, 1)) == 'N1 N2A N2 N5', 'owns A5 but neither A4 nor N5 (no entry of the OR list): N5 is a gap '
      '[%s]' % gc.names(gapsOf(gc, 1)))
gc.own(1, LATE)
gc.players[1].forbidden[gc.idx['TECH_HZ_N7']] = 1
check(gc.names(gapsOf(gc, 1)) == 'N1 N4 N2A N2 N3 N6', 'a tech this player can never research (game option, '
      'civilization) is left out [%s]' % gc.names(gapsOf(gc, 1)))
gc.players[1].forbidden.clear()
allNew = ' '.join([row[0] for row in SPEC if row[0].startswith('TECH_HZ_') and not row[5]])
gc.own(1, LATE + ' ' + allNew)
check(gapsOf(gc, 1) == [], 'owns every old and every enabled new tech: no gap')
bad = [a for a in gc.players[1].asked if a[1] or a[2]]
check(len(gc.players[1].asked) > 0 and not bad, 'canResearch is always asked with bRightNow False and '
      'bSpecialRequirements False (= not owned and canEverResearch)')

# 400 random ownerships (old and new techs mixed), HzTapestry against the plain fixpoint
r = Rand(7)
nDiff = 0
nWithGaps = 0
nOrderBad = 0
for k in range(400):
    lOwn = []
    iDens = 1 + r.next(9)
    for row in SPEC:
        if not row[5] and r.next(10) < iDens:
            lOwn.append(row[0])
    gc.own(1, ' '.join(lOwn))
    mine = gapsOf(gc, 1)
    ref = refGaps(gc, 1)
    if sorted(mine) != ref:
        nDiff += 1
    if ref:
        nWithGaps += 1
    if not orderOk(gc, mine):
        nOrderBad += 1
check(nDiff == 0, '400 random ownerships: the same gap set as a plain fixpoint over all techs (%d of them have gaps)'
      % nWithGaps)
check(nOrderBad == 0, '400 random ownerships: the grant order always has prerequisites first')

# a tech set researched under the new rules never has a gap
nGapSteps = 0
nSteps = 0
for seed in range(40):
    r = Rand(100 + seed)
    gc.own(1, '')
    p = gc.players[1]
    while True:
        cands = []
        for i in range(len(gc.infos)):
            if p.canResearch(i, True, False):
                cands.append(i)
        if not cands:
            break
        i = cands[r.next(len(cands))]
        gc.teams[1].techs[i] = 1
        nSteps += 1
        if gapsOf(gc, 1):
            nGapSteps += 1
check(nGapSteps == 0 and nSteps > 400, '40 games researched by the new rules in random order (%d research steps): '
      'never a single gap - a game begun with round 7 is not asked' % nSteps)
check(T._errors == [], 'no exception logged in section 2')

# a prerequisite cycle among new techs (the tree validator forbids it): nothing hangs, everything is listed once
CYC = [('TECH_A0', 1, 1, '', '', False, 0), ('TECH_A1', 3, 1, 'TECH_A0', 'TECH_HZ_C1', False, 0),
       ('TECH_HZ_C1', 2, 1, 'TECH_HZ_C2', '', False, 0), ('TECH_HZ_C2', 2, 3, 'TECH_HZ_C1', '', False, 0),
       ('TECH_HZ_C3', 2, 5, 'TECH_A0', 'TECH_HZ_C3', False, 0)]
gc = world(CYC)
fresh(gc)
gc.own(1, 'TECH_A0 TECH_A1')
cyc = gapsOf(gc, 1)
check(gc.names(cyc) == 'C1 C2' and T._errors == [], 'a cycle among new prerequisites: both listed once, no hang, '
      'no exception [%s]' % gc.names(cyc))

# ------------------------------------------------------------------------------------------------- 3. the trigger
say('')
say('== 3. canOldBooks (trigger PythonCanDo) and canDefer (PythonCanDo of choice 2)')
gc = world()
fresh(gc)
for t in (0, 1, 2):
    gc.own(t, LATE)
check(T.canOldBooks((Data(0),)) is True, 'human player, seven gaps: True')
check(T.canOldBooks((Data(1),)) is False and T.canOldBooks((Data(2),)) is False and T.canOldBooks((Data(3),)) is False,
      'AI players with seven gaps while the human player, who has gaps too, has not made its choice: False - the '
      'humans first (the order of the offers, section 3b)')
gc.players[0].occurred = {6: Data(0)}       # the human has chosen (here: the second choice; its gaps stay)
check(T.canOldBooks((Data(1),)) is True, 'AI player, seven gaps, once the human has chosen: True')
check(T.canOldBooks((Data(2),)) is True and T.canOldBooks((Data(3),)) is True,
      'two AI players of one team: True for each (whoever is asked first decides)')
check(T.canOldBooks((Data(4),)) is False, 'an AI in a team with a human player: False - the human decides for the team')
gc.players[0].human = False
check(T.canOldBooks((Data(4),)) is True, 'the same AI once no member of its team is human (e.g. AI autoplay): True')
gc.players[0].human = True
check(T.canOldBooks((Data(5),)) is False, 'dead player: False')
check(T.canOldBooks((Data(6),)) is False, 'NPC player (index beyond MAX_PC_PLAYERS): False')
check(T.canOldBooks((Data(-1),)) is False and T.canOldBooks((Data(99),)) is False, 'player index -1 / 99: False')
gc.players[5].alive = True
gc.players[5].team = -1
check(T.canOldBooks((Data(5),)) is False, 'a player without a team (-1): False, and GC.getTeam(-1) is never called')
gc.players[5].alive = False
gc.players[5].team = 3
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2')
check(T.canOldBooks((Data(1),)) is False, 'one gap: False')
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2 TECH_A3 TECH_HZ_N1')
check(T.canOldBooks((Data(1),)) is False, 'two gaps: False')
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2 TECH_A3')
check(T.canOldBooks((Data(1),)) is True, 'three gaps: True')
gc.own(1, '')
check(T.canOldBooks((Data(1),)) is False, 'a team that owns nothing: False')
check(T.canDefer((5, Data(0))) is True, 'canDefer: human True')
check(T.canDefer((5, Data(1))) is False and T.canDefer((5, Data(4))) is False, 'canDefer: AI False (also the AI '
      'team mate of a human)')
check(T.canDefer((5, Data(-1))) is False and T.canDefer((5, Data(99))) is False, 'canDefer: no such player False')
check(T._errors == [], 'no exception logged in section 3')

# ---- 3b. the order of the offers (bench finding F1, 2026-11-14)
say('')
say('== 3b. the order of the offers: no AI player enters its books while a human player who has gaps has not chosen')


def lateWorld(teams=(0, 1, 2)):
    g = world()
    fresh(g)
    for t in teams:
        g.own(t, LATE)
    return g


def aiAnswers():
    return [T.canOldBooks((Data(i),)) for i in (1, 2, 3, 4)]


gc = lateWorld()
check(aiAnswers() == [False, False, False, False] and T.canOldBooks((Data(0),)) is True,
      'every team has seven gaps and the human seat has not chosen: the human is asked, no AI player is (players 1, 2 '
      'and 3 wait; player 4 is the human\'s team mate and is never asked)')
T.doOldBooks((5, Data(0)))
check(aiAnswers() == [True, True, True, False] and T.canOldBooks((Data(0),)) is False,
      'the human has entered its books (no gap left to offer): now the AI players are asked')
gc = lateWorld()
gc.players[0].occurred = {6: Data(0, -1, 100)}
check(aiAnswers() == [True, True, True, False], 'the human has declined (the second choice is on record, its seven '
      'gaps stay): the AI players are asked')
gc.players[0].occurred = {5: Data(0, -1, 100)}
check(aiAnswers() == [True, True, True, False], 'the first choice on record: the same - either choice is the answer')
gc.players[0].occurred = {}
check(aiAnswers() == [False, False, False, False], 'the record gone while that human still has its gaps (the engine '
      'shows a choice to Python for three game turns): an AI player that comes to ask only now waits again ...')
gc.own(0, LATE + ' TECH_HZ_N1 TECH_HZ_N4 TECH_HZ_N2A TECH_HZ_N2 TECH_HZ_N3')
check(len(gapsOf(gc, 0)) == 2 and aiAnswers() == [True, True, True, False], '... until the human has fewer than '
      'three gaps left (here two): asked')
gc = lateWorld((1, 2))
gc.own(0, 'TECH_A0 TECH_A1 TECH_A2 TECH_A3 TECH_HZ_N1')
check(len(gapsOf(gc, 0)) == 2 and T.canOldBooks((Data(0),)) is False and aiAnswers()[:3] == [True, True, True],
      'a human with two gaps is offered nothing and holds nobody back')
gc = lateWorld()
gc.players[1].human = True
check(T.canOldBooks((Data(0),)) is True and T.canOldBooks((Data(1),)) is True and T.canOldBooks((Data(2),)) is False
      and T.canOldBooks((Data(3),)) is False,
      'two human seats with gaps (teams 0 and 1): each is asked - a human does not wait for the other - and the AI '
      'players wait')
T.doOldBooks((5, Data(0)))
check(T.canOldBooks((Data(2),)) is False, 'the first human has entered, the second has not chosen: the AI players '
      'still wait')
gc.players[1].occurred = {6: Data(1, -1, 100)}
check(T.canOldBooks((Data(2),)) is True and T.canOldBooks((Data(3),)) is True, 'the second human has declined: now '
      'the AI players are asked (they waited for the last human answer)')
gc = lateWorld()
gc.players[4].human = True
r1 = T.canOldBooks((Data(1),))
T.doOldBooks((5, Data(4)))
check(r1 is False and T.canOldBooks((Data(1),)) is True and T.canOldBooks((Data(0),)) is False,
      'two human seats in one team: the AI players wait; one of the two enters the team\'s books - nothing is left to '
      'offer the other, and the AI players are asked')
gc = lateWorld()
gc.players[4].human = True
gc.players[4].occurred = {6: Data(4, -1, 100)}
check(T.canOldBooks((Data(1),)) is False and T.canOldBooks((Data(0),)) is True, 'one of the two has declined, the '
      'other is still to be asked: the AI players wait for it')
gc = lateWorld()
gc.players[0].human = False
check([T.canOldBooks((Data(i),)) for i in range(5)] == [True, True, True, True, True],
      'no human seat (AI autoplay holds it, or a game of AI players only): every seat with gaps is asked at once, the '
      'autoplayed seat like any AI player')
gc = lateWorld()
gc.players[0].alive = False
check(T.canOldBooks((Data(1),)) is True, 'a dead human player holds nobody back')
gc = lateWorld()
gc.game.network = True
r1 = aiAnswers()
gc.players[0].occurred = {6: Data(0, -1, 100)}
r2 = aiAnswers()
gc.game.network = False
check(r1 == [False, False, False, False] and r2 == [True, True, True, False], 'network game: the same answers, '
      'computed from the game state alone (who is human, the choice on record, the technologies of the teams)')
gc = lateWorld()
T.canOldBooks((Data(1),))
CALLS.clear()
T.canOldBooks((Data(1),))
nHeld = ncalls()
nTech = CALLS.get('Team.isHasTech', 0) + CALLS.get('Player.canResearch', 0)
gc.own(1, 'TECH_A0')
T.canOldBooks((Data(1),))
CALLS.clear()
T.canOldBooks((Data(1),))
check(nHeld <= 26 + 3 * gc.maxPC and nTech == 0 and ncalls() <= 14, 'cost: an AI player that waits looks at every '
      'player slot (%d engine calls a turn with %d slots, no technology read again); an AI player without gaps never '
      'looks (%d engine calls)' % (nHeld, gc.maxPC, ncalls()))
gc = lateWorld()
keep = T._hasAnswered
T._hasAnswered = None                   # stands for any failure inside the order test
r1 = T.canOldBooks((Data(1),))
T._hasAnswered = keep
check(r1 is False and T._errors == ['canOldBooks'] and T.canOldBooks((Data(0),)) is True, 'a failure inside the order '
      'test: the AI player is not asked (the safe default, logged once); the human is asked as ever')
gc = lateWorld()
del gc.colors['EVENT_HZ_OLD_BOOKS_1']
del gc.colors['EVENT_HZ_OLD_BOOKS_2']
check(T.canOldBooks((Data(1),)) is False and T.canOldBooks((Data(0),)) is True and T._errors == [],
      'the two events not in the XML: no choice can be on record, so the AI players wait while a human has gaps; no '
      'exception')
check(T._errors == [], 'no exception logged at the end of section 3b')

NONEW = [row for row in SPEC if not row[0].startswith('TECH_HZ_')]
NONEW = [(row[0], row[1], row[2], '', '', row[5], row[6]) for row in NONEW]
gc = world(NONEW)
fresh(gc)
gc.own(1, 'TECH_A0 TECH_A1 TECH_A2')
CALLS.clear()
r1 = T.canOldBooks((Data(1),))
n1 = ncalls()
CALLS.clear()
r2 = T.canOldBooks((Data(1),))
check(r1 is False and r2 is False and CALLS.get('Team.isHasTech', 0) == 0 and T._errors == [],
      'no TECH_HZ_ tech in the XML (module not loaded): False, the team is never asked (%d engine calls the first '
      'time, %d afterwards)' % (n1, ncalls()))

# ------------------------------------------------------------------------------------------------- 4. the grant
say('')
say('== 4. doOldBooks (PythonCallback of choice 1)')
gc = world()
fresh(gc)
for t in (0, 1, 2):
    gc.own(t, LATE)
exp = gapsOf(gc, 2)
score0 = gc.players[2].score
ret = T.doOldBooks((5, Data(2)))
calls = gc.teams[2].calls
check(ret is None and [x[0] for x in calls] == exp, 'AI player 2: setHasTech once for each of the 7 gaps, in grant '
      'order [%s]' % gc.names([x[0] for x in calls]))
check(len([x for x in calls if x[1:] == (True, 2, False, False)]) == len(calls) == 7,
      'every call is setHasTech(tech, True, player 2, bFirst False, bAnnounce False)')
check(gapsOf(gc, 2) == [] and gc.players[2].score > score0, 'afterwards the team has no gap')
check(T.canOldBooks((Data(3),)) is False, 'the other member of that team is asked next: no gap, False (granted once)')
check(MSGS == [], 'an AI team: no message to anybody')
check(len(T.grantLog) == 1 and T.grantLog[0][:4] == (100, 2, 2, 7)
      and len([l for l in OUT.lines if 'player 2 (team 2): 7 of 7' in l]) == 1,
      'grantLog and one line for PythonDbg.log: turn 100, player 2, team 2, 7 technologies')
nBefore = len(gc.teams[2].calls)
T.doOldBooks((5, Data(3)))
check(len(gc.teams[2].calls) == nBefore and T.grantLog[-1][:4] == (100, 3, 2, 0),
      'the callback for a player whose team has no gap grants nothing (0 logged)')
T.doOldBooks((5, Data(0)))
check(len(gc.teams[0].calls) == 7 and gapsOf(gc, 0) == [], 'human player 0: 7 technologies entered')
check(len(MSGS) == 1 and MSGS[0][0][0] == UNICODE("TXT_KEY_HZ_TAPESTRY_OLD_BOOKS_DONE|(7,)") and MSGS[0][0][1] == 0
      and MSGS[0][1] == {'eColor': 7, 'bForce': False},
      'one line to the human player: %s (tech colour, not forced)' % (MSGS and MSGS[0][0][0],))
check(T.canOldBooks((Data(0),)) is False and T.canOldBooks((Data(4),)) is False, 'afterwards neither the human nor '
      'its AI team mate is asked again by Python (the DLL also marks the trigger fired)')
check(len(gc.teams[1].calls) == 0 and gapsOf(gc, 1) == exp, 'the third team is untouched')
check(T._errors == [], 'no exception logged so far in section 4')

gc = world()
fresh(gc)
gc.own(1, LATE)
gc.teams[1].failOn[gc.idx['TECH_HZ_N3']] = 1
T.doOldBooks((5, Data(1)))
left = gapsOf(gc, 1)
check(len(gc.teams[1].calls) == 7 and gc.names(left) == 'N3', 'setHasTech fails for one technology: the other six are '
      'still granted, the failed one stays a gap')
check(T._errors == ['doOldBooks: setHasTech'] and T.grantLog[-1][3] == 6, 'the failure is logged once; 6 counted')
gc.own(1, LATE)
gc.teams[1].calls = []
gc.teams[1].failOn = {}
for k in gc.idx.keys():
    if k.startswith('TECH_HZ_'):
        gc.teams[1].failOn[gc.idx[k]] = 1
T.doOldBooks((5, Data(1)))
check(len(gc.teams[1].calls) == 7 and T._errors == ['doOldBooks: setHasTech'] and T.grantLog[-1][3] == 0,
      'setHasTech fails for all seven: each tried once, nothing granted, still logged only once, nothing raised')

gc = world()
fresh(gc)
gc.own(0, LATE)
gc.own(1, LATE)
gc.players[4].human = True          # two humans in team 0
T.doOldBooks((5, Data(4)))
check(sorted([m[0][1] for m in MSGS]) == [0, 4], 'two human players in the team: both get the line')
del MSGS[:]
gc.game.active = 1
T.doOldBooks((5, Data(1)))
check([m[0][1] for m in MSGS] == [1], 'the active player on AI autoplay (not human) gets the line for its own choice')
gc.players[0].human = True
check(T._errors == [], 'no exception logged in the message tests')

# -------------------------------------------------------------------------------------------------- 5. the memory
say('')
say('== 5. the per-player memory (engine calls)')
gc = world()
fresh(gc)
for t in (0, 1, 2):
    gc.own(t, LATE)
gc.players[0].occurred = {6: Data(0, -1, 100)}      # the human has chosen: the AI players are not held back
CALLS.clear()
T.canOldBooks((Data(1),))
nFirst = ncalls()
nHas1 = CALLS.get('Team.isHasTech', 0)
CALLS.clear()
T.canOldBooks((Data(2),))
nSecondPlayer = ncalls()
nHas2 = CALLS.get('Team.isHasTech', 0)
CALLS.clear()
T.canOldBooks((Data(1),))
nAgain = ncalls()
check(CALLS.get('Team.isHasTech', 0) == 0 and CALLS.get('Player.canResearch', 0) == 0 and CALLS.get('GC.getTechInfo', 0) == 0
      and nAgain <= 14 + 3 * gc.maxPC, 'asked again in the same turn: no tech is looked at (%d engine calls: 13 for '
      'the AI player\'s own gaps, the rest for the look at the %d player slots - is a human still to be asked?)'
      % (nAgain, gc.maxPC))
say('        first question of the session (builds the table, %d techs): %d engine calls, %d of them isHasTech'
    % (len(gc.infos), nFirst, nHas1))
say('        first question for another player: %d engine calls, %d of them isHasTech' % (nSecondPlayer, nHas2))
gc.game.turn += 1
CALLS.clear()
T.canOldBooks((Data(1),))
check(CALLS.get('Team.isHasTech', 0) == 0 and ncalls() == nAgain, 'the next turn, nothing researched: remembered '
      '(%d engine calls)' % ncalls())
gc.teams[1].setHasTech(gc.idx['TECH_B0'], True, 1, False, False)
CALLS.clear()
r1 = T.canOldBooks((Data(1),))
check(CALLS.get('Team.isHasTech', 0) > 0 and r1 is True, 'the team has acquired a technology (tech score changed): '
      'computed again (%d engine calls)' % ncalls())
gc.teams[1].setHasTech(gc.idx['TECH_B1'], True, 1, False, False)
check(gc.names(T._teamGaps(1, gc.players[1], 1, False)) == 'N8 N1 N4 N2A N2 N3 N6 N7', 'and the answer follows the '
      'new state (B1 acquired without N8: N8 is now a gap too)')
gc.game.turn -= 5
CALLS.clear()
T.canOldBooks((Data(1),))
check(CALLS.get('Team.isHasTech', 0) > 0, 'the game turn runs backwards (another game loaded): computed again')
gc.game.network = True
CALLS.clear()
T.canOldBooks((Data(1),))
n1 = CALLS.get('Team.isHasTech', 0)
T.canOldBooks((Data(1),))
check(n1 > 0 and CALLS.get('Team.isHasTech', 0) == 2 * n1, 'network game: computed from the game state every time, '
      'the memory is not used')
gc.game.network = False
T.canOldBooks((Data(1),))
keepScore = gc.players[1].score
gc.players[1].team = 5
gc.own(5, 'TECH_A0')
gc.players[1].score = keepScore
check(T.canOldBooks((Data(1),)) is False, 'the player now belongs to another team (same tech score by chance): '
      'computed again for that team')
gc.players[1].team = 1
# the grant never trusts the memory
gc.own(1, LATE)
T.canOldBooks((Data(1),))
keep = gc.players[1].score
gc.teams[1].techs[gc.idx['TECH_HZ_N1']] = 1        # a change the tech score does not show (cannot happen in the game)
gc.teams[1].calls = []
T.doOldBooks((5, Data(1)))
check(gc.names([x[0] for x in gc.teams[1].calls]) == 'N4 N2A N2 N3 N6 N7', 'the grant computes the gaps anew: a '
      'technology owned in the meantime is not granted again')
check(T._errors == [], 'no exception logged in section 5')

# ------------------------------------------------------------------------------------------------ 6. the help text
say('')
say('== 6. getOldBooksHelp (PythonHelp of both choices)')
gc = world()
fresh(gc)
gc.own(0, LATE)
h = T.getOldBooksHelp((5, Data(0)))
want = UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP|(7,)\nName of HZ_N1, Name of HZ_N4, Name of HZ_N2A, Name of HZ_N2, '
               'Name of HZ_N3, Name of HZ_N6, Name of HZ_N7.\nTXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME|()')
check(isinstance(h, UNICODE) and h == want, 'choice 1, seven gaps: the count, then all seven names in grant order, then '
      'the sentence on time (up to a minute in a very large empire)')
say('        ' + h.replace('\n', ' / '))
h2 = T.getOldBooksHelp((6, Data(0)))
check(isinstance(h2, UNICODE) and h2 == UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP|()'), 'choice 2 (the event id tells '
      'the hook which choice it is): the one sentence on what a player who declines gets later')
check(T.getOldBooksHelp((99, Data(0))) == want and T.getOldBooksHelp((None, Data(0))) == want
      and T.getOldBooksHelp((-1, Data(0))) == want, 'any other event id, or none: the help of choice 1')
check(T.getOldBooksHelp((6, Data(6))) == UNICODE('') and T.getOldBooksHelp((6, Data(-1))) == UNICODE(''),
      'choice 2 for a player that cannot be asked: empty text')
BIG = [('TECH_A0', 1, 1, '', '', False, 0)]
sAnd = []
for k in range(20):
    BIG.append(('TECH_OLD%02d' % k, 3, 1 + 2 * (k % 10), 'TECH_A0', 'TECH_HZ_M%02d' % k, False, 0))
for k in range(20):
    BIG.append(('TECH_HZ_M%02d' % k, 2, 1 + 2 * (k % 10), 'TECH_A0', '', False, 0))
gc = world(BIG)
fresh(gc)
gc.own(0, ' '.join([row[0] for row in BIG if not row[0].startswith('TECH_HZ_')]))
h = T.getOldBooksHelp((5, Data(0)))
lines = h.split('\n')
check(len(lines) == 3 and lines[0] == UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP|(20,)')
      and lines[1].count(', ') == 11 and lines[1].endswith(UNICODE(' TXT_KEY_HZ_TAPESTRY_AND_MORE|(8,).'))
      and lines[2] == UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME|()'),
      'twenty gaps: the count 20, the first 12 names, then "and 8 more", then the sentence on time')
say('        ' + h.replace('\n', ' / '))
check(T.getOldBooksHelp((5, Data(6))) == UNICODE('') and T.getOldBooksHelp((5, Data(-1))) == UNICODE(''),
      'help for a player that cannot be asked: empty text')
gc.own(0, '')
h = T.getOldBooksHelp((5, Data(0)))
check(h == UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP|(0,)'), 'no gap (cannot happen in the popup): the count 0, no names')
check(T._errors == [], 'no exception logged in section 6')

# -------------------------------------------------------------------------------------------- 7. exception paths
say('')
say('== 7. nothing escapes a hook: safe default, each failure logged once')
gc = world()
fresh(gc)
gc.own(0, LATE)
gc.broken = True
res = (T.canOldBooks((Data(0),)), T.canDefer((5, Data(0))), T.doOldBooks((5, Data(0))), T.getOldBooksHelp((5, Data(0))))
res2 = (T.canOldBooks((Data(0),)), T.canDefer((5, Data(0))), T.doOldBooks((5, Data(0))), T.getOldBooksHelp((5, Data(0))))
check(res == (False, False, None, UNICODE('')) and res2 == res, 'engine failure in every call: False, False, None, u""')
check(T._errors == ['canOldBooks', 'canDefer', 'doOldBooks', 'getOldBooksHelp']
      and len([l for l in ERR.lines if l.startswith('HzTapestry: ')]) == 4,
      'called twice each, logged once each: %s' % (T._errors,))
gc.broken = False
fresh(gc)
bad = [None, (), (None,), (5,), ('x', 'y'), (Data(None),), (5, Data('zero')), (object(),), 7]
ok = True
for a in bad:
    if T.canOldBooks(a) is not False or T.canDefer(a) is not False or T.doOldBooks(a) is not None \
            or T.getOldBooksHelp(a) != UNICODE(''):
        ok = False
check(ok and len(T._errors) == 4, 'nine kinds of wrong argsList (None, empty, wrong types): the safe default every time')
fresh(gc)
gc.own(0, LATE)
BROKEN_TEXT[0] = True
h = T.getOldBooksHelp((5, Data(0)))
T.doOldBooks((5, Data(0)))
check(h == UNICODE('') and gapsOf(gc, 0) == [] and T._errors == ['getOldBooksHelp', 'doOldBooks: report'],
      'the translator fails: empty help; the grant is still made, only the message is lost (logged)')
fresh(gc)
gc.own(0, LATE)
BROKEN_MSG[0] = True
T.doOldBooks((5, Data(0)))
check(gapsOf(gc, 0) == [] and T._errors == ['doOldBooks: report'], 'CvUtil.sendMessage fails: the grant is still made')
fresh(gc)
gc.own(1, LATE)
keep = T._ordered
T._ordered = None                       # stands for any internal error
r1 = T.canOldBooks((Data(1),))
T.doOldBooks((5, Data(1)))
T._ordered = keep
check(r1 is False and len(gc.teams[1].calls) == 0 and T._errors == ['canOldBooks', 'doOldBooks'],
      'an internal error: not possible / nothing granted, logged')
fresh(gc)
gc.own(1, LATE)
check(T.canOldBooks((Data(1),)) is True, 'and the module works again afterwards')
gr = T.gapReport()
check([(x[0], x[1], x[2], len(x[3])) for x in gr] == [(0, 0, True, 0), (1, 1, False, 7), (2, 2, False, 0), (3, 2, False, 0),
                                                     (4, 0, False, 0)] and gr[1][3][0] == 'TECH_HZ_N1',
      'gapReport (bench helper): every living non-NPC player with its team, human flag and gap Types')

# ------------------------------------------------------------------- 8. the wrappers in CvRandomEventInterface.py
say('')
say('== 8. the wrappers (block as inserted into CvRandomEventInterface.py)')
gc = world()
fresh(gc)
for t in (0, 1, 2):
    gc.own(t, LATE)
gc.players[0].occurred = {6: Data(0, -1, 100)}      # the human has chosen: the AI players are not held back
ns = {}
exec(compile(readfile('block_rei.txt'), 'block_rei', 'exec'), ns)
W = [ns.get('hzTapestryCanOldBooks'), ns.get('hzTapestryCanDefer'), ns.get('hzTapestryDoOldBooks'),
     ns.get('hzTapestryOldBooksHelp')]
check(None not in W, 'the block defines hzTapestryCanOldBooks, hzTapestryCanDefer, hzTapestryDoOldBooks, hzTapestryOldBooksHelp')
check(W[0]((Data(1),)) is True and W[0]((Data(4),)) is False and W[1]((5, Data(0))) is True and W[1]((5, Data(1))) is False,
      'hzTapestryCanOldBooks / hzTapestryCanDefer answer as HzTapestry does')
check(W[3]((5, Data(1))).startswith(UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP|(7,)'))
      and W[3]((6, Data(0))) == UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP|()'),
      'hzTapestryOldBooksHelp: the help text of choice 1 and, for the event of choice 2, the help text of choice 2')
check(W[2]((5, Data(1))) is None and len(gc.teams[1].calls) == 7, 'hzTapestryDoOldBooks: 7 technologies granted')
sys.modules['HzTapestry'] = None            # "import HzTapestry" raises ImportError
check((W[0]((Data(2),)), W[1]((5, Data(0))), W[2]((5, Data(2))), W[3]((5, Data(2)))) == (False, False, None, UNICODE(''))
      and len(gc.teams[2].calls) == 0, 'HzTapestry not importable: False, False, nothing granted, u""')
boom = ModuleType('HzTapestry')             # a module whose functions are missing or raise


def _raise(argsList):
    raise RuntimeError('fake: HzTapestry')


boom.canOldBooks = _raise
boom.doOldBooks = _raise
sys.modules['HzTapestry'] = boom
check((W[0]((Data(2),)), W[1]((5, Data(0))), W[2]((5, Data(2))), W[3]((5, Data(2)))) == (False, False, None, UNICODE('')),
      'HzTapestry raising, or lacking a function: nothing leaves the wrappers (False, False, None, u"")')
sys.modules['HzTapestry'] = T
if PY24:
    for fname, what in (('CvRandomEventInterface.py', 'the mod\'s file + TX'),
                        ('CvRandomEventInterface.ay_tx.py', 'the mod\'s file + AY + TX')):
        gc = world()
        fresh(gc)
        for t in (0, 1, 2):
            gc.own(t, LATE)
        gc.players[0].occurred = {6: Data(0, -1, 100)}
        REI = loadModule('CvRandomEventInterface', fname)
        ok = (REI.hzTapestryCanOldBooks((Data(1),)) is True and REI.hzTapestryCanDefer((5, Data(1))) is False
              and REI.hzTapestryOldBooksHelp((5, Data(1))).startswith(UNICODE('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP|(7,)'))
              and REI.hzTapestryDoOldBooks((5, Data(1))) is None and len(gc.teams[1].calls) == 7)
        check(ok, '%s, loaded whole: the four functions are module-level and work' % what)
        if fname.endswith('ay_tx.py'):
            check(hasattr(REI, 'hzAtlasStoryTurn') and hasattr(REI, 'hzAtlasCanDoSurvey'),
                  'the Atlas wrappers of round 6 are still there beside them')
    REI0 = loadModule('CvRandomEventInterfaceOrig', 'CvRandomEventInterface.orig.py')
    check(not hasattr(REI0, 'hzTapestryCanOldBooks'), 'the original file has no such function')
check(T._errors == [], 'no exception logged in section 8')

# --------------------------------------------------------------------------------- 9. the civics screen: display
say('')
say('== 9. the civics screen: order of display (sortCivicLists, CivicDisplay, the inserted block)')
gc = world()
fresh(gc)
ix = gc.idx
# (name, tech): index order = file order; module civics come last whatever their tech
rows = [[('Tribal', None), ('Monarchy', 'TECH_A2'), ('Republic', 'TECH_A4'), ('Late', 'TECH_A7'), ('HzEarly', 'TECH_A1'),
         ('HzMid', 'TECH_A4'), ('HzNone', None)],
        [('Barter', None), ('Coins', 'TECH_A3'), ('Paper', 'TECH_A3'), ('HzSame', 'TECH_A3'), ('HzFirst', 'TECH_A0')],
        []]
lists = []
iCivic = 0
for row in rows:
    l = []
    for nm, tech in row:
        iTech = -1
        if tech is not None:
            iTech = ix[tech]
        l.append((CivicInfo(iCivic, nm, iTech), iCivic))
        iCivic += 1
    lists.append(l)
before = [[e[1] for e in l] for l in lists]
out = T.sortCivicLists(lists)
got = [[e[0].n for e in l] for l in out]
check(got == [['Tribal', 'HzNone', 'HzEarly', 'Monarchy', 'Republic', 'HzMid', 'Late'],
              ['Barter', 'HzFirst', 'Coins', 'Paper', 'HzSame'], []],
      'tech-less civics first, then by the grid column of the technology, ties in index order: %s' % (got,))
ok = True
for k in range(len(lists)):
    if len(out[k]) != len(lists[k]):
        ok = False
    for e in out[k]:
        if len([x for x in lists[k] if x is e]) != 1 or e[0].id != e[1]:
            ok = False
check(ok, 'every entry is the very same (info, id) tuple as before: each id travels with its civic, none lost or doubled')
check([[e[1] for e in l] for l in lists] == before and out is not lists and out[0] is not lists[0],
      'CivicData\'s own lists are untouched (still index order): a copy is sorted')
mod = ModuleType('CivicData')
mod.civicLists = lists
mod.initCivicData = 'the module function'
D = T.CivicDisplay(mod)
a = D.civicLists
CALLS.clear()
b = D.civicLists
check([[e[0].n for e in l] for l in a] == got and a is b and ncalls() == 0,
      'CivicDisplay.civicLists: the sorted copy; a second read returns the same object without any engine call')
check(D.initCivicData == 'the module function', 'every other attribute comes from the module itself')
ok = False
try:
    D.noSuchName
except AttributeError:
    ok = True
check(ok, 'a name the module does not have: AttributeError, as from the module')
lists2 = [list(lists[1]), list(lists[0])]
mod.civicLists = lists2                    # CivicData.initCivicData() builds a new list
c2 = D.civicLists
check([[e[0].n for e in l] for l in c2] == [got[1], got[0]], 'after CivicData.initCivicData() built its lists anew: '
      'sorted anew')
lists[0][1][0].bad = True
mod.civicLists = [list(lists[0])]
c3 = D.civicLists
check(c3 is mod.civicLists and T._errors == ['CivicDisplay'], 'the sort fails: the module\'s own list (index order) is '
      'used, logged once')
lists[0][1][0].bad = False
fresh(gc)
# the inserted block, executed as it stands in CvCivicsScreen.py
mod.civicLists = lists
sys.modules['CivicData'] = mod
ns = {}
exec(compile('import CivicData\n' + readfile('block_civics.txt'), 'block_civics', 'exec'), ns)
check(isinstance(ns['CivicData'], T.CivicDisplay) and [[e[0].n for e in l] for l in ns['CivicData'].civicLists] == got
      and sys.modules['CivicData'] is mod and mod.civicLists is lists,
      'the block in CvCivicsScreen.py: its name CivicData is the stand-in; the module in sys.modules is untouched')
# what the screen does with the lists (CvCivicsScreen.py 220-251, 292-317, 328-337, 344-370), replayed on both orders
for label, src in (('index order (unpatched)', lists), ('display order (patched)', ns['CivicData'].civicLists)):
    coords = []
    widgets = {}
    x = 0
    iOpt = 0
    for civics in src:
        coords.append([])
        for civicX, iCivicX in civics:
            widgets['WID|CIVIC%d' % iCivicX] = (iOpt, len(coords[iOpt]), civicX.n)
            coords[iOpt].append(x)
            x += 10
        iOpt += 1
    okAll = True
    for nm in widgets.keys():
        iClicked = int(nm[len('WID|CIVIC'):])              # the screen reads the civic id from the widget name
        found = None
        iOpt = 0
        for civics in src:
            iCount = 0
            for _, iCivicX in civics:
                if iCivicX == iClicked:
                    found = (iOpt, iCount)
                iCount += 1
            iOpt += 1
        if found != widgets[nm][:2] or src[found[0]][found[1]][0].n != widgets[nm][2] \
                or src[found[0]][found[1]][0].id != iClicked:
            okAll = False
    check(okAll, 'replay of the screen in %s: every clicked widget leads to its own civic, category and highlight '
          'position (%d widgets)' % (label, len(widgets)))
sys.modules['HzTapestry'] = None
ns = {}
exec(compile('import CivicData\n' + readfile('block_civics.txt'), 'block_civics', 'exec'), ns)
check(ns['CivicData'] is mod, 'HzTapestry not importable: the block steps aside, the screen reads CivicData as before')
sys.modules['HzTapestry'] = T
del sys.modules['CivicData']
check(T._errors == [], 'no exception logged in the block tests')

# ------------------------------------------------------------------------------ 10. the Foreign Advisor's header
say('')
say('== 10. the Foreign Advisor, Info tab: column titles (civicColumns, the inserted block)')
gc = world()
fresh(gc)
OPT = ['GOVERNMENT', 'RULE', 'POWER', 'MILITARY', 'RELIGION', 'SOCIETY', 'ECONOMY', 'WELFARE', 'CURRENCY', 'WORKFORCE',
       'EDUCATION', 'LANGUAGE', 'IMMIGRATION', 'AGRICULTURE', 'GARBAGE']
for o in OPT:
    gc.options.append(CivicOptionInfo('CIVICOPTION_' + o, o.capitalize()))


def header(dx):
    # CvForeignAdvisor.py 926-945, with the fake translator
    TR = CyTranslator()
    cols = [[dx + 16, 'faith'], [dx, 'trade'], [dx + 16, TR.getText('TXT_KEY_CIVICOPTION_ABBR_GOVERNMENT', ())]]
    for o in OPT[1:]:
        cols.append([dx, TR.getText('TXT_KEY_CIVICOPTION_ABBR_' + o, ())])
    cols.append([dx * 2, TR.getText('TXT_KEY_PEDIA_FAV_CIVIC', ())])
    return tuple(cols)


src = ('def run(aColTuple, dx, iCivicOptions, GC):\n'
       '\tif 1:\n'
       '\t\tw = 20*dx + 32\n' + readfile('block_foreign.txt') +
       '\t\treturn aColTuple, w\n')
ns = {}
exec(compile(src, 'block_foreign', 'exec'), ns)
run = ns['run']
ok = True
for dx in (72, 64, 56):
    h0 = header(dx)
    a, w = run(h0, dx, 15, gc)
    if not (a is h0 and w == 20 * dx + 32):
        ok = False
check(ok, 'fifteen categories (dx 72 / 64 / 56): the very same tuple and width as before the patch')
gc.options.append(CivicOptionInfo('CIVICOPTION_HZ_JUSTICE', 'Justice'))
gc.options.append(CivicOptionInfo('CIVICOPTION_HZ_FOREIGN', 'Foreign Policy'))
ABBR['TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE'] = 'Just.'
dx = 72
h0 = header(dx)
a, w = run(h0, dx, 17, gc)
check(len(a) == 20 and list(a[:17]) == list(h0[:17]) and a[17] == [dx, UNICODE('Just.')] and a[18] == [dx, UNICODE('Fore')]
      and a[19] == h0[17] and w == 22 * dx + 32,
      'seventeen categories: the fifteen titles as before, then "Just." (TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE) and '
      '"Fore" (no such key: first four letters of "Foreign Policy"), the favourite civic last; row width 22*dx + 32')
# the favourite-civic title must stand over the favourite-civic icon (row loop of drawInfo, 1024-1045)
x0 = 0
for iOff0, szTxt in a:
    x0 += iOff0
xIcon = 4 + dx + 28 + 3 * dx // 2
for iCat in range(17):
    xIcon += dx
xIcon += dx
check(x0 == xIcon + dx // 2 and x0 + dx == w, 'geometry: the last title is centred on the favourite-civic icon '
      '(x %d) and the row ends one column later (%d), as with fifteen' % (x0, w))
ABBR['TXT_KEY_CIVICOPTION_ABBR_HZ_FOREIGN'] = 'For.'
a, w = run(h0, dx, 17, gc)
check(a[18] == [dx, UNICODE('For.')], 'with both keys defined: "Just." and "For."')
a, w = run(h0[:-1], dx, 17, gc)
check(a == h0[:-1] and w == 20 * dx + 32 and T._errors == [], 'a header tuple that is not the one of the mod (other '
      'length): left alone')
gc.options[16] = None
a, w = run(h0, dx, 17, gc)
check(a is h0 and w == 20 * dx + 32 and T._errors == ['civicColumns'], 'a failure inside: header and width as before, '
      'logged once')
sys.modules['HzTapestry'] = None
a, w = run(h0, dx, 17, gc)
check(a is h0 and w == 20 * dx + 32, 'HzTapestry not importable: the block steps aside')
sys.modules['HzTapestry'] = T
ABBR.clear()

# ------------------------------------------------------------------------------------- 11. DynamicCivNames' loop
say('')
say('== 11. DynamicCivNames: the stored civic list and the number of categories (the inserted block)')
src = ('def run(prevCivics, n, cur):\n'
       '\tif 1:\n'
       '\t\tif 1:\n'
       '\t\t\tif not prevCivics == None:\n'
       '\t\t\t\tfor i in xrange(n):\n' + readfile('block_names.txt') +
       '\t\t\t\t\tif not prevCivics[i] == cur[i]:\n'
       '\t\t\t\t\t\treturn "changed"\n'
       '\treturn "same"\n')
src0 = src.replace(readfile('block_names.txt'), '')
ns = {'xrange': xrange}
exec(compile(src, 'block_names', 'exec'), ns)
ns0 = {'xrange': xrange}
exec(compile(src0, 'block_names_orig', 'exec'), ns0)
cur15 = list(range(15))
cur17 = list(range(17))
ok = False
try:
    ns0['run'](cur15, 17, cur17)
except IndexError:
    ok = True
check(ok, 'unpatched: a stored list of 15 civics and 17 categories raises IndexError (the trap)')
check(ns['run'](cur15, 17, cur17) == 'same', 'patched: 15 stored, 17 categories, nothing changed: "same", no error')
chg = list(cur15)
chg[14] = 99
check(ns['run'](chg, 17, cur17) == 'changed' and ns['run'](chg, 15, cur15) == 'changed',
      'patched: a changed civic among the stored ones is still seen (15 or 17 categories)')
ok = True
for n in (0, 1, 15):
    for k in range(n + 1):
        a = list(range(n))
        if k < n:
            a[k] = -5
        if ns['run'](a, n, list(range(n))) != ns0['run'](a, n, list(range(n))):
            ok = False
check(ok, 'same number stored as categories: patched and unpatched loop agree in every case tried')
check(ns['run'](list(range(17)), 15, cur15) == 'same' and ns['run'](None, 17, cur17) == 'same',
      'more stored than categories, or nothing stored: as before')

# --------------------------------------------------------------------------------------- 12. the woven tree (plan)
say('')
if exists('plan_graph.txt'):
    say('== 12. the weave plan as it stands today (TECH_PLAN_R7.tsv on the live tree; numbers are informative)')
    rowsP = [l.split('\t') for l in readfile('plan_graph.txt').split('\n') if l.strip()]
    # type, x, y, disabled, era, or (woven), and (woven), or (before round 7), and (before round 7)
    specNew = []
    specOld = []
    for cols in rowsP:
        specNew.append((cols[0], int(cols[1]), int(cols[2]), cols[5], cols[6], cols[3] == '1', int(cols[4])))
        if not cols[0].startswith('TECH_HZ_'):
            specOld.append((cols[0], int(cols[1]), int(cols[2]), cols[7], cols[8], cols[3] == '1', int(cols[4])))
    gc = GCtx(specNew, 2)
    gc.addPlayer(0, human=True)
    gc.addPlayer(1)
    fresh(gc)
    nNew = len([s for s in specNew if s[0].startswith('TECH_HZ_')])
    nOld = len(specNew) - nNew
    allOld = ' '.join([s[0] for s in specNew if not s[0].startswith('TECH_HZ_') and not s[5]])
    gc.own(0, allOld)
    CALLS.clear()
    t0 = clock()
    r1 = T.canOldBooks((Data(0),))
    nCalls = ncalls()
    lg = T._teamGaps(0, gc.players[0], 0, False)
    say('        %d old techs (%d enabled), %d new techs in the plan' % (nOld, len(allOld.split()), nNew))
    check(r1 is True and sorted(lg) == refGaps(gc, 0) and orderOk(gc, lg),
          'a team that owns every enabled old tech and no new one: %d gaps = the plain fixpoint; grant order has '
          'prerequisites first' % len(lg))
    say('        first question of a session on this tree: %d engine calls; %s' % (nCalls, took(t0)))
    CALLS.clear()
    T.canOldBooks((Data(0),))
    say('        every later turn: %d engine calls per player' % ncalls())
    notGap = [s[0] for s in specNew if s[0].startswith('TECH_HZ_') and gc.idx[s[0]] not in lg]
    say('        new techs that are no gap for that team (nothing it owns needs them): %d %s' % (len(notGap), ' '.join(notGap[:8])))
    t0 = clock()
    T.doOldBooks((5, Data(0)))
    check(len(gc.teams[0].calls) == len(lg) and gapsOf(gc, 0) == [], 'the grant: %d setHasTech calls, no gap left' % len(lg))
    say('        the grant in this host: %s' % took(t0))
    leads = {}
    for j in range(len(gc.infos)):
        for i in gc.infos[j].ors + gc.infos[j].ands:
            leads.setdefault(i, []).append(j)
    # games researched by the NEW rules: never a gap
    nGapSteps = 0
    nSteps = 0
    for seed in range(3):
        r = Rand(500 + seed)
        gc.own(1, '')
        p = gc.players[1]
        owned = gc.teams[1].techs
        cands = {}
        for i in range(len(gc.infos)):
            if p.canResearch(i, True, False):
                cands[i] = 1
        while cands:
            keys = list(cands.keys())
            keys.sort()
            i = keys[r.next(len(keys))]
            del cands[i]
            owned[i] = 1
            nSteps += 1
            for j in leads.get(i, ()):              # what the new tech opens
                if j not in owned and j not in cands and p.canResearch(j, True, False):
                    cands[j] = 1
            if nSteps % 40 == 0 or not cands:
                if gapsOf(gc, 1):
                    nGapSteps += 1
    check(nGapSteps == 0 and nSteps > 0, '3 whole games researched by the woven rules in random order (%d steps, '
          'looked at every 40th): never a gap' % nSteps)
    # games researched by the OLD rules up to some point, then round 7 arrives
    gcOld = GCtx(specOld, 1)
    gcOld.addPlayer(0)
    r = Rand(900)
    po = gcOld.players[0]
    ownedOld = gcOld.teams[0].techs
    nEnabledOld = len(allOld.split())
    stages = [nEnabledOld // 10, nEnabledOld // 4, nEnabledOld // 2, 3 * nEnabledOld // 4, nEnabledOld]
    cands = {}
    for i in range(len(gcOld.infos)):
        if po.canResearch(i, True, False):
            cands[i] = 1
    nOwn = 0
    res = []
    okRef = True
    leadsOld = {}
    for j in range(len(gcOld.infos)):
        for i in gcOld.infos[j].ors + gcOld.infos[j].ands:
            leadsOld.setdefault(i, []).append(j)
    while cands:
        keys = list(cands.keys())
        keys.sort()
        i = keys[r.next(len(keys))]
        del cands[i]
        ownedOld[i] = 1
        nOwn += 1
        for j in leadsOld.get(i, ()):
            if j not in ownedOld and j not in cands and po.canResearch(j, True, False):
                cands[j] = 1
        if nOwn in stages:
            gc.own(1, ' '.join([gcOld.infos[k].t for k in ownedOld.keys()]))
            lg = gapsOf(gc, 1)
            if sorted(lg) != refGaps(gc, 1) or not orderOk(gc, lg):
                okRef = False
            res.append('%d techs: %d gaps' % (nOwn, len(lg)))
    check(okRef and len(res) >= 4, 'a game researched by the OLD rules, looked at when round 7 arrives: ' + '; '.join(res))
    check(T._errors == [], 'no exception logged in section 12')
else:
    say('== 12. the weave plan: plan_graph.txt was not prepared (plan not readable) - skipped')

# (13: the bench scenario is played in section 16, after the fakes of sections 14 and 15)

# ------------------------------------------------------------------------------------------- 14. the story pacer
say('')
say('== 14. storyTurn (the story pacer, hzTapestryStoryTurn)')
STORIES = [
    'EVENTTRIGGER_BLESSED_SEA', 'EVENTTRIGGER_HZ_OLD_BOOKS', 'EVENTTRIGGER_HZ_AV_GRAND_CANYON',
    'EVENTTRIGGER_HZ_ZA_E01_SPINDLE', 'EVENTTRIGGER_HZ_ZA_E01_DAIRY', 'EVENTTRIGGER_HZ_ZA_E05_JACQUARD',
    'EVENTTRIGGER_HZ_ZA_E03_WHEEL', 'EVENTTRIGGER_HZ_PROSPECTORS',
    'EVENTTRIGGER_HZ_ZB_E01_TREATY', 'EVENTTRIGGER_HZ_ZB_E05_ANESTHESIA', 'EVENTTRIGGER_HZ_ZB_E10_SUNSHADE',
    'EVENTTRIGGER_HZ_ZC_E01_SEAL', 'EVENTTRIGGER_HZ_ZC_E05_TYPEWRITER', 'EVENTTRIGGER_HZ_ZC_E00_SIGNAL',
    'EVENTTRIGGER_HZ_ZC_E05_VOLTA']
MALFORMED = [
    'EVENTTRIGGER_HZ_ZA_E5_ONE_DIGIT', 'EVENTTRIGGER_HZ_ZA_EXX_NO_NUMBER', 'EVENTTRIGGER_HZ_ZA_E05', 'EVENTTRIGGER_HZ_ZA_E05_',
    'EVENTTRIGGER_HZ_Za_E05_SMALL_LETTER', 'EVENTTRIGGER_HZ_Z1_E05_DIGIT_FOR_LETTER', 'EVENTTRIGGER_HZ_ZAB_E05_TWO_LETTERS',
    'EVENTTRIGGER_HZ_ZA_F05_NOT_E', 'EVENTTRIGGER_HZ_ZA-E05_HYPHEN', 'EVENTTRIGGER_HZ_ZAE05_NO_UNDERSCORE',
    'EVENTTRIGGER_HZ_ZA_E0A_HALF_NUMBER', 'EVENTTRIGGER_HZ_ZA_E05X_NO_SEPARATOR', 'EVENTTRIGGER_HZ_ZOO_KEEPER',
    'EVENTTRIGGER_HZ_Z', 'EVENTTRIGGER_ZA_E05_NOT_HORIZONS', 'eventtrigger_hz_za_e05_lower', '']


def storyWorld(types):
    gc = world()
    for t in types:
        gc.triggers.append(EventTriggerInfo(t))
    fresh(gc)
    return gc


def eraOf(t):
    return int(t[len('EVENTTRIGGER_HZ_ZA_E'):len('EVENTTRIGGER_HZ_ZA_E') + 2])


def cycleCheck(gc, types):
    """(ok, text): for every era, over three cycles: exactly one story of the era may fire on every 8th turn, none on
    the turns between, each story exactly once per cycle, in rank (index) order."""
    eras = {}
    for i in range(len(types)):
        if types[i].startswith('EVENTTRIGGER_HZ_Z') and T._storyEra(types[i]) >= 0:
            eras.setdefault(T._storyEra(types[i]), []).append(i)
    ok = True
    notes = []
    keys = list(eras.keys())
    keys.sort()
    for e in keys:
        lst = eras[e]
        n = len(lst)
        fired = []
        for iTurn in range(3 * 8 * n):
            gc.game.turn = iTurn
            now = [i for i in lst if T.storyTurn((Data(0, i),))]
            if iTurn % 8 == 0:
                if len(now) != 1:
                    ok = False
                else:
                    fired.append(now[0])
            elif now:
                ok = False
        if fired != lst + lst + lst:
            ok = False
        notes.append('era %02d: %d stories, cycle %d turns' % (e, n, 8 * n))
    return ok, '; '.join(notes)


gc = storyWorld(STORIES + MALFORMED)
CALLS.clear()
gc.game.turn = 0
r0 = T.storyTurn((Data(0, 3),))
nBuild = ncalls()
table = T._stories()
exp = {3: (32, 0), 4: (32, 8), 8: (32, 16), 11: (32, 24), 5: (32, 0), 9: (32, 8), 12: (32, 16), 14: (32, 24),
       6: (8, 0), 10: (8, 0), 13: (8, 0)}
check(table == exp and r0 is True, 'the table: 11 story triggers of 5 eras in three batches; rank = trigger index order '
      'within the era, all batches together (era 01: ZA SPINDLE 0, ZA DAIRY 8, ZB TREATY 16, ZC SEAL 24 of 32)')
CALLS.clear()
T.storyTurn((Data(0, 4),))
check(CALLS.get('GC.getEventTriggerInfo', 0) == 0 and CALLS.get('EventTriggerInfo.getType', 0) == 0 and ncalls() == 2,
      'built once per session (%d engine calls for %d triggers); every later answer costs %d engine calls'
      % (nBuild, len(gc.triggers), ncalls()))
ok, txt = cycleCheck(gc, STORIES + MALFORMED)
check(ok, 'three cycles of every era: one story of the era on every 8th turn, none between, each story once per '
      'cycle, in rank order (%s)' % txt)
ok = True
for i in range(len(STORIES)):
    if i not in exp:
        for iTurn in (0, 1, 7, 8, 13, 32, 1000):
            gc.game.turn = iTurn
            if T.storyTurn((Data(0, i),)) is not True:
                ok = False
check(ok, 'triggers of other names (EVENTTRIGGER_BLESSED_SEA, _HZ_OLD_BOOKS, _HZ_AV_..., _HZ_PROSPECTORS): True on any turn')
ok = True
for i in range(len(STORIES), len(STORIES) + len(MALFORMED)):
    if i in table:
        ok = False
    for iTurn in (0, 3, 8, 21):
        gc.game.turn = iTurn
        if T.storyTurn((Data(0, i),)) is not True:
            ok = False
check(ok, '%d malformed Types (one digit, no number, no name, small or doubled batch letter, a digit for the letter, '
      'wrong separators, lower case, empty): not paced, True on any turn' % len(MALFORMED))
gc.game.turn = 5
check(T.storyTurn((Data(0, -1),)) is True and T.storyTurn((Data(0, 9999),)) is True and T._errors == [],
      'a trigger index outside the table (-1, 9999): True, no error')
# era numbers above 10 are not eras of the game, but two digits are two digits: paced as a cycle of their own
gc = storyWorld(['EVENTTRIGGER_HZ_ZA_E11_X', 'EVENTTRIGGER_HZ_ZB_E11_Y', 'EVENTTRIGGER_HZ_ZC_E99_Z'])
check(T._stories() == {0: (16, 0), 1: (16, 8), 2: (8, 0)}, 'an era number above 10 (11, 99): still two digits - paced '
      'as a cycle of its own')
# no story at all
gc = storyWorld(['EVENTTRIGGER_BLESSED_SEA', 'EVENTTRIGGER_HZ_OLD_BOOKS'] + MALFORMED)
ok = True
for i in range(len(gc.triggers)):
    for iTurn in (0, 4, 8):
        gc.game.turn = iTurn
        if T.storyTurn((Data(0, i),)) is not True:
            ok = False
CALLS.clear()
T.storyTurn((Data(0, 0),))
check(ok and T._stories() == {} and CALLS.get('GC.getEventTriggerInfo', 0) == 0 and T._errors == [],
      'a session with no story trigger at all: every trigger True, the (empty) table still built only once')
gc = storyWorld([])
check(T.storyTurn((Data(0, 0),)) is True and T._stories() == {}, 'no trigger infos at all: True')
# 57 stories as the round plans them: 21 + 18 + 18 in three files, eras mixed
types57 = []
r = Rand(57)
for sBatch, n in (('ZA', 21), ('ZB', 18), ('ZC', 18)):
    for k in range(n):
        types57.append('EVENTTRIGGER_HZ_%s_E%02d_STORY%02d' % (sBatch, r.next(11), k))
gc = storyWorld(['EVENTTRIGGER_FIRST'] + types57)
ok, txt = cycleCheck(gc, ['EVENTTRIGGER_FIRST'] + types57)
slots = {}
for i, v in T._stories().items():
    slots.setdefault((eraOf(gc.triggers[i].t), v[1]), []).append(i)
dup = [k for k in slots.keys() if len(slots[k]) > 1]
check(ok and len(T._stories()) == 57 and not dup, '57 stories (21 + 18 + 18, eras drawn at random): slots unique within '
      'every era, every story has one slot in every cycle')
say('        ' + txt)
# the staged story batches, if any
if exists('story_types.txt'):
    staged = [l for l in readfile('story_types.txt').split('\n') if l.strip()]
    gc = storyWorld(staged)
    ok, txt = cycleCheck(gc, staged)
    nPaced = len(T._stories())
    notPaced = [t for t in staged if T._storyEra(t) < 0]
    check(ok and T._errors == [], 'the story triggers staged today in ZA / ZB / ZC (%d, in file order): %d paced, slots '
          'unique within every era' % (len(staged), nPaced))
    say('        ' + (txt or 'none'))
    if notPaced:
        say('        NOT of the story shape (never paced): ' + ' '.join(notPaced[:10]))
else:
    say('        (no story batch ZA / ZB / ZC is staged yet: nothing to read)')
# errors
gc = storyWorld(STORIES)


class NoTrigger(object):
    ePlayer = 0


res = [T.storyTurn(None), T.storyTurn(()), T.storyTurn((NoTrigger(),)), T.storyTurn((Data(0, 'x'),)), T.storyTurn((Data(0, None),))]
check(res == [True] * 5 and T._errors == ['storyTurn'], 'no argsList, no eTrigger, a trigger id that is no number: True, '
      'logged once')
fresh(gc)
gc.broken = True
res = [T.storyTurn((Data(0, 3),)), T.storyTurn((Data(0, 4),))]
gc.broken = False
check(res == [True, True] and T._errors == ['storyTurn'], 'the table cannot be built (engine failure): True, logged once')
gc.game.turn = 8
check(T.storyTurn((Data(0, 4),)) is True and T.storyTurn((Data(0, 3),)) is False, 'and it is built at the next question')
# the wrapper
fresh(gc)
ns = {}
exec(compile(readfile('block_rei.txt'), 'block_rei', 'exec'), ns)
W = ns.get('hzTapestryStoryTurn')
gc.game.turn = 16
check(W is not None and W((Data(0, 8),)) is True and W((Data(0, 3),)) is False and W((Data(0, 0),)) is True,
      'hzTapestryStoryTurn (the wrapper block): ZB TREATY on turn 16 True, ZA SPINDLE False, another trigger True')
sys.modules['HzTapestry'] = None
r1 = W((Data(0, 3),))
boom = ModuleType('HzTapestry')
sys.modules['HzTapestry'] = boom
r2 = W((Data(0, 3),))
sys.modules['HzTapestry'] = T
check(r1 is True and r2 is True, 'HzTapestry not importable, or without storyTurn: the wrapper answers True (stories unpaced)')
if PY24:
    REI = loadModule('CvRandomEventInterface', 'CvRandomEventInterface.ay_tx.py')
    gc.game.turn = 24
    check(REI.hzTapestryStoryTurn((Data(0, 11),)) is True and REI.hzTapestryStoryTurn((Data(0, 8),)) is False,
          'the mod\'s file + AY + TX, loaded whole: hzTapestryStoryTurn is module-level and works')
check(T._errors == [], 'no exception logged at the end of section 14')

# ------------------------------------------------------------------------------------------ 15. the Prospectors
say('')
say('== 15. the Prospectors (canProspect, canSend, doProspect, getProspectHelp)')
TERRAIN_NAMES = ['GRASS', 'PLAINS', 'DESERT', 'TUNDRA', 'COAST', 'OCEAN', 'LUNAR', 'MARTIAN', 'SPACE']
TN = {}
for _i in range(len(TERRAIN_NAMES)):
    TN[TERRAIN_NAMES[_i]] = _i
EARTH_TERRAINS = [TN['GRASS'], TN['PLAINS'], TN['DESERT'], TN['TUNDRA'], TN['COAST'], TN['OCEAN']]
WATER_TERRAINS = [TN['COAST'], TN['OCEAN']]
CLS_MISC, CLS_CROP, CLS_LIVESTOCK, CLS_SEAFOOD, CLS_STRATEGIC, CLS_LUXURY = 0, 1, 2, 3, 4, 5
CLASS_RANGE = [0, 2, 3, 0, 1, 2]            # CIV4BonusClassInfos.xml


class BonusClassInfo(object):
    def __init__(self, r):
        self.r = r

    def getUniqueRange(self):
        c('BonusClassInfo.getUniqueRange')
        return self.r


class BonusInfo(object):
    def __init__(self, gc, sType, order, const, tiles, urange, iClass, terrains, **kw):
        self.gc = gc
        self.t = sType
        self.order = order
        self.const = const
        self.tiles = tiles
        self.urange = urange
        self.cls = iClass
        self.terr = {}
        for n in terrains.split():
            self.terr[TN[n]] = 1
        self.rands = kw.get('rands', (0, 0, 0, 0))
        self.minLat = kw.get('minLat', 0)
        self.maxLat = kw.get('maxLat', 90)
        self.earth = kw.get('earth', True)
        self.reveal = kw.get('reveal', -1)
        self.minLand = kw.get('minLand', 0)
        self.groupRange = kw.get('groupRange', 0)
        self.groupRand = kw.get('groupRand', 0)
        self.perPlayer = kw.get('perPlayer', 0)

    def getType(self):
        c('BonusInfo.getType')
        return self.t

    def getDescription(self):
        return UNICODE(self.t[len('BONUS_'):].replace('HZ_', '').capitalize())

    def getButton(self):
        return 'Art/btn_' + self.t + '.dds'

    def getPlacementOrder(self):
        c('BonusInfo.getPlacementOrder')
        return self.order

    def getRandAppearance(self):
        # CvBonusInfo.cpp 140-147: the constant plus four rolls of the MAP random number generator
        c('BonusInfo.getRandAppearance')
        n = self.const
        for r in self.rands:
            n += self.gc.game.mapRand(r)
        return n

    def getPercentPerPlayer(self):
        return self.perPlayer

    def getTilesPer(self):
        return self.tiles

    def getMinLandPercent(self):
        return self.minLand

    def getUniqueRange(self):
        return self.urange

    def getGroupRange(self):
        return self.groupRange

    def getGroupRand(self):
        return self.groupRand

    def getBonusClassType(self):
        c('BonusInfo.getBonusClassType')
        return self.cls

    def getTechReveal(self):
        return self.reveal

    def isTerrain(self, i):
        c('BonusInfo.isTerrain')
        return i in self.terr

    def isFeatureTerrain(self, i):
        c('BonusInfo.isFeatureTerrain')
        return False


class BPlot(object):
    def __init__(self, m, i, terrain, area):
        self.m = m
        self.i = i
        self.x = i % m.w
        self.y = i // m.w
        self.terrain = terrain
        self.area = area
        self.bonus = -1
        self.improvement = -1
        self.city = False
        self.noBonus = False                # a feature with bNoBonus (a natural wonder)
        self.revealed = False
        self.owner = -1
        self.lat = abs(2 * self.y - (m.h - 1)) * 14 // (m.h - 1)

    # ---- only the bench scenario (section 16) uses these three
    def getFeatureType(self):
        if self.noBonus:
            return 5
        return -1

    def getRouteType(self):
        return -1

    def getOwner(self):
        return self.owner

    def can(self, b, bIgnoreLatitude):
        """the fake's model of CvPlot::canHaveBonus (CvPlot.cpp 2772-2855), not counted as an engine call"""
        if self.bonus >= 0 or self.noBonus:
            return False
        info = self.m.gc.bonuses[b]
        if self.terrain not in info.terr:
            return False
        if not bIgnoreLatitude and (self.lat > info.maxLat or self.lat < info.minLat):
            return False
        if info.earth and self.terrain not in EARTH_TERRAINS:      # the map category of the resource
            return False
        return True

    def getBonusType(self, iTeam):
        c('Plot.getBonusType')
        return self.bonus

    def getTerrainType(self):
        c('Plot.getTerrainType')
        return self.terrain

    def canHaveBonus(self, b, bIgnoreLatitude):
        c('Plot.canHaveBonus')
        return self.can(b, bIgnoreLatitude)

    def isCity(self):
        c('Plot.isCity')
        return self.city

    def getImprovementType(self):
        c('Plot.getImprovementType')
        return self.improvement

    def isWater(self):
        c('Plot.isWater')
        return self.terrain in WATER_TERRAINS

    def getArea(self):
        c('Plot.getArea')
        return self.area

    def isRevealed(self, iTeam, bDebug):
        return self.revealed

    def setBonusType(self, b):
        c('Plot.setBonusType')
        if self.m.failSet:
            raise RuntimeError('fake: setBonusType')
        self.m.changes.append((self.i, self.bonus, b, self.m.gc.game.sorenDraws))
        self.m.put(self.i, b)


class BMap(object):
    def __init__(self, gc, w, h, ws, wrapX=True):
        self.gc = gc
        self.w = w
        self.h = h
        self.ws = ws
        self.wrapX = wrapX
        self.pl = []
        self.counts = {}
        self.land = {}
        self.changes = []
        self.failSet = False

    def put(self, i, b):
        p = self.pl[i]
        if p.bonus >= 0:
            self.counts[p.bonus] -= 1
            if p.terrain not in WATER_TERRAINS:
                self.land[p.bonus] -= 1
        p.bonus = b
        if b >= 0:
            self.counts[b] = self.counts.get(b, 0) + 1
            if p.terrain not in WATER_TERRAINS:
                self.land[b] = self.land.get(b, 0) + 1

    def where(self, b):
        return [p for p in self.pl if p.bonus == b]

    def plots(self):
        c('Map.plots')
        self.gc.boom()
        return list(self.pl)

    def numPlots(self):
        c('Map.numPlots')
        return len(self.pl)

    def getGridWidth(self):
        return self.w

    def getGridHeight(self):
        return self.h

    def isWrapX(self):
        return self.wrapX

    def isWrapY(self):
        return False

    def getWorldSize(self):
        return self.ws

    def getNumBonuses(self, b):
        c('Map.getNumBonuses')
        return self.counts.get(b, 0)

    def getNumBonusesOnLand(self, b):
        c('Map.getNumBonusesOnLand')
        return self.land.get(b, 0)

    def plot(self, x, y):
        return self.pl[(y % self.h) * self.w + (x % self.w)]


def bonusWorld(w=60, h=40, ws=4, seed=5, improved=50, earth=True, live=True):
    """Earth on the left two thirds (four continents between two-plot seas, ocean rows at the top and bottom, tundra
    towards the poles), the Moon and Mars beside it. Existing wheat and gems, cities, improvements, natural wonders."""
    gc = world()
    gc.bonusClasses = [BonusClassInfo(r) for r in CLASS_RANGE]
    B = gc.bonuses
    B.append(BonusInfo(gc, 'BONUS_WHEAT', 5, 100, 16, 0, CLS_CROP, 'PLAINS GRASS'))
    B.append(BonusInfo(gc, 'BONUS_HZ_OLDGOOD', -1, 0, 0, 0, CLS_MISC, ''))
    B.append(BonusInfo(gc, 'BONUS_HZ_SAFFRON', 9, 100, 44, 4, CLS_MISC, 'PLAINS', rands=(25, 25, 25, 25)))
    B.append(BonusInfo(gc, 'BONUS_HZ_OPALS', 9, 100, 64, 3, CLS_MISC, 'DESERT', reveal=gc.idx['TECH_A7']))
    B.append(BonusInfo(gc, 'BONUS_HZ_OYSTERS', 9, 300, 92, 3, CLS_SEAFOOD, 'COAST'))
    B.append(BonusInfo(gc, 'BONUS_HZ_GINSENG', 8, 200, 30, 2, CLS_MISC, 'GRASS TUNDRA', minLat=7))
    B.append(BonusInfo(gc, 'BONUS_HZ_LAPIS', 9, 300, 0, 0, CLS_LUXURY, 'DESERT'))
    B.append(BonusInfo(gc, 'BONUS_GEMS', 6, 100, 0, 0, CLS_LUXURY, 'DESERT'))
    B.append(BonusInfo(gc, 'BONUS_HZ_SALT', 9, 200, 0, 0, CLS_MISC, 'DESERT MARTIAN'))
    B.append(BonusInfo(gc, 'BONUS_HZ_PEARLS', 9, 400, 0, 0, CLS_SEAFOOD, 'COAST', groupRange=1, groupRand=100))
    B.append(BonusInfo(gc, 'BONUS_HZ_SHALE', 9, 600, 0, 0, CLS_MISC, 'TUNDRA COAST', minLand=50))
    B.append(BonusInfo(gc, 'BONUS_HZ_NOWHERE', 9, 100, 10, 0, CLS_MISC, 'SPACE'))
    B.append(BonusInfo(gc, 'BONUS_HZ_POLAR', 9, 200, 0, 0, CLS_MISC, 'TUNDRA', minLat=80))
    gc.bix = {}
    for k in range(len(B)):
        gc.bix[B[k].t] = k
        if B[k].order > -1:
            gc.mapBonuses.append(k)
    m = BMap(gc, w, h, ws)
    gc.map = m
    r = Rand(seed)
    ew = 2 * w // 3
    if not earth:
        ew = 0
    for i in range(w * h):
        x = i % w
        y = i // w
        if x < ew:
            lat = abs(2 * y - (h - 1)) * 14 // (h - 1)
            if y == 0 or y == h - 1:
                p = BPlot(m, i, TN['OCEAN'], 0)
            elif x % 10 < 2:
                p = BPlot(m, i, TN['COAST'], 0)
            else:
                if lat >= 10:
                    t = TN['TUNDRA']
                else:
                    t = (TN['GRASS'], TN['PLAINS'], TN['DESERT'])[r.next(3)]
                p = BPlot(m, i, t, 1 + x // 10)
                if r.next(100) < improved:
                    p.improvement = 1
                if i % 97 == 5:
                    p.city = True
                if i % 113 == 7:
                    p.noBonus = True
            p.revealed = x < ew // 2
            if x < ew // 2:
                p.owner = (x // 10) % 3
        elif x < ew + (w - ew) // 2:
            p = BPlot(m, i, TN['LUNAR'], 50)
        else:
            p = BPlot(m, i, TN['MARTIAN'], 51)
        m.pl.append(p)
    if live:
        for p in m.pl:
            if p.terrain == TN['PLAINS'] and p.i % 37 == 0 and not p.noBonus:
                m.put(p.i, gc.bix['BONUS_WHEAT'])
            elif p.terrain == TN['DESERT'] and p.i % 41 == 0 and not p.noBonus:
                m.put(p.i, gc.bix['BONUS_GEMS'])
    gc.own(0, 'TECH_A0 TECH_A1')
    fresh(gc)
    T.setTestMode(False, 0)
    return gc, m


def refElig(gc, m, b):
    """(plots that can have the resource - inside its latitudes, or without them if there is none inside and the
    resource has no copy on the map -, unimproved candidates, improved candidates, scanned without latitude)"""
    for bNoLat in (False, True):
        n = 0
        c0 = 0
        c1 = 0
        for p in m.pl:
            if p.can(b, bNoLat):
                n += 1
                if not p.city:
                    if p.improvement < 0:
                        c0 += 1
                    else:
                        c1 += 1
        if n or m.counts.get(b, 0) > 0:
            return n, c0, c1, bNoLat
    return 0, 0, 0, True


def cheb(m, p, q):
    dx = abs(p.x - q.x)
    if m.wrapX and m.w - dx < dx:
        dx = m.w - dx
    dy = abs(p.y - q.y)
    if dx > dy:
        return dx
    return dy


NEW = ['SAFFRON', 'OPALS', 'OYSTERS', 'GINSENG', 'LAPIS', 'SALT', 'PEARLS', 'SHALE', 'NOWHERE', 'POLAR']
gc, m = bonusWorld()
bx = gc.bix
newIdx = [bx['BONUS_HZ_' + n] for n in NEW]
check(sorted(T._newMapBonuses()) == sorted(newIdx) and T._newMapBonuses() == [i for i in gc.mapBonuses if i in newIdx],
      'the new map resources: the %d entries of the engine\'s map-resource list whose Type begins with BONUS_HZ_ (not '
      'the old trade good BONUS_HZ_OLDGOOD with placement order -1, not wheat or gems)' % len(newIdx))
# the gate
CALLS.clear()
r1 = T.canProspect((Data(0),))
nFirst = CALLS.get('Map.plots', 0)
check(r1 is True and nFirst == 1, 'human player, none of the ten on the map, ground for nine of them: True (one map '
      'scan)')
check(T.canProspect((Data(1),)) is False, 'AI player: False')
CALLS.clear()
T.canProspect((Data(1),))
nAI = ncalls()
bScanAI = CALLS.get('Map.plots', 0) > 0
CALLS.clear()
T.canProspect((Data(0),))
check(not bScanAI and CALLS.get('Map.plots', 0) == 0 and CALLS.get('Plot.canHaveBonus', 0) == 0, 'the trigger test '
      'for an AI player never scans the map (%d engine calls); for the human, asked again in the same turn, it uses '
      'the scan it has (%d engine calls)' % (nAI, ncalls()))
gc.game.wb = True
check(T.canProspect((Data(0),)) is False, 'in WorldBuilder: False')
gc.game.wb = False
free = [p for p in m.pl if p.terrain == TN['GRASS'] and p.bonus < 0]
for k in range(3):
    m.put(free[k].i, newIdx[k])
check(T.canProspect((Data(0),)) is True, 'three of the ten have a copy (seven missing, at least two thirds): True')
m.put(free[3].i, newIdx[3])
CALLS.clear()
r1 = T.canProspect((Data(0),))
gc.game.turn += 1
r2 = T.canProspect((Data(0),))
check(r1 is False and r2 is False and CALLS.get('Map.plots', 0) == 0, 'four of the ten have a copy (six missing, fewer '
      'than two thirds): False, in this turn and the next, without a scan (%d engine calls per question: the cost '
      'per turn in a game that has the resources)' % (ncalls() // 2))
gc.game.turn -= 1
for k in range(4):
    m.put(free[k].i, -1)
gc.game.active = 1
T.setTestMode(True, 0)
check(T.canProspect((Data(1),)) is True and T.canProspect((Data(2),)) is False, 'test switch on: the active player '
      '(run by the AI in the harness) is asked, another AI is not')
T.setTestMode(False, 0)
gc.game.active = 0
check(T.canProspect((Data(1),)) is False and T._errors == [], 'test switch off again: the active AI player is refused')
gcNone = world()
gcNone.map = BMap(gcNone, 4, 4, 0)
gcNone.bonuses.append(BonusInfo(gcNone, 'BONUS_WHEAT', 5, 100, 16, 0, CLS_CROP, 'PLAINS'))
gcNone.mapBonuses.append(0)
fresh(gcNone)
check(T.canProspect((Data(0),)) is False and T._errors == [], 'no BONUS_HZ_ map resource in the XML (batch TR not '
      'loaded): False')
gc, m = bonusWorld()

# the scan: what the engine's count formula and the placement work from
s0, m0 = gc.game.sorenDraws, gc.game.mapDraws
CALLS.clear()
rep = T.prospectReport()
nScan = ncalls()
ok = len(rep) == 10
for row in rep:
    b = bx[row[0]]
    if (row[2], row[3], row[4], row[5]) != refElig(gc, m, b) or row[1] != 0:
        ok = False
check(ok and gc.game.sorenDraws == s0 and gc.game.mapDraws == m0 and m.changes == [],
      'the map scan (prospectReport): for each of the ten, the plots that can have it and the candidate plots without '
      '/ with an improvement are exactly those of a plain count; no random number drawn, nothing changed')
for row in rep:
    say('        %-17s can stand on %4d plots; candidates: %4d unimproved, %4d improved%s'
        % (row[0], row[2], row[3], row[4], row[5] and '  (no plot inside its latitudes: looked for without them)' or ''))
say('        the scan on this %d-plot map: %d engine calls (canHaveBonus %d)' % (len(m.pl), nScan, CALLS.get('Plot.canHaveBonus', 0)))
check(rep[NEW.index('NOWHERE')][2] == 0 and rep[NEW.index('POLAR')][5] is True and rep[NEW.index('POLAR')][2] > 0
      and rep[NEW.index('SALT')][2] == len([p for p in m.pl if p.terrain == TN['DESERT'] and p.can(bx['BONUS_HZ_SALT'], False)]),
      'NOWHERE has no plot; POLAR (latitude 80+) finds its tundra without the latitude limits; SALT (desert and Martian '
      'ground, category Earth) counts Earth\'s desert only')

# the help line and the test of choice 1: one scan per turn, no random number
s0, m0 = gc.game.sorenDraws, gc.game.mapDraws
h = T.getProspectHelp((7, Data(0)))
CALLS.clear()
h2 = T.getProspectHelp((7, Data(0)))
c1 = T.canSend((7, Data(0)))
names = ', '.join([gc.bonuses[b].getDescription() for b in T._newMapBonuses() if gc.bonuses[b].t != 'BONUS_HZ_NOWHERE'])
check(h == UNICODE('TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP|(9,)\n' + names + '.') and h2 == h and c1 is True
      and CALLS.get('Map.plots', 0) == 0 and gc.game.sorenDraws == s0 and gc.game.mapDraws == m0 and m.changes == [],
      'help of choice 1: nine resources have a place (all but NOWHERE), named in map-resource order; choice 1 possible; '
      'asked again in the same turn: no second scan; no random number drawn, nothing changed')
say('        ' + h.replace('\n', ' / '))
gc.game.turn += 1
CALLS.clear()
T.canSend((7, Data(0)))
check(CALLS.get('Map.plots', 0) == 1, 'the next turn: scanned anew')
gc.game.network = True
CALLS.clear()
T.canSend((7, Data(0)))
T.getProspectHelp((7, Data(0)))
check(CALLS.get('Map.plots', 0) == 1, 'network game: the test of the choice scans every time (game state only), the '
      'help line may use what was just computed')
gc.game.network = False
T.setTestMode(True, 2)
check(T.canSend((7, Data(0))) is False, 'a test forces choice 2: choice 1 is not possible')
T.setTestMode(False, 0)

# the count formula
ws = 4
gcF, mF = bonusWorld(12, 12)
BF = gcF.bonuses
BF.append(BonusInfo(gcF, 'BONUS_HZ_F1', 9, 100, 44, 0, CLS_MISC, 'PLAINS'))
BF.append(BonusInfo(gcF, 'BONUS_HZ_F2', 9, 0, 0, 0, CLS_MISC, 'PLAINS'))
BF.append(BonusInfo(gcF, 'BONUS_HZ_F3', 9, 250, 16, 0, CLS_MISC, 'PLAINS', perPlayer=10))
BF.append(BonusInfo(gcF, 'BONUS_HZ_F4', 9, 100, 0, 0, CLS_MISC, 'PLAINS', rands=(50, 50, 50, 50)))
f1 = len(BF) - 4
res = [T._target(f1, 500, 4), T._target(f1, 500, 0), T._target(f1 + 1, 9999, 4), T._target(f1 + 2, 300, 3)]
gcF.game.options[GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES] = 1
res.append(T._target(f1, 500, 4))
del gcF.game.options[GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES]
# (100 + 500*1000/(44*11))/100 = 11; world size 0: (100 + 500000/308)/100 = 17; nothing at all: at least 1;
# (250 + 8 civs * 10 + 300000/(16*10))/100 = 22; More Resources: 1133 * 125 / 100 = 1416 -> 14
check(res == [11, 17, 1, 22, 14], 'the count = CvMapGenerator::calculateNumBonusesToAdd: constant + plots * 1000 / '
      '(iTilesPer * (world size + 7)) + civilizations * iPlayer, times 1.25 with More Resources, / 100, at least 1: %s' % (res,))
d0 = gcF.game.mapDraws
lo = 99
hi = 0
for k in range(200):
    n = T._target(f1 + 3, 0, 4)
    if n < lo:
        lo = n
    if n > hi:
        hi = n
check(gcF.game.mapDraws == d0 + 800 and gcF.game.sorenDraws == 0 and lo == 1 and hi == 2, 'the four random parts '
      '(iRandApp1-4) are rolled by the engine inside getRandAppearance, four map-random numbers per call: 100 + 4 x '
      '0..49 gives %d..%d copies' % (lo, hi))
check(T._ranges(bx['BONUS_HZ_SAFFRON'], 4) == (CLS_MISC, 0, 8) and T._ranges(bx['BONUS_HZ_LAPIS'], 4) == (CLS_LUXURY, 4, 0)
      and T._ranges(bx['BONUS_HZ_OYSTERS'], 2) == (CLS_SEAFOOD, 0, 5),
      'ranges as CvMapGenerator::canPlaceBonusAt: own range iUniqueRange + world size (saffron 4 + 4), class range '
      '+ (world size + 1) / 2 (luxury 2 + 2); class 0 (MISC), which Python cannot read, counts as range 0')
gcF.game.options[GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES] = 1
check(T._ranges(bx['BONUS_HZ_SAFFRON'], 4) == (CLS_MISC, 0, 4) and T._ranges(bx['BONUS_HZ_LAPIS'], 4) == (CLS_LUXURY, 2, 0),
      'with More Resources both ranges are halved')

# the placement
gc, m = bonusWorld()
before = [(p.bonus, p.improvement, p.city) for p in m.pl]
eligBefore = {}
for b in newIdx:
    eligBefore[b] = refElig(gc, m, b)
fresh(gc)
ret = T.doProspect((7, Data(0)))
placedBy = {}
for b in newIdx:
    placedBy[b] = m.where(b)
nAll = 0
for b in newIdx:
    nAll += len(placedBy[b])
log = T.prospectLog
check(ret is None and len(log) == 1 and log[0][:4] == (100, 0, nAll, 9) and len(m.changes) == nAll and nAll > 20,
      'choice 1: %d deposits of 9 resources placed (NOWHERE has no plot), logged; one setBonusType per deposit' % nAll)
say('        ' + ', '.join(['%s %d' % (n.lower(), len(placedBy[bx['BONUS_HZ_' + n]])) for n in NEW]))
ok = True
for i, old, new, draw in m.changes:
    p = m.pl[i]
    if old != -1 or before[i][0] != -1 or p.city or p.noBonus or p.terrain not in EARTH_TERRAINS or p.terrain not in gc.bonuses[new].terr \
            or p.improvement != before[i][1]:
        ok = False
check(ok, 'every deposit: on a plot that had no resource, on a terrain of its own list, on Earth (none on the Moon '
      'or Mars - also not SALT, which lists Martian ground), never a city or a natural wonder; the improvement of '
      'the plot is untouched')
check([(p.bonus, p.improvement, p.city) for p in m.pl if p.i not in [ch[0] for ch in m.changes]]
      == [before[p.i] for p in m.pl if p.i not in [ch[0] for ch in m.changes]]
      and len(m.where(bx['BONUS_WHEAT'])) == len([x for x in before if x[0] == bx['BONUS_WHEAT']]),
      'nothing else on the map has changed (the old wheat and gems stand where they stood)')
ok = True
for n in ('SAFFRON', 'OPALS', 'OYSTERS', 'GINSENG'):
    b = bx['BONUS_HZ_' + n]
    iRange = gc.bonuses[b].urange + 4
    lst = placedBy[b]
    for k in range(len(lst)):
        for j in range(k + 1, len(lst)):
            if lst[k].area == lst[j].area and cheb(m, lst[k], lst[j]) <= iRange:
                ok = False
check(ok, 'own range (iUniqueRange + world size 4): no two saffron within 8 plots on one land mass, opals 7, oysters '
      '7 (one sea), ginseng 6')
ok = True
lux = [p for p in m.pl if p.bonus in (bx['BONUS_GEMS'], bx['BONUS_HZ_LAPIS'])]
for p in placedBy[bx['BONUS_HZ_LAPIS']]:
    for q in lux:
        if q is not p and q.area == p.area and cheb(m, p, q) <= 4:
            ok = False
check(ok and len(placedBy[bx['BONUS_HZ_LAPIS']]) >= 1, 'class range (LUXURY 2 + 2): no lapis within 4 plots of the old '
      'gems or of another lapis on the same land mass')
ok = True
for n in ('GINSENG',):
    for p in placedBy[bx['BONUS_HZ_' + n]]:
        if p.lat < 7:
            ok = False
check(ok and len([p for p in placedBy[bx['BONUS_HZ_POLAR']] if p.lat < 80]) == len(placedBy[bx['BONUS_HZ_POLAR']]) > 0,
      'latitude: every ginseng stands at latitude 7 or higher; POLAR, which has no plot inside its limits, was placed '
      'without them')
gin = bx['BONUS_HZ_GINSENG']
want = (200 + eligBefore[gin][0] * 1000 // (30 * 11)) // 100
check(len(placedBy[gin]) == want or (len(placedBy[gin]) < want and want > 6), 'ginseng (placement order 8, so first): '
      '%d copies = the engine\'s count for %d eligible plots (%d)' % (len(placedBy[gin]), eligBefore[gin][0], want))
tg = log[0][6]
okT = len(tg) == 10 and tg['BONUS_HZ_GINSENG'] == want and tg['BONUS_HZ_NOWHERE'] == 0
for n in NEW:
    if log[0][4]['BONUS_HZ_' + n] != len(placedBy[bx['BONUS_HZ_' + n]]) or log[0][4]['BONUS_HZ_' + n] > tg['BONUS_HZ_' + n]:
        okT = False
check(okT, 'the log of the run holds, per resource, the copies placed and the copies wanted (the engine\'s count): '
      'never more placed than wanted; ginseng wanted %d, NOWHERE 0' % want)
say('        wanted / placed: ' + ', '.join(['%s %d/%d' % (n.lower(), tg['BONUS_HZ_' + n], log[0][4]['BONUS_HZ_' + n]) for n in NEW]))
unimp = [n for n in ('SAFFRON', 'OPALS', 'LAPIS', 'SALT', 'POLAR')
         if len([p for p in placedBy[bx['BONUS_HZ_' + n]] if p.improvement >= 0]) == 0]
check(len(unimp) == 5, 'half of the land is improved: the resources that want a few copies found unimproved plots '
      'for all of them (%s)' % ', '.join([n.lower() for n in unimp]))
# water copies of SHALE only while at least half of its copies stand on land (iMinLandPercent 50)
sh = bx['BONUS_HZ_SHALE']
nLand = 0
nTot = 0
ok = True
for i, old, new, draw in m.changes:
    if new == sh:
        if m.pl[i].terrain in WATER_TERRAINS:
            if nLand * 100 // (nTot + 1) < 50:
                ok = False
        else:
            nLand += 1
        nTot += 1
check(ok and nTot == 6 and 0 < nLand, 'iMinLandPercent 50 (SHALE, tundra and coast): a water plot is taken only while '
      'land copies * 100 / (copies + 1) is at least 50 (%d on land, %d on water)' % (nLand, nTot - nLand))
check(gc.game.mapDraws == 4 * 9 and gc.game.sorenDraws > nAll, 'random numbers: the engine\'s four per placed resource '
      'for the count (map generator), %d synchronised ones for the plots' % gc.game.sorenDraws)
# what the player is told
summ = [x for x in MSGS if x[0][0].startswith(UNICODE('TXT_KEY_HZ_TAPESTRY_PROSPECT_DONE'))]
lines = [x for x in MSGS if x[0][0].startswith(UNICODE('TXT_KEY_HZ_TAPESTRY_PROSPECT_FOUND'))]
check(len(summ) == 1 and summ[0][0][0] == UNICODE('TXT_KEY_HZ_TAPESTRY_PROSPECT_DONE|(%d, 9)' % nAll) and summ[0][0][1] == 0,
      'the report to the player who chose: %s' % (summ and summ[0][0][0],))
okL = len(lines) == 8 and not [x for x in lines if 'Opals' in x[0][0]]
for x in lines:
    if len(x[0]) > 5:
        if not m.plot(x[0][5], x[0][6]).revealed or m.plot(x[0][5], x[0][6]).bonus < 0:
            okL = False
check(okL, 'one line for each resource found that the team can see (8: not opals, whose reveal technology it lacks), '
      'pointing at a deposit on a revealed plot where there is one (%d of them)' % len([x for x in lines if len(x[0]) > 5]))
check(T._errors == [], 'no exception logged by the placement')
# afterwards
check(T.canProspect((Data(0),)) is False, 'afterwards one of the ten is missing: the gate is shut (and the DLL has '
      'marked the trigger fired for every player)')
nCh = len(m.changes)
run1 = T.prospectLog[-1]
T.doProspect((7, Data(0)))
run2 = T.prospectLog[-1]
okAgain = len(m.changes) - nCh == run2[2] and run2[2] <= 1
for n in NEW:
    sT = 'BONUS_HZ_' + n
    if len(m.where(bx[sT])) > max(run1[6][sT], run2[6][sT]):
        okAgain = False
check(okAgain, 'the callback again (the DLL never does this: the trigger has fired): the resources stand at their '
      'counts, so nothing more is placed - or one saffron, whose count has a random part (%d placed)' % run2[2])
gc2, m2 = bonusWorld()
T.doProspect((7, Data(0)))
gc3, m3 = bonusWorld()
gc3.game.soren = Rand(99)
T.doProspect((7, Data(0)))
same = [ch[:3] for ch in m2.changes] == [ch[:3] for ch in m.changes[:nCh]]
diff = [ch[:3] for ch in m3.changes] != [ch[:3] for ch in m2.changes]
check(same and diff, 'deterministic: the same game state gives the same deposits on the same plots; another state of '
      'the synchronised random generator gives other plots')
# the engine's own discovery (CvPlot::doBonusDiscovery, between the game turns) has put a first copy of two of the
# resources on the map before the question
gc5, m5 = bonusWorld()
op = bx['BONUS_HZ_OPALS']
gi = bx['BONUS_HZ_GINSENG']
p1 = [p for p in m5.pl if p.can(op, False) and not p.city][20]
p2 = [p for p in m5.pl if p.can(gi, False) and not p.city][20]
m5.put(p1.i, op)
m5.put(p2.i, gi)
fresh(gc5)
bAsk = T.canProspect((Data(0),))
hView = T.getProspectHelp((7, Data(0)))
T.doProspect((7, Data(0)))
run = T.prospectLog[-1]
okD = bAsk is True and hView.startswith(UNICODE('TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP|(7,)'))
notes = []
for b, old in ((op, p1), (gi, p2)):
    sT = gc5.bonuses[b].t
    lst = m5.where(b)
    notes.append('%s wanted %d, 1 there, %d placed' % (sT[len('BONUS_HZ_'):].lower(), run[6][sT], run[4][sT]))
    if len(lst) != run[4][sT] + 1 or run[4][sT] < 1 or len(lst) > run[6][sT]:
        okD = False
    for q in lst:
        if q is not old and q.area == old.area and cheb(m5, q, old) <= gc5.bonuses[b].urange + 4:
            okD = False
check(okD, 'two resources of which a first copy stands already (the engine\'s own discovery in the turn before): eight '
      'of the ten are still missing, so the question comes (its help names the seven that are missing and have '
      'ground); both are brought up to their count all the same, and no new copy stands within the range of the old '
      'one (%s)' % '; '.join(notes))
gc4, m4 = bonusWorld()
T.doProspect((7, Data(1)))
check(len(m4.changes) > 20 and MSGS == [], 'chosen by an AI player (test runs): deposits placed, no message')
gc4, m4 = bonusWorld()
gc4.game.active = 1
T.setTestMode(True, 0)
T.doProspect((7, Data(1)))
check(len(m4.changes) > 20 and len(MSGS) >= 1 and MSGS[0][0][1] == 1, 'chosen by the active player under the test '
      'switch: told like a human')
T.setTestMode(False, 0)

# all land improved: the deposits go under the improvements, which stay
gc, m = bonusWorld(improved=100)
T.doProspect((7, Data(0)))
landCh = [ch for ch in m.changes if m.pl[ch[0]].terrain not in WATER_TERRAINS]
check(len(landCh) > 10 and len([ch for ch in landCh if m.pl[ch[0]].improvement != 1]) == 0,
      'a world whose land is all improved: %d land deposits, every one on an improved plot that keeps its improvement'
      % len(landCh))
# an improved plot is used only when the unimproved ones are exhausted
gc, m = bonusWorld(improved=100)
sal = bx['BONUS_HZ_SALT']
desert = [p for p in m.pl if p.can(sal, False) and not p.city]
desert[0].improvement = -1
desert[7].improvement = -1
mars = [p for p in m.pl if p.terrain == TN['MARTIAN']]
for k in range(len(newIdx)):
    if newIdx[k] != sal:
        for j in range(30):                                 # every other new resource stands at its count already
            m.put(mars[k * 30 + j].i, newIdx[k])
fresh(gc)
T.doProspect((7, Data(0)))
got = [ch[0] for ch in m.changes]
check(len(got) == 2 and sorted(got) == sorted([desert[0].i, desert[7].i]) and T.prospectLog[-1][2:4] == (2, 1),
      'SALT wants 2 copies; two of its plots are unimproved, all others improved: exactly those two are taken')
# cluster copies (iGroupRange 1, iGroupRand 100) on a Small world, where the engine does not scale them
gc, m = bonusWorld(ws=2)
pe = bx['BONUS_HZ_PEARLS']
mars = [p for p in m.pl if p.terrain == TN['MARTIAN']]
for k in range(len(newIdx)):
    if newIdx[k] != pe:
        for j in range(30):
            m.put(mars[k * 30 + j].i, newIdx[k])
fresh(gc)
T.doProspect((7, Data(0)))
seq = [m.pl[ch[0]] for ch in m.changes]
okC = len(seq) == 4
near = 0
for k in range(1, len(seq)):
    if cheb(m, seq[0], seq[k]) <= 1:
        near += 1
check(okC and near == 2, 'PEARLS (4 copies, iGroupRange 1, iGroupRand 100, world size 2: at most 1 + 1 = 2 cluster '
      'copies per seed): the first copy and two neighbours, then a new seed elsewhere (%d of 3 later copies beside '
      'the first)' % near)
# a world without Earth: nothing can be found, so nobody is asked
gc, m = bonusWorld(earth=False)
CALLS.clear()
r1 = T.canProspect((Data(0),))
n1 = CALLS.get('Map.plots', 0)
gc.game.turn += 1
CALLS.clear()
r2 = T.canProspect((Data(0),))
n2 = CALLS.get('Map.plots', 0)
nLater = ncalls()
check(r1 is False and n1 == 1 and r2 is False and n2 == 0, 'a map with no Earth ground (Moon and Mars only), all ten '
      'missing: the trigger does not ask (no popup with nothing to offer); the map is scanned once and the answer '
      'remembered for the session (%d engine calls in every later turn)' % nLater)
T.resetCaches()
CALLS.clear()
r3 = T.canProspect((Data(0),))
check(r3 is False and CALLS.get('Map.plots', 0) == 1, 'a new session (nothing remembered): scanned once more, False again')
h = T.getProspectHelp((7, Data(0)))
c1 = T.canSend((7, Data(0)))
T.doProspect((7, Data(0)))
check(h == UNICODE('TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP_NONE|()') and c1 is False and m.changes == []
      and MSGS[-1][0][0] == UNICODE('TXT_KEY_HZ_TAPESTRY_PROSPECT_NONE|()'),
      'if the popup came all the same (a network game, see below): choice 1 is greyed, its help says that no ground '
      'can bear the resources, and the callback places nothing')
gc.game.network = True
gc.game.turn += 1
CALLS.clear()
r4 = T.canProspect((Data(0),))
gc.game.network = False
check(r4 is True and CALLS.get('Map.plots', 0) == 0, 'network game: the trigger answers from the stored counts alone '
      '(True while most are missing; no scan on every machine, no session memory in the answer)')
# ground appears later in the session (terraforming): the remembered "no ground" holds until the next session
gc, m = bonusWorld(earth=False)
r1 = T.canProspect((Data(0),))
for p in m.pl[:40]:
    p.terrain = TN['DESERT']
gc.game.turn += 1
r2 = T.canProspect((Data(0),))
T.resetCaches()
r3 = T.canProspect((Data(0),))
check((r1, r2, r3) == (False, False, True), 'ground that appears later (40 plots turned into desert): not noticed in '
      'the same session, asked in the next one')
check(T._errors == [], 'no exception logged so far in section 15')
# failures
gc, m = bonusWorld()
gc.broken = True
res = (T.canProspect((Data(0),)), T.canSend((7, Data(0))), T.doProspect((7, Data(0))), T.getProspectHelp((7, Data(0))))
res2 = (T.canProspect((Data(0),)), T.canSend((7, Data(0))), T.doProspect((7, Data(0))), T.getProspectHelp((7, Data(0))))
gc.broken = False
check(res == (False, True, None, UNICODE('')) and res2 == res and m.changes == []
      and T._errors == ['canProspect', 'canSend', 'doProspect', 'getProspectHelp'],
      'engine failure in every call: trigger not possible, choice 1 left possible (its callback decides), nothing '
      'placed, empty help; each logged once')
fresh(gc)
ok = True
for a in (None, (), (None,), (7,), (Data(None),), 7):
    if T.canProspect(a) is not False or T.doProspect(a) is not None:
        ok = False
check(ok and m.changes == [], 'wrong argsList (None, empty, wrong types): not possible / nothing placed')
fresh(gc)
m.failSet = True
T.doProspect((7, Data(0)))
m.failSet = False
check(m.changes == [] and T._errors == ['doProspect: placing'] and T.prospectLog[-1][2] == 0,
      'setBonusType failing: nothing placed, logged once, the callback still ends in good order')
fresh(gc)
BROKEN_MSG[0] = True
T.doProspect((7, Data(0)))
BROKEN_MSG[0] = False
check(len(m.changes) > 20 and T._errors == ['doProspect: report'], 'the message fails: the deposits are placed all the same')
# the wrappers
gc, m = bonusWorld()
ns = {}
exec(compile(readfile('block_rei.txt'), 'block_rei', 'exec'), ns)
W = [ns.get('hzTapestryCanProspect'), ns.get('hzTapestryCanSend'), ns.get('hzTapestryDoProspect'), ns.get('hzTapestryProspectHelp')]
check(None not in W and W[0]((Data(0),)) is True and W[0]((Data(1),)) is False and W[1]((7, Data(0))) is True
      and W[3]((7, Data(0))).startswith(UNICODE('TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP|(9,)')),
      'the wrapper block: hzTapestryCanProspect, hzTapestryCanSend, hzTapestryProspectHelp answer as HzTapestry does')
check(W[2]((7, Data(0))) is None and len(m.changes) > 20, 'hzTapestryDoProspect: deposits placed')
gc, m = bonusWorld()
sys.modules['HzTapestry'] = None
res = (W[0]((Data(0),)), W[1]((7, Data(0))), W[2]((7, Data(0))), W[3]((7, Data(0))))
sys.modules['HzTapestry'] = T
check(res == (False, False, None, UNICODE('')) and m.changes == [], 'HzTapestry not importable: False, False, nothing '
      'placed, u""')
# cost on a map of the size of the player's (108 x 200 = 21,600 plots)
gc, m = bonusWorld(108, 200)
CALLS.clear()
t0 = clock()
T.canProspect((Data(1),))
say('        21,600 plots: the trigger test for an AI player costs %d engine calls; %s' % (ncalls(), took(t0)))
CALLS.clear()
t0 = clock()
T.canProspect((Data(0),))
nGate = ncalls()
say('        the trigger test for the human in the turn the popup comes (one scan, then remembered for the turn): %d '
    'engine calls (getBonusType %d, getTerrainType %d, canHaveBonus %d); %s' % (nGate, CALLS.get('Plot.getBonusType', 0),
    CALLS.get('Plot.getTerrainType', 0), CALLS.get('Plot.canHaveBonus', 0), took(t0)))
CALLS.clear()
t0 = clock()
T.canSend((7, Data(0)))
T.getProspectHelp((7, Data(0)))
nHelp = ncalls()
check(CALLS.get('Map.plots', 0) == 0, 'the test of choice 1 and its help line in that turn use the same scan')
say('        the test of choice 1 + the help line after it: %d engine calls; %s' % (nHelp, took(t0)))
CALLS.clear()
t0 = clock()
T.doProspect((7, Data(0)))
say('        the placement (its own scan + %d deposits): %d engine calls; %s' % (len(m.changes), ncalls(), took(t0)))
check(CALLS.get('Map.plots', 0) == 1 and CALLS.get('Plot.getBonusType', 0) == 21600 and T._errors == [],
      'one pass over the plots (a second only for the resources with no plot inside their latitudes): each plot\'s '
      'resource is read once, its terrain only if it has none')
gc.game.turn += 1
CALLS.clear()
t0 = clock()
T.canProspect((Data(0),))
check(CALLS.get('Map.plots', 0) == 0, 'afterwards the trigger test for the human costs %d engine calls and no scan '
      '(the DLL no longer asks at all once the trigger has fired)' % ncalls())
# the round's own numbers (batch TR as staged on 2026-11-14: placement order 9, class MISC, constant 100 + 4 x 0..24,
# unique range 4, iTilesPer 11 to 80): a resource then wants far more copies than its range lets stand, so the
# placement goes through EVERY candidate plot of every resource
gc, m = bonusWorld(108, 200)
TILES = [34, 26, 18, 22, 13, 11, 26, 17, 80, 53, 21, 61, 30, 40, 15, 25, 45]
LANDS = ['GRASS', 'PLAINS', 'GRASS PLAINS', 'DESERT', 'TUNDRA', 'PLAINS DESERT', 'GRASS TUNDRA', 'COAST']
trIdx = []
for k in range(17):
    gc.bonuses.append(BonusInfo(gc, 'BONUS_HZ_TR%02d' % k, 9, 100, TILES[k], 4, CLS_MISC, LANDS[k % len(LANDS)],
                                rands=(25, 25, 25, 25)))
    gc.mapBonuses.append(len(gc.bonuses) - 1)
    trIdx.append(len(gc.bonuses) - 1)
fresh(gc)
CALLS.clear()
t0 = clock()
T.doProspect((7, Data(0)))
szTook = took(t0)
run = T.prospectLog[-1]
nWant = 0
nGot = 0
for b in trIdx:
    nWant += run[6][gc.bonuses[b].t]
    nGot += run[4][gc.bonuses[b].t]
say('        27 resources on 21,600 plots, 17 of them with the numbers of batch TR: those want %d copies and get %d (the '
    'unique range of 4 + 4 plots stops the rest); %d engine calls in all, %d random numbers; %s'
    % (nWant, nGot, ncalls(), gc.game.sorenDraws, szTook))
ok = True
for b in trIdx[:5]:
    lst = m.where(b)
    for k in range(len(lst)):
        for j in range(k + 1, len(lst)):
            if lst[k].area == lst[j].area and cheb(m, lst[k], lst[j]) <= 8:
                ok = False
check(ok and nGot > 200 and nGot < nWant and T._errors == [], 'with those numbers every candidate plot is tried (far more '
      'copies wanted than the range allows): the copies that stand keep the unique range (checked for five resources)')

# ----------------------------------------------- the engine's side of batch TX's events, for sections 16 and 17
reiMod = ModuleType('CvRandomEventInterface')
exec(compile(readfile('block_rei.txt'), 'block_rei', 'exec'), reiMod.__dict__)


class FakeDll(object):
    """What CvPlayer::doEvents / trigger / applyEvent do with batch TX's two -1 triggers:
    - first the records of chosen events expire: Python sees a choice for three game turns (CvPlayer::checkExpireEvent);
    - the trigger's PythonCanDo; a human player gets a popup - answered at once with the choice in self.answers, or
      left open (nothing more happens; the engine asks again next turn); a seat the AI runs takes the first choice
      its PythonCanDo allows (AI_chooseEvent with equal values);
    - the choice is applied: the trigger is fired, the chosen event recorded (for every player where trigger and
      event are global: the Prospectors), the callback called;
    - tech sharing (CvTeam::updateTechShare): a team in self.shareTeams {team: n} receives - announced - every
      technology that n other teams know, at the moment the n-th of them gets it."""
    def __init__(self, gc, bAsk):
        self.gc = gc
        self.bAsk = bAsk
        self.fired = {}
        self.popups = []
        self.rogue = None
        self.answers = {}
        self.shareTeams = {}
        self.announced = []                 # (game turn, team, technology): what tech sharing handed over
        for p in gc.players:
            p.occurred = {}

    def share(self):
        gc = self.gc
        teams = list(self.shareTeams.keys())
        teams.sort()
        for iTeam in teams:
            for iTech in range(len(gc.infos)):
                if iTech in gc.teams[iTeam].techs:
                    continue
                n = 0
                for t in gc.teams:
                    if t.id != iTeam and iTech in t.techs:
                        n += 1
                if n >= self.shareTeams[iTeam]:
                    gc.teams[iTeam].setHasTech(iTech, True, -1, True, True)
                    self.announced.append((gc.game.turn, iTeam, iTech))

    def trigger(self, iPlayer, eTrigger):
        gc = self.gc
        p = gc.players[iPlayer]
        if not self.bAsk or not p.alive or p.npc or (iPlayer, eTrigger) in self.fired:
            return
        sType = gc.triggers[eTrigger].t
        d = Data(iPlayer, eTrigger, gc.game.turn)
        if sType == 'EVENTTRIGGER_HZ_OLD_BOOKS':
            if not reiMod.hzTapestryCanOldBooks((d,)):
                return
            e1 = gc.colors['EVENT_HZ_OLD_BOOKS_1']
            e2 = gc.colors['EVENT_HZ_OLD_BOOKS_2']
            iChoice = 1
            if p.human:
                iChoice = self.answers.get(iPlayer)
                if iChoice is None:
                    self.popups.append((iPlayer, sType))
                    return
                if iChoice == 2 and not reiMod.hzTapestryCanDefer((e2, d)):
                    iChoice = 1
            self.fired[(iPlayer, eTrigger)] = 1
            if iChoice == 1:
                p.occurred[e1] = d
                reiMod.hzTapestryDoOldBooks((e1, d))
                self.share()
            else:
                p.occurred[e2] = d
        elif sType == 'EVENTTRIGGER_HZ_PROSPECTORS':
            if not reiMod.hzTapestryCanProspect((d,)):
                return
            if p.human:
                self.popups.append((iPlayer, sType))
                return
            e = gc.colors['EVENT_HZ_PROSPECTORS_1']
            if reiMod.hzTapestryCanSend((e, d)):
                reiMod.hzTapestryDoProspect((e, d))
                if self.rogue is not None:
                    self.rogue.act()
            else:
                e = gc.colors['EVENT_HZ_PROSPECTORS_2']
            for q in gc.players:
                q.occurred[e] = d
                self.fired[(q.id, eTrigger)] = 1

    def doEvents(self, iPlayer):
        p = self.gc.players[iPlayer]
        for e in list(p.occurred.keys()):
            if self.gc.game.turn - p.occurred[e].iTurn > 2:
                del p.occurred[e]
        for eTrigger in range(len(self.gc.triggers)):
            self.trigger(iPlayer, eTrigger)


def _never(iAsker):
    """stands in for HzTapestry._humanToBeAsked: the order of the offers switched off (as before 2026-11-14 17:00)"""
    return False


# ------------------------------------------------------------------- 16. the bench scenario, against the fakes
if PY24 and exists('tapestry_probe.py'):
    say('')
    say('== 16. the bench scenario _work/bench/tapestry_probe.py, played against the fake engine (python24 only)')
    sys.modules['CvRandomEventInterface'] = reiMod
    PROBE_TRIGGERS = ['EVENTTRIGGER_BLESSED_SEA', 'EVENTTRIGGER_HZ_OLD_BOOKS', 'EVENTTRIGGER_HZ_PROSPECTORS',
                      'EVENTTRIGGER_HZ_ZA_E01_SPINDLE', 'EVENTTRIGGER_HZ_ZA_E01_DAIRY', 'EVENTTRIGGER_HZ_ZB_E05_ANESTHESIA',
                      'EVENTTRIGGER_HZ_ZC_E01_SEAL']
    PROBE_EVENTS = ['EVENT_BLESSED_SEA_1', 'EVENT_HZ_OLD_BOOKS_1', 'EVENT_HZ_OLD_BOOKS_2', 'EVENT_HZ_PROSPECTORS_1',
                    'EVENT_HZ_PROSPECTORS_2', 'EVENT_HZ_ZA_E01_SPINDLE_1', 'EVENT_HZ_ZA_E01_SPINDLE_2',
                    'EVENT_HZ_ZA_E01_DAIRY_1', 'EVENT_HZ_ZB_E05_ANESTHESIA_1', 'EVENT_HZ_ZC_E01_SEAL_1']

    class Rogue(object):
        """a faulty callback: one more deposit, under a city"""
        def __init__(self, m):
            self.m = m

        def act(self):
            city = [p for p in self.m.pl if p.city and p.bonus < 0][0]
            self.m.put(city.i, newIdx[0])

    def probeWorld(bSave, bSeat=False):
        gc, m = bonusWorld()
        for k in range(len(PROBE_TRIGGERS)):
            gc.triggers.append(EventTriggerInfo(PROBE_TRIGGERS[k]))
            gc.colors[PROBE_TRIGGERS[k]] = k
        for k in range(len(PROBE_EVENTS)):
            gc.events.append(EventTriggerInfo(PROBE_EVENTS[k]))
            gc.colors[PROBE_EVENTS[k]] = k
        gc.players[0].human = bSeat                     # False: the harness runs the human seat by AI autoplay;
        if not bSeat:                                   # True: ctl:endturn=1, the seat stays human
            gc.game.autoplay[0] = 7
        if bSave:
            for t in (0, 1, 2):
                gc.own(t, LATE)
            gc.own(1, 'TECH_A0 TECH_A1 TECH_A2')         # team 1: one gap only - must not be asked
            gc.game.elapsed = 3000
            gc.game.turn = 96
        else:
            for t in (0, 1, 2):
                gc.own(t, 'TECH_A0 TECH_A1 TECH_HZ_N1')
            gc.game.turn = 0
            k = 0
            for b in newIdx[:7]:                        # the map generator has placed seven of the ten new resources
                free = [p for p in m.pl if p.can(b, True) and not p.city]
                m.put(free[k].i, b)
                m.put(free[k + 9].i, b)
                k += 1
        fresh(gc)
        T.setTestMode(False, 0)
        return gc, m

    def scenario(gc, cfg):
        # (no nested function here: Python 2.4 refuses exec(code, dict) beside one)
        logs = []
        fails = []
        ns = {'log': logs.append, 'cfg': cfg, 'fail': fails.append, 'finish': logs.append}
        exec(compile(readfile('tapestry_probe.py'), 'tapestry_probe.py', 'exec'), ns)
        return ns, logs, fails

    def playNew(cfg):
        gc, m = probeWorld(False)
        dll = FakeDll(gc, True)
        gc.dll = dll
        REAL_TEXT[0] = True
        ns, logs, fails = scenario(gc, cfg)
        ns['onStart']()
        ns['onTurn'](0)                                 # the end of turn 0: no turn processing in it
        for iTurn in range(1, 8):
            gc.game.turn = iTurn
            for iPlayer in range(6):
                dll.doEvents(iPlayer)
            ns['onTurn'](iTurn)
        REAL_TEXT[0] = False
        return gc, m, dll, logs, fails

    def playSave(cfg, bAsk, iStoryTurn, bRogue, bSeat=False, bOrder=True):
        """the hook's callbacks in the order of a real run (bench/out/r6d2b/bench.log). bSeat: player 0 is human at
        load (ctl:endturn=1) instead of on the hook's autoplay. bOrder False: the order of the offers switched off."""
        gc, m = probeWorld(True, bSeat)
        dll = FakeDll(gc, bAsk)
        gc.dll = dll
        if bRogue:
            dll.rogue = Rogue(m)
        keepOrder = T._humanToBeAsked
        if not bOrder:
            T._humanToBeAsked = _never
        REAL_TEXT[0] = True
        ns, logs, fails = scenario(gc, cfg)
        ns['onStart']()                                 # at load: game turn 96, player 0 in mid-turn
        for iPlayer in range(1, 6):                     # the rest of the loaded game turn: the AI players
            if gc.players[iPlayer].alive:
                ns['onPlayerBegin'](iPlayer, 96)
                dll.doEvents(iPlayer)
                ns['onPlayerEnd'](iPlayer, 96)
        gc.players[2].occurred[gc.colors['EVENT_HZ_ZA_E01_SPINDLE_1']] = Data(2, gc.colors['EVENTTRIGGER_HZ_ZA_E01_SPINDLE'], iStoryTurn)
        ns['onTurn'](96)
        bAuto = None
        for iTurn in range(97, 97 + 1 + int(cfg.get('scn_more', '0'))):
            gc.game.turn = iTurn
            if iTurn == 97:
                gc.players[0].human = True              # the hook's autoplay is gone when player 0's turn starts
            ns['onPlayerBegin'](0, iTurn)
            if iTurn == 97:
                bAuto = not gc.players[0].human
            dll.doEvents(0)
            ns['onPlayerEnd'](0, iTurn)
            for iPlayer in range(1, 6):                 # the other players' turns of this game turn, then its end
                if gc.players[iPlayer].alive:
                    ns['onPlayerBegin'](iPlayer, iTurn)
                    dll.doEvents(iPlayer)
                    ns['onPlayerEnd'](iPlayer, iTurn)
            ns['onTurn'](iTurn)
        REAL_TEXT[0] = False
        T._humanToBeAsked = keepOrder
        return gc, m, dll, logs, fails, bAuto

    def verdict(logs):
        res = [l for l in logs if l.startswith('TXB RESULT')]
        if len(res) != 1 or logs[-1] != 'TXB DONE':
            return 'no single result line', 0, 0
        return res[0], len([l for l in logs if l.startswith('R7 OK TX ')]), len([l for l in logs if l.startswith('R7 FAIL TX ')])

    def ids(logs, sKind):
        out = []
        for l in logs:
            if l.startswith('R7 %s TX ' % sKind):
                sId = l.split(' ')[3]
                if sId not in out:
                    out.append(sId)
        out.sort()
        return ' '.join(out)

    # a new game
    gc, m, dll, logs, fails = playNew({})
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT new: PASS') and nBad == 0 and fails == [] and dll.fired == {} and m.changes == []
          and T.grantLog == [] and T.prospectLog == [],
          'a new game whose map has seven of the ten new resources, five turns watched: "%s" - nobody asked, nothing '
          'granted or placed (checks passed: %s)' % (res, ids(logs, 'OK')))
    # a save from before round 7, the engine's own pass
    gc, m, dll, logs, fails, bAuto = playSave({'scn_names': '1'}, True, 96, False)
    res, nOk, nBad = verdict(logs)
    grants = [l for l in logs if ' GRANT ' in l]
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and fails == [] and len(grants) == 2 and bAuto
          and len(m.changes) > 20 and len(T.prospectLog) == 1 and T.prospectLog[0][0] == 97,
          'a save, every seat run by the AI: teams 0 and 2 (seven gaps) are granted once each, team 1 (one gap) is not '
          'asked; player 0 is put on autoplay again before its turn 97, where the Prospectors come and %d deposits are '
          'placed: "%s"' % (len(m.changes), res))
    say('        checks passed: ' + ids(logs, 'OK'))
    for l in grants:
        say('        ' + l.split(' technologies entered')[0].replace('TXB save ', '') + ' technologies entered')
    check(len([l for l in logs if l.startswith('TXB save story fired: player 2 EVENTTRIGGER_HZ_ZA_E01_SPINDLE on game turn 96')]) == 1,
          'the story that fired for player 2 on game turn 96 (its slot: 96 is a multiple of 24) is reported once')
    # the same, fired by hand at load: the exact comparison
    gc, m, dll, logs, fails, bAuto = playSave({'scn_direct': '1'}, True, 96, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and fails == [] and len(T.prospectLog) == 1
          and T.prospectLog[0][0] == 96 and 'P11' in ids(logs, 'OK').split() and 'P12' in ids(logs, 'OK').split(),
          'scn_direct=1: the Prospectors fired by hand at load (turn 96), every plot compared at once (P11, P12), not '
          'asked again in turn 97: "%s"' % res)
    # choice 2 forced
    gc, m, dll, logs, fails, bAuto = playSave({'scn_choice': '2'}, True, 96, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and m.changes == [] and T.prospectLog == []
          and gc.colors['EVENT_HZ_PROSPECTORS_2'] in gc.players[0].occurred,
          'scn_choice=2: the AI takes "The maps are full enough", nothing is placed: "%s"' % res)
    # more turns
    gc, m, dll, logs, fails, bAuto = playSave({'scn_more': '3'}, True, 96, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and 'B5' in ids(logs, 'OK').split() and len(T.grantLog) == 2
          and len(T.prospectLog) == 1 and gc.colors['EVENT_HZ_PROSPECTORS_1'] not in gc.players[0].occurred
          and 'P13' in ids(logs, 'OK').split(),
          'scn_more=3: three more turns watched, nobody asked a second time; by the last of them the engine no longer '
          'shows the choice of turn 97 (three game turns), and the probe has noted it in time (P13): "%s"' % res)
    # the test switch left off: nobody can be asked while the AI runs the human seat
    gc, m, dll, logs, fails, bAuto = playSave({'scn_prospect': '0'}, True, 96, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and m.changes == [],
          'scn_prospect=0: the Prospectors do not come for an AI-run seat, and the probe expects that: "%s"' % res)
    # faults the probe must name
    gc, m, dll, logs, fails, bAuto = playSave({}, False, 96, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: FAIL') and 'the question never came' in res and 'B4' in ids(logs, 'FAIL').split()
          and 'P13' in ids(logs, 'FAIL').split() and fails == [],
          'the engine never asks (no trigger fires): FAIL, naming the players that were not asked (B4) and the '
          'Prospectors that did not come (P13)')
    gc, m, dll, logs, fails, bAuto = playSave({}, True, 97, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: FAIL') and ids(logs, 'FAIL') == 'S3',
          'a story that fired on game turn 97, which is not its slot: FAIL S3 and nothing else')
    gc, m, dll, logs, fails, bAuto = playSave({'scn_direct': '1'}, True, 96, True)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: FAIL') and 'P8' in ids(logs, 'FAIL').split() and 'P9' in ids(logs, 'FAIL').split(),
          'a callback that puts one more deposit under a city: FAIL P8 (the map differs from the log) and P9 (a city '
          'plot); failed checks: %s' % ids(logs, 'FAIL'))
    gc, m, dll, logs, fails, bAuto = playSave({'scn_reauto': '0'}, True, 96, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: PASS') and res.endswith('not judged: P13)') and nBad == 0 and not bAuto
          and dll.popups == [(0, 'EVENTTRIGGER_HZ_PROSPECTORS')] and m.changes == [],
          'scn_reauto=0: player 0 is human again in turn 97, the Prospectors\' question waits in a popup - nothing is '
          'placed, and the result line says that P13 was not judged: "%s"' % res)
    # the order of the offers (bench finding F1): the seat is human while the other players finish the loaded turn
    gc, m, dll, logs, fails, bAuto = playSave({}, True, 96, False, True)
    res, nOk, nBad = verdict(logs)
    grants = [l for l in logs if ' GRANT ' in l]
    okIds = ids(logs, 'OK').split()
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and fails == [] and 'B6' in okIds and 'B7' in okIds and bAuto
          and [(g[0], g[1], g[3]) for g in T.grantLog] == [(97, 0, 7), (97, 2, 7)] and len(grants) == 2,
          'a human seat at load (ctl:endturn=1): in the loaded turn 96 no AI player enters anything (B6); in turn 97 the '
          'probe hands the seat to the AI, which enters its 7 first, and the other players follow (B7): "%s"' % res)
    for l in logs:
        if l.startswith('R7 OK TX B6') or l.startswith('R7 OK TX B7'):
            say('        ' + l[:330])
    gc, m, dll, logs, fails, bAuto = playSave({'scn_reauto': '0'}, True, 96, False, True)
    res, nOk, nBad = verdict(logs)
    okIds = ids(logs, 'OK').split()
    check(res.startswith('TXB RESULT save: PASS') and nBad == 0 and fails == [] and 'B6' in okIds and 'B8' in okIds
          and not bAuto and T.grantLog == [] and m.changes == []
          and dll.popups == [(0, 'EVENTTRIGGER_HZ_OLD_BOOKS'), (0, 'EVENTTRIGGER_HZ_PROSPECTORS')],
          'the same with scn_reauto=0: the seat stays human, its two popups wait, and nobody has entered anything - not '
          'in the loaded turn (B6), not in turn 97 (B8): "%s"' % res)
    gc, m, dll, logs, fails, bAuto = playSave({}, True, 96, False, True, False)
    res, nOk, nBad = verdict(logs)
    check(res.startswith('TXB RESULT save: FAIL') and ids(logs, 'FAIL') == 'B6 B7'
          and [(g[0], g[1]) for g in T.grantLog] == [(96, 2), (97, 0)],
          'a human seat at load and the order of the offers switched off (as it was until today): the AI player enters '
          'in the loaded turn, before the seat - FAIL B6 and B7, nothing else')
    T.setTestMode(False, 0)
    del sys.modules['CvRandomEventInterface']
    check(T._errors == [], 'no exception logged in section 16')

# ------------------------------------------------------------- 17. the order of the offers, played turn by turn
say('')
say('== 17. the order of the offers (bench finding F1), played turn by turn with the engine\'s tech sharing')


def orderGame(humans, answers, bOrder=True, turns=3, midTurn=None, bShare=True):
    """An old save in which every team has the seven gaps; team 0 has the engine's tech sharing with two teams (it
    receives, announced, every technology that two other teams know). Game turn 100 is the loaded turn: the seats in
    midTurn (default: the human seats) had their turn start before the save, the others follow; then whole turns.
    humans: the seats that are human; answers: {seat: 1 or 2} = what that human chooses when its popup comes (no
    entry: it leaves the popup open). Returns the fake context and the fake DLL."""
    g = world()
    g.triggers.append(EventTriggerInfo('EVENTTRIGGER_HZ_OLD_BOOKS'))
    g.colors['EVENTTRIGGER_HZ_OLD_BOOKS'] = 0
    for iPlayer in range(5):
        g.players[iPlayer].human = iPlayer in humans
    for t in (0, 1, 2):
        g.own(t, LATE)
    fresh(g)
    dll = FakeDll(g, True)
    g.dll = dll
    dll.answers = dict(answers)
    if bShare:
        dll.shareTeams = {0: 2}
    if midTurn is None:
        midTurn = humans
    keep = T._humanToBeAsked
    if not bOrder:
        T._humanToBeAsked = _never
    for k in range(turns):
        for iPlayer in range(5):
            if k == 0 and iPlayer in midTurn:
                continue
            dll.doEvents(iPlayer)
        g.game.turn += 1
    T._humanToBeAsked = keep
    return g, dll


def grantList():
    return [(x[0], x[1], x[3]) for x in T.grantLog]


def announcedBy(dll):
    """[(game turn, technologies tech sharing handed over in it)]"""
    out = {}
    for iTurn, iTeam, iTech in dll.announced:
        out[iTurn] = out.get(iTurn, 0) + 1
    lst = list(out.items())
    lst.sort()
    return lst


def loud(g):
    """[(team, setHasTech calls with bAnnounce True)]"""
    out = []
    for t in g.teams:
        n = len([x for x in t.calls if x[4]])
        if n:
            out.append((t.id, n))
    return out


gc, dll = orderGame([0], {0: 1})
check(grantList() == [(101, 0, 7), (101, 1, 7), (101, 2, 7)] and dll.announced == [] and loud(gc) == [] and dll.popups == []
      and [len(gapsOf(gc, i)) for i in (0, 1, 2)] == [0, 0, 0],
      'one human seat, which accepts: in the loaded turn 100 the AI players wait (no grant); in turn 101 the human is '
      'asked first and enters its 7, then players 1 and 2 enter theirs; tech sharing hands the human\'s team nothing - '
      '0 technologies announced, it owned each before a second team did')
gc, dll = orderGame([0], {0: 2})
check(grantList() == [(101, 1, 7), (101, 2, 7)] and announcedBy(dll) == [(101, 7)] and loud(gc) == [(0, 7)]
      and len(gapsOf(gc, 0)) == 0 and (0, 0) in dll.fired,
      'one human seat, which declines: the AI players wait in turn 100 and enter theirs in turn 101, right after the '
      'answer; when the second AI team owns a technology, tech sharing hands it to the human\'s team - 7 technologies, '
      'announced, the engine\'s way (what the help of the second choice says)')
gc, dll = orderGame([0], {0: 1}, False)
check(grantList() == [(100, 1, 7), (100, 2, 7)] and announcedBy(dll) == [(100, 7)] and loud(gc) == [(0, 7)]
      and (0, 0) not in dll.fired and dll.popups == [],
      'the same save with the order switched off, as it was until today: the AI players enter in the loaded turn, tech '
      'sharing announces 7 technologies to the human\'s team before its own offer, and the offer never comes (the '
      'player\'s game: 16 announced, 111 of 127 offered) - bench finding F1, which the order prevents')
gc, dll = orderGame([0, 1], {0: 1, 1: 2}, True, 3, [0])
check(grantList() == [(101, 0, 7), (101, 2, 7)] and dll.announced == [] and (1, 0) in dll.fired
      and [len(gapsOf(gc, i)) for i in (0, 1, 2)] == [0, 7, 0],
      'two human seats (hot seat; the save stands in the first one\'s turn): the second declines in turn 100, the '
      'first accepts in turn 101 - only then, after the last human answer, the AI players enter theirs')
gc, dll = orderGame([0, 1], {0: 1}, True, 4, [0])
check(grantList() == [(101, 0, 7)] and dll.popups == [(1, 'EVENTTRIGGER_HZ_OLD_BOOKS')] * 4 and len(gapsOf(gc, 2)) == 7,
      'two human seats, one of which leaves its popup open: it is asked again every turn (four turns), and the AI '
      'players keep waiting')
gc, dll = orderGame([], {})
check(grantList() == [(100, 0, 7), (100, 1, 7), (100, 2, 7)] and dll.announced == [],
      'a game without a human seat: every seat with gaps enters in the loaded turn, nobody waits')
gc, dll = orderGame([], {}, True, 3, [0])
check(grantList() == [(100, 1, 7), (100, 2, 7)] and announcedBy(dll) == [(100, 7)] and len(gapsOf(gc, 0)) == 0,
      'the seat under AI autoplay in mid-turn at load (not human, decision 3 of the first report): the AI players do '
      'not wait, and tech sharing hands the seat\'s team the 7 - announced to a seat nobody sits at (the bench\'s '
      'autoplay runs show this order; the order rule needs a human seat)')
gc, dll = orderGame([0], {0: 2}, True, 3, None, False)
gc.own(1, LATE)                         # stands for an AI civilization that comes by its gaps only now
r1 = T.canOldBooks((Data(1),))
gc.game.turn = 104
dll.doEvents(0)                         # the engine lets the record of the human's choice (turn 101) expire
r2 = T.canOldBooks((Data(1),))
gc.own(0, LATE + ' TECH_HZ_N1 TECH_HZ_N4 TECH_HZ_N2A TECH_HZ_N2 TECH_HZ_N3')
r3 = T.canOldBooks((Data(1),))
check(grantList() == [(101, 1, 7), (101, 2, 7)] and (r1, r2, r3) == (True, False, True),
      'the limit of the rule: the engine shows the declined choice for three game turns (101 to 103). An AI player '
      'that comes by three gaps within them is asked; one that comes by them later waits until the human who '
      'declined has fewer than three gaps left')
check(T._errors == [], 'no exception logged in section 17')

sys.stderr = sys.__stderr__
sys.stdout = sys.__stdout__
say('')
if FAIL:
    say('RESULT: %d FAILED' % len(FAIL))
else:
    say('RESULT: all checks passed')
f = open(HZ_OUT, 'w')
f.write('\n'.join(LINES) + '\n')
f.close()
