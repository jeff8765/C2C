# Stub test for the six Python blocks embedded in Horizons_DV_CIV4UnitInfos.xml (batch DV, seedships, AX's MISSION_HZ_DEPART).
# Copied from staging\AX\py_check\stub_test.py (itself adapted from QP); only the ship table, the news text and the
# stack expectations changed.  This file runs UNCHANGED under the game's own interpreter
# (python24.dll, Python 2.4.1, no standard library) and under Python 3.  It loads each <PythonName>.py the way the DLL
# does (CvOutcome::compilePython: compile the exact string - no trailing newline - execute it as a new module, take
# isPossible / doOutcome / getDisplay / getAIValue from the module dictionary) and calls the functions with fake unit /
# plot / city / player / game / interface objects that have only the methods of the real API (anything else is logged
# and raises).  The expected numbers restate the design; they are deliberately NOT imported from the generator.
import sys

if 'HZ_DIR' not in globals():
    HZ_DIR = sys.argv[1]
    HZ_OUT = sys.argv[2]

ModuleType = type(sys)
try:
    UNICODE = unicode
except NameError:
    UNICODE = str

LINES = []
FAIL = []
UNKNOWN = []        # attribute names the code under test asked for that the fakes (= the real API subset) do not have
TRACE = []          # calls of traceback.print_exc()

# module, ship name, star, light-years, citizens taken, hall Type, voyage years
SHIPS = [('HzDvDepartLalande21185', 'Seedship Lalande 21185', 'Lalande 21185', '8.3', 10, 'BUILDING_HZ_DEPARTURE_LALANDE_21185', 200),
         ('HzDvDepartGliese1061', 'Seedship Gliese 1061', 'Gliese 1061', '12.0', 12, 'BUILDING_HZ_DEPARTURE_GLIESE_1061', 280),
         ('HzDvDepartLuytensStar', "Seedship Luyten's Star", "Luyten's Star", '12.3', 12, 'BUILDING_HZ_DEPARTURE_LUYTENS_STAR', 290),
         ('HzDvDepartWolf1061', 'Seedship Wolf 1061', 'Wolf 1061', '14.1', 14, 'BUILDING_HZ_DEPARTURE_WOLF_1061', 340),
         ('HzDvDepartGliese1002', 'Seedship Gliese 1002', 'Gliese 1002', '15.8', 16, 'BUILDING_HZ_DEPARTURE_GLIESE_1002', 380),
         ('HzDvDepartTrappist1', 'Seedship TRAPPIST-1', 'TRAPPIST-1', '40.7', 18, 'BUILDING_HZ_DEPARTURE_TRAPPIST_1', 970)]
KEEP = 100          # citizens that must stay
FEAST = 20          # happy turns at Normal speed
YARD = 'BUILDING_HZ_WORLDSHIP_YARD'
TERRAINS = ['TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_LUNAR_MARE', 'TERRAIN_MARTIAN_PLAINS', 'TERRAIN_MERCURY']
MAX_PC = 5          # players 0..4: 0 = owner, 1 and 2 alive, 3 dead, 4 alive
# the departure news as it stands in Horizons_DV_CIV4GameText.xml (check_py.py compares this literal with the text file)
NEWS_KEY = 'TXT_KEY_HZ_DV_DEPARTURE_NEWS'
NEWS_TEXT = 'The %s1_civ_adjective %s2_ship has departed from %s3_city with %d4_citizens wardens and a cargo of frozen embryos aboard, bound for %s5_star, %s6_distance light-years away. It will not arrive for about %d7_years years.'
SHIP_KEYS = {}
for _s in SHIPS:
    SHIP_KEYS['TXT_KEY_UNIT_HZ_SEEDSHIP_' + _s[5][len('BUILDING_HZ_DEPARTURE_'):]] = _s[1]
LOWER = 'abcdefghijklmnopqrstuvwxyz_'


def fill(text, args):
    """What CyTranslator.getText does with %s1_name / %d2_name: argument n replaces the n-th placeholder and its name
    suffix (written without the re module, which the bare python24.dll host does not have)."""
    out = u''
    i = 0
    while i < len(text):
        if text[i] == '%' and i + 2 < len(text) and text[i + 1] in 'sd' and text[i + 2] in '0123456789':
            j = i + 2
            while j < len(text) and text[j] in '0123456789':
                j = j + 1
            n = int(text[i + 2:j])
            if j < len(text) and text[j] == '_':
                while j < len(text) and text[j] in LOWER:
                    j = j + 1
            arg = args[n - 1]
            if text[i + 1] == 'd':
                if not isinstance(arg, int):
                    W.calls.append('getText: argument ' + str(n) + ' is not an int')
                out = out + str(arg)
            else:
                out = out + arg
            i = j
        else:
            out = out + text[i]
            i = i + 1
    return out


def say(s):
    LINES.append(s)


def check(cond, what):
    if cond:
        LINES.append('  ok    ' + what)
    else:
        LINES.append('  FAIL  ' + what)
        FAIL.append(what)


class Strict:
    def __getattr__(self, name):
        UNKNOWN.append(self.__class__.__name__ + '.' + name)
        raise AttributeError(name)


class World:
    pass


W = World()


def reset(missing, speed):
    W.types = {}
    i = 0
    for t in TERRAINS:
        W.types[t] = i
        i = i + 1
    i = 100
    for b in [YARD] + [s[5] for s in SHIPS]:
        if b not in missing:
            W.types[b] = i
        i = i + 1
    W.types['COLOR_HIGHLIGHT_TEXT'] = 44
    W.speed = speed
    W.alive = [True, True, True, False, True]
    W.adj = [u'Lunarian', u'Martian', u'Venusian', u'Dead', u'Jovian']
    W.fail = ''
    W.calls = []
    W.messages = []
    del UNKNOWN[:]
    del TRACE[:]


def broke(name):
    if W.fail == name:
        raise RuntimeError('forced failure in ' + name)


class FakeGC(Strict):
    def getInfoTypeForString(self, name, bHideAssert=False):
        return W.types.get(name, -1)

    def getPlayer(self, i):
        return FakePlayer(i)

    def getGame(self):
        return FakeGame()

    def getGameSpeedInfo(self, i):
        if i != 6:
            W.calls.append('wrong speed type')
        return FakeSpeedInfo()

    def getMAX_PC_PLAYERS(self):
        return MAX_PC


class FakeGame(Strict):
    def getGameSpeedType(self):
        return 6


class FakeSpeedInfo(Strict):
    def getSpeedPercent(self):
        broke('getSpeedPercent')
        return W.speed


class FakePlayer(Strict):
    def __init__(self, i):
        self.i = i

    def isAlive(self):
        return W.alive[self.i]

    def getCivilizationAdjective(self, iForm):
        if iForm != 0:
            W.calls.append('wrong adjective form')
        return W.adj[self.i]


class FakeInterface(Strict):
    def addMessage(self, iPlayer, bForce, iTime, szText, szSound, eType, szIcon, eColor, iX, iY, bOffArrow, bOnArrow):
        broke('addMessage')
        if bForce is not False or iTime != 16 or szSound is not None or eType != 0 or szIcon is not None or eColor != 44 or bOffArrow is not False or bOnArrow is not False:
            W.calls.append('odd addMessage arguments')
        W.messages.append((iPlayer, szText, iX, iY))


class FakeTranslator(Strict):
    def getText(self, key, args):
        broke('getText')
        if not isinstance(args, tuple):
            W.calls.append('getText without a tuple')
        if key == NEWS_KEY:
            if len(args) != 7:
                W.calls.append('news with ' + str(len(args)) + ' arguments')
                return u''
            return fill(NEWS_TEXT, args)
        if key in SHIP_KEYS and args == ():
            return UNICODE(SHIP_KEYS[key])
        W.calls.append('unknown text key ' + key)
        return UNICODE(key)


class FakeCity(Strict):
    def __init__(self, owner, pop, yard):
        self.owner = owner
        self.pop = pop
        self.food = 0
        self.disorder = False
        self.occupation = False
        self.timer = 0
        self.buildings = {}
        if yard:
            self.buildings[100] = 1

    def getOwner(self):
        return self.owner

    def isDisorder(self):
        return self.disorder or self.occupation

    def isOccupation(self):
        return self.occupation

    def getPopulation(self):
        return self.pop

    def changePopulation(self, n):
        broke('changePopulation')
        W.calls.append('population ' + str(n))
        self.pop = self.pop + n

    def growthThreshold(self):
        return 124 + 25 * (self.pop - 1)

    def getFood(self):
        return self.food

    def setFood(self, n):
        W.calls.append('food ' + str(n))
        self.food = n

    def hasBuilding(self, i):
        return self.buildings.get(i, 0) > 0

    def changeHasBuilding(self, i, b):
        broke('changeHasBuilding')
        W.calls.append('building ' + str(i) + ' ' + str(b))
        if b:
            self.buildings[i] = 1
        else:
            self.buildings[i] = 0

    def getHappinessTimer(self):
        return self.timer

    def changeHappinessTimer(self, n):
        broke('changeHappinessTimer')
        W.calls.append('timer ' + str(n))
        self.timer = self.timer + n

    def getName(self):
        return u'Lagrange Harbour'

    def getX(self):
        return 7

    def getY(self):
        return 9


class FakePlot(Strict):
    def __init__(self, terrain, city):
        self.terrain = terrain
        self.city = city

    def getPlotCity(self):
        return self.city

    def getTerrainType(self):
        return W.types[self.terrain]


class BrokenPlot(Strict):
    pass


class FakeUnit(Strict):
    def __init__(self, owner):
        self.owner = owner

    def getOwner(self):
        return self.owner


class FakeTraceback:
    def print_exc(self):
        TRACE.append(1)


ext = ModuleType('CvPythonExtensions')
ext.CyGlobalContext = FakeGC
ext.CyInterface = FakeInterface
ext.CyTranslator = FakeTranslator
sys.modules['CvPythonExtensions'] = ext
sys.modules['traceback'] = FakeTraceback()


def load(name):
    f = open(HZ_DIR + '/' + name + '.py', 'r')
    src = f.read()
    f.close()
    src = src.replace('\r\n', '\n')
    if src.endswith('\n'):
        src = src[:-1]          # the DLL compiles the block without a trailing newline
    code = compile(src, name, 'exec')
    mod = ModuleType(name)
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


def clean(what):
    check(len(UNKNOWN) == 0, what + ': only API names of the fakes were used' + (UNKNOWN and (' ' + ','.join(UNKNOWN)) or ''))


def yard_city(owner, pop, terrain='TERRAIN_CISLUNAR_SPACE', yard=True):
    c = FakeCity(owner, pop, yard)
    return FakePlot(terrain, c), c


def test_ship(mod_name, ship, star, ly, n, hall, years):
    say('')
    say('== ' + mod_name + ' (' + ship + ': ' + str(n) + ' citizens leave, at least ' + str(KEEP) + ' stay, hall ' + hall + ')')
    mod = load(mod_name)
    check(hasattr(mod, 'isPossible') and hasattr(mod, 'doOutcome') and hasattr(mod, 'getDisplay') and hasattr(mod, 'getAIValue'),
          mod_name + ': isPossible, doOutcome, getDisplay, getAIValue defined')
    u = FakeUnit(0)
    reset([], 100)
    p, c = yard_city(0, 300)
    v = mod.getAIValue(u, p)
    check(isinstance(v, int) and v == 0, mod_name + ': getAIValue returns the int 0 (the AI never trains or uses a seedship)')
    hall_id = W.types[hall]

    # ---- isPossible
    reset([], 100)
    check(mod.isPossible(u, FakePlot('TERRAIN_CISLUNAR_SPACE', None)) is False, mod_name + ': no city on the plot -> False')
    reset([], 100)
    p, c = yard_city(0, n + KEEP)
    r = mod.isPossible(u, p)
    check(r is True, mod_name + ': own city with the yard and exactly ' + str(n + KEEP) + ' citizens -> True (' + str(KEEP) + ' would stay)')
    clean(mod_name + ' isPossible')
    reset([], 100)
    p, c = yard_city(0, n + KEEP - 1)
    check(mod.isPossible(u, p) is False, mod_name + ': own city with the yard and ' + str(n + KEEP - 1) + ' citizens -> False (one short)')
    for pop in (1, 50, n, KEEP):
        reset([], 100)
        p, c = yard_city(0, pop)
        check(mod.isPossible(u, p) is False, mod_name + ': own city with the yard and ' + str(pop) + ' citizens -> False')
    reset([], 100)
    p, c = yard_city(0, 450)
    check(mod.isPossible(u, p) is True, mod_name + ': own megacity of 450 with the yard -> True')
    reset([], 100)
    p, c = yard_city(1, 450)
    check(mod.isPossible(u, p) is False, mod_name + ": another player's city with a yard and 450 citizens -> False")
    reset([], 100)
    p, c = yard_city(0, 450, yard=False)
    check(mod.isPossible(u, p) is False, mod_name + ': own orbital city of 450 without the Worldship Yard -> False')
    for t in ('TERRAIN_LUNAR_MARE', 'TERRAIN_MARTIAN_PLAINS'):
        reset([], 100)
        p, c = yard_city(0, 450, terrain=t, yard=False)
        check(mod.isPossible(u, p) is False, mod_name + ': own surface city (' + t + ', no yard can stand there) -> False')
    reset([], 100)
    p, c = yard_city(0, 450)
    c.disorder = True
    check(mod.isPossible(u, p) is False, mod_name + ': own city in disorder (or its owner in anarchy) -> False')
    reset([], 100)
    p, c = yard_city(0, 450)
    c.occupation = True
    check(mod.isPossible(u, p) is False, mod_name + ': own city under occupation -> False')
    reset([YARD], 100)
    p, c = yard_city(0, 450)
    check(mod.isPossible(u, p) is False, mod_name + ': Worldship Yard missing from the game (type -1) -> False')
    reset([], 100)
    check(mod.isPossible(u, BrokenPlot()) is False, mod_name + ': plot object without any API -> False, no exception')
    reset([], 100)
    p, c = yard_city(0, 450)
    W.fail = 'getSpeedPercent'
    check(mod.isPossible(u, p) is True, mod_name + ': isPossible does not depend on game-speed lookups')

    # ---- doOutcome
    for speed, turns in ((100, FEAST), (300, 3 * FEAST), (1000, 10 * FEAST), (50, FEAST // 2), (5, 2)):
        reset([], speed)
        p, c = yard_city(0, 300)
        c.food = 2000
        mod.doOutcome(u, p, -1, -1)
        new_pop = 300 - n
        want = ['population -' + str(n), 'building ' + str(hall_id) + ' True', 'timer ' + str(turns)]
        check(W.calls == want and c.pop == new_pop and c.buildings.get(hall_id) == 1 and c.timer == turns and c.food == 2000 and len(TRACE) == 0,
              mod_name + ': depart at speed ' + str(speed) + ' percent -> population 300 -> ' + str(new_pop) + ', hall built, happy timer ' + str(turns) + ', small food store untouched')
    clean(mod_name + ' doOutcome')
    # food store above half of the new growth threshold is cut back
    reset([], 100)
    p, c = yard_city(0, 300)
    c.food = 9000
    mod.doOutcome(u, p, -1, -1)
    half = (124 + 25 * (300 - n - 1)) // 2
    check(c.food == half and ('food ' + str(half)) in W.calls and W.calls.index('food ' + str(half)) == 1,
          mod_name + ': a full food store (9000) is cut to half of the NEW growth threshold (' + str(half) + '), right after the population change')
    # the news: every other living player, nobody dead, not the owner
    reset([], 100)
    p, c = yard_city(0, 300)
    mod.doOutcome(u, p, -1, -1)
    got = [m[0] for m in W.messages]
    txt = W.messages and W.messages[0][1] or u''
    check(got == [1, 2, 4], mod_name + ': message to players 1, 2 and 4 (alive, not the owner; player 3 is dead): ' + str(got))
    check(isinstance(txt, UNICODE) and txt.startswith(u'The Lunarian ' + ship + u' has departed from Lagrange Harbour with ' + str(n) + u' wardens and a cargo of frozen embryos aboard')
          and (u'bound for ' + star + u', ' + ly + u' light-years away') in txt and (u'about ' + str(years) + u' years') in txt
          and len([m for m in W.messages if m[2] == 7 and m[3] == 9]) == 3,
          mod_name + ': message text: ' + str(txt))
    # boundary: exactly n + KEEP citizens -> KEEP remain
    reset([], 100)
    p, c = yard_city(0, n + KEEP)
    if mod.isPossible(u, p) is True:
        mod.doOutcome(u, p, -1, -1)
    check(c.pop == KEEP and c.buildings.get(hall_id) == 1, mod_name + ': from exactly ' + str(n + KEEP) + ' citizens the city keeps ' + str(KEEP))
    # defensive re-test inside doOutcome (the DLL re-runs isPossible first, but doOutcome must never empty a city)
    for pop in (n + KEEP - 1, n, 1):
        reset([], 100)
        p, c = yard_city(0, pop)
        mod.doOutcome(u, p, -1, -1)
        check(W.calls == [] and W.messages == [] and c.pop == pop, mod_name + ': doOutcome in a city of ' + str(pop) + ' changes nothing')
    reset([], 100)
    p, c = yard_city(1, 450)
    mod.doOutcome(u, p, -1, -1)
    check(W.calls == [] and W.messages == [] and len(TRACE) == 0, mod_name + ": doOutcome in another player's city changes nothing")
    reset([], 100)
    mod.doOutcome(u, FakePlot('TERRAIN_CISLUNAR_SPACE', None), -1, -1)
    check(W.calls == [] and len(TRACE) == 0, mod_name + ': doOutcome on a plot without a city changes nothing')
    # hall already there, hall type missing
    reset([], 100)
    p, c = yard_city(0, 300)
    c.buildings[hall_id] = 1
    mod.doOutcome(u, p, -1, -1)
    check(W.calls == ['population -' + str(n), 'timer ' + str(FEAST)] and len(TRACE) == 0, mod_name + ': hall already in the city -> not added twice, the rest happens')
    reset([hall], 100)
    p, c = yard_city(0, 300)
    mod.doOutcome(u, p, -1, -1)
    check(W.calls == ['population -' + str(n), 'timer ' + str(FEAST)] and len(TRACE) == 0 and len(W.messages) == 3,
          mod_name + ': hall Type missing from the game -> no building call, no error, the rest happens')
    # exception paths: caught, logged once, nothing propagates
    for f in ('changePopulation', 'changeHasBuilding', 'changeHappinessTimer', 'addMessage', 'getSpeedPercent', 'getText'):
        reset([], 100)
        W.fail = f
        p, c = yard_city(0, 300)
        ok = True
        try:
            mod.doOutcome(u, p, -1, -1)
        except:
            ok = False
        check(ok and len(TRACE) == 1, mod_name + ': a failing ' + f + ' is caught and logged once, nothing propagates')
    reset([], 100)
    ok = True
    try:
        mod.doOutcome(u, BrokenPlot(), -1, -1)
    except:
        ok = False
    check(ok and len(TRACE) == 1, mod_name + ': doOutcome on a plot object without any API raises nothing and logs once')
    # display
    reset([], 100)
    p, c = yard_city(0, 300)
    d = mod.getDisplay(u, p)
    check(isinstance(d, UNICODE) and d.startswith(str(n) + ' citizens leave for ' + star) and ('(' + str(KEEP) + ' must stay)') in d
          and ('+1 happiness for ' + str(FEAST) + ' turns') in d and 'Departure Hall' in d,
          mod_name + ': display: ' + str(d))
    reset([], 300)
    d = mod.getDisplay(u, p)
    check(('+1 happiness for ' + str(3 * FEAST) + ' turns') in d, mod_name + ': display at speed 300 names ' + str(3 * FEAST) + ' turns')
    reset([], 100)
    W.fail = 'getSpeedPercent'
    d = mod.getDisplay(u, p)
    check(isinstance(d, UNICODE) and d == str(n) + ' citizens leave for ' + star + ' for good', mod_name + ': display falls back to a unicode text when a lookup fails: ' + str(d))
    reset([], 100)
    d = mod.getDisplay(u, BrokenPlot())
    check(isinstance(d, UNICODE) and len(d) > 10, mod_name + ': display with a plot object without any API is still unicode')
    clean(mod_name + ' getDisplay')
    return mod


say('interpreter: Python ' + sys.version.split(' ')[0])
mods = []
for s in SHIPS:
    mods.append(test_ship(s[0], s[1], s[2], s[3], s[4], s[5], s[6]))

# all six ships stacked in one city of 170: each is tested against the population the earlier ones left behind
say('')
say('== all six seedships in one city of 170 (the DLL re-runs isPossible for every unit before it executes)')
reset([], 100)
p, c = yard_city(0, 170)
left = []
for i in range(len(SHIPS)):
    if mods[i].isPossible(FakeUnit(0), p) is True:
        mods[i].doOutcome(FakeUnit(0), p, -1, -1)
        left.append(SHIPS[i][2])
halls = [s[5] for s in SHIPS if c.buildings.get(W.types[s[5]]) == 1]
check(left == ['Lalande 21185', 'Gliese 1061', 'Luyten\'s Star', 'Wolf 1061', 'Gliese 1002'] and c.pop == 106 and len(halls) == 5,
      'stack of six in a city of 170: Lalande 21185 (170 -> 160), Gliese 1061 (-> 148), Luyten\'s Star (-> 136), Wolf 1061 (-> 122) and Gliese 1002 (-> 106) depart, TRAPPIST-1 is refused (106 is less than 118): ' + ', '.join(left) + ', population ' + str(c.pop))
reset([], 100)
p, c = yard_city(0, 450)
for i in range(len(SHIPS)):
    if mods[i].isPossible(FakeUnit(0), p) is True:
        mods[i].doOutcome(FakeUnit(0), p, -1, -1)
check(c.pop == 450 - 10 - 12 - 12 - 14 - 16 - 18 + 0 and c.pop >= KEEP,
      'stack of six in a city of 450: all depart (82 citizens), ' + str(c.pop) + ' stay')
check(len([s for s in SHIPS if c.buildings.get(W.types[s[5]]) == 1]) == 6, 'and the city holds all six halls')

say('')
n_ok = len([x for x in LINES if x.startswith('  ok')])
if FAIL:
    say('RESULT: ' + str(n_ok) + ' checks ok, ' + str(len(FAIL)) + ' FAILED')
else:
    say('RESULT: all ' + str(n_ok) + ' checks ok')
out = open(HZ_OUT, 'w')
out.write('\n'.join(LINES) + '\n')
out.close()
