# Stub test for the 18 Python blocks embedded in Horizons_QP_CIV4UnitInfos.xml (batch QP, MISSION_HZ_PERFORM).
# This file runs UNCHANGED under the game's own interpreter (python24.dll, Python 2.4.1, no standard library) and under
# Python 3.  It loads each <PythonName>.py the way the DLL does (CvOutcome::compilePython: compile the exact string - no
# trailing newline - execute it as a new module, take isPossible / doOutcome / getDisplay / getAIValue from the module
# dictionary) and calls the functions with fake unit / plot / city / player / team / game objects that have only the
# methods of the real API (anything else is logged and raises).  The expected numbers restate the design; they are
# deliberately NOT imported from the generator.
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

# name suffix, specialist the troupe settles as, culture of a show (Normal speed), performs only in orbital cities
TROUPES = [('BoneFluteBand', None, 30, False), ('EpicSingers', None, 45, False),
           ('ThespianWagon', None, 100, False), ('Troubadours', 'SPECIALIST_ARTIST', 180, False),
           ('CommediaTroupe', 'SPECIALIST_ARTIST', 200, False), ('CircusCaravan', 'SPECIALIST_CELEBRITY', 300, False),
           ('TouringBand', 'SPECIALIST_CELEBRITY', 500, False), ('HologramRevue', 'SPECIALIST_CELEBRITY', 1500, False),
           ('ZeroGAcrobats', 'SPECIALIST_CELEBRITY', 2800, True)]
SPEC_NAME = {'SPECIALIST_ARTIST': 'Artist', 'SPECIALIST_CELEBRITY': 'Celebrity'}
TURNS = 10          # happiness turns at Normal speed
CAP = 3             # resident troupes per city
ATT_CAP = 1         # shows raise the host's extra attitude only while it is below this (review of 2026-11-12: was 2)
SPECIALISTS = ['SPECIALIST_ARTIST', 'SPECIALIST_CELEBRITY']
TERRAINS = ['TERRAIN_GRASSLAND', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
            'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_LUNAR_MARE', 'TERRAIN_MARTIAN_PLAINS', 'TERRAIN_MERCURY',
            'TERRAIN_ASTEROID_SURFACE', 'TERRAIN_TITAN', 'TERRAIN_ORBIT', 'TERRAIN_SUN']
OPEN4 = ['TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE']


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
    i = 40
    for s in SPECIALISTS:
        if s not in missing:
            W.types[s] = i
        i = i + 1
    W.speed = speed
    W.defines = {'TEMP_HAPPY': 1}
    W.players = [FakePlayer(0), FakePlayer(1), FakePlayer(2)]
    W.wars = []
    W.fail = ''
    W.calls = []
    del UNKNOWN[:]
    del TRACE[:]


def broke(name):
    if W.fail == name:
        raise RuntimeError('forced failure in ' + name)


class FakeGC(Strict):
    def getInfoTypeForString(self, name, bHideAssert=False):
        return W.types.get(name, -1)

    def getPlayer(self, i):
        return W.players[i]

    def getTeam(self, i):
        return FakeTeam(i)

    def getGame(self):
        return FakeGame()

    def getGameSpeedInfo(self, i):
        if i != 6:
            W.calls.append('wrong speed type')
        return FakeSpeedInfo()

    def getDefineINT(self, name):
        return W.defines.get(name, 0)


class FakeGame(Strict):
    def getGameSpeedType(self):
        return 6


class FakeSpeedInfo(Strict):
    def getSpeedPercent(self):
        return W.speed


class FakeTeam(Strict):
    def __init__(self, i):
        self.i = i

    def isAtWarWith(self, eTeam):
        return (self.i, eTeam) in W.wars or (eTeam, self.i) in W.wars


class FakePlayer(Strict):
    def __init__(self, i):
        self.i = i
        self.att = {}

    def AI_getAttitudeExtra(self, i):
        return self.att.get(i, 0)

    def AI_changeAttitudeExtra(self, i, n):
        broke('AI_changeAttitudeExtra')
        W.calls.append('attitude ' + str(self.i) + '->' + str(i) + ' ' + str(n))
        self.att[i] = self.att.get(i, 0) + n


class FakeCity(Strict):
    def __init__(self, owner, team):
        self.owner = owner
        self.team = team
        self.npc = False
        self.disorder = False
        self.occupation = False
        self.timer = 0
        self.added = {}
        self.culture = {}

    def getOwner(self):
        return self.owner

    def getTeam(self):
        return self.team

    def isNPC(self):
        return self.npc

    def isDisorder(self):
        return self.disorder or self.occupation

    def isOccupation(self):
        return self.occupation

    def getHappinessTimer(self):
        return self.timer

    def changeHappinessTimer(self, n):
        broke('changeHappinessTimer')
        W.calls.append('timer ' + str(n))
        self.timer = self.timer + n

    def getAddedFreeSpecialistCount(self, i):
        return self.added.get(i, 0)

    def changeFreeSpecialistCount(self, i, n):
        broke('changeFreeSpecialistCount')
        W.calls.append('specialist ' + str(i) + ' ' + str(n))
        self.added[i] = self.added.get(i, 0) + n

    def changeCulture(self, iPlayer, n, bPlots):
        broke('changeCulture')
        W.calls.append('culture ' + str(iPlayer) + ' ' + str(n) + ' ' + str(bPlots))
        self.culture[iPlayer] = self.culture.get(iPlayer, 0) + n


class FakePlot(Strict):
    def __init__(self, terrain, city):
        self.terrain = terrain
        self.city = city

    def getPlotCity(self):
        return self.city

    def getTerrainType(self):
        if self.terrain is None:
            return -1
        return W.types[self.terrain]


class BrokenPlot(Strict):
    pass


class FakeUnit(Strict):
    def __init__(self, owner):
        self.owner = owner

    def getOwner(self):
        return self.owner

    def getTeam(self):
        return self.owner


class FakeTraceback:
    def print_exc(self):
        TRACE.append(1)


ext = ModuleType('CvPythonExtensions')
ext.CyGlobalContext = FakeGC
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


def terrain_of(space):
    if space:
        return 'TERRAIN_CISLUNAR_SPACE'
    return 'TERRAIN_GRASSLAND'


def city_plot(space, owner):
    c = FakeCity(owner, owner)
    return FakePlot(terrain_of(space), c), c


def common(mod, name):
    check(hasattr(mod, 'isPossible') and hasattr(mod, 'doOutcome') and hasattr(mod, 'getDisplay') and hasattr(mod, 'getAIValue'),
          name + ': isPossible, doOutcome, getDisplay, getAIValue defined')
    reset([], 100)
    p, c = city_plot(False, 0)
    v = mod.getAIValue(FakeUnit(0), p)
    check(isinstance(v, int) and v == 0, name + ': getAIValue returns the int 0 (the AI never uses the action anyway)')
    r = mod.isPossible(FakeUnit(0), BrokenPlot())
    check(r is False, name + ': isPossible on an object without any API returns False instead of raising')
    d = mod.getDisplay(FakeUnit(0), BrokenPlot())
    check(isinstance(d, UNICODE) and len(d) > 3, name + ': getDisplay on an object without any API returns a unicode fallback: ' + str(d))
    ok = True
    try:
        mod.doOutcome(FakeUnit(0), BrokenPlot(), -1, -1)
    except:
        ok = False
    check(ok and len(TRACE) == 1, name + ': doOutcome on an object without any API raises nothing and logs once')


def test_home(name, spec, space):
    say('')
    if spec:
        what = 'settles as ' + SPEC_NAME[spec]
    else:
        what = 'leaves no resident'
    say('== ' + name + ' (show at home; ' + what + (space and '; orbital cities only)' or ')'))
    mod = load(name)
    common(mod, name)
    u = FakeUnit(0)
    reset([], 100)
    check(mod.isPossible(u, FakePlot(terrain_of(space), None)) is False, name + ': no city on the plot -> False')
    reset([], 100)
    p, c = city_plot(space, 0)
    r = mod.isPossible(u, p)
    check(r is True, name + ': own city, calm, no running happiness timer -> True')
    clean(name + ' isPossible')
    reset([], 100)
    p, c = city_plot(space, 1)
    check(mod.isPossible(u, p) is False, name + ": another player's city -> False (that is the tour outcome)")
    reset([], 100)
    p, c = city_plot(space, 0)
    c.disorder = True
    check(mod.isPossible(u, p) is False, name + ': own city in disorder (or its owner in anarchy) -> False')
    reset([], 100)
    p, c = city_plot(space, 0)
    c.occupation = True
    check(mod.isPossible(u, p) is False, name + ': own city under occupation -> False')
    reset([], 100)
    p, c = city_plot(space, 0)
    c.timer = 3
    check(mod.isPossible(u, p) is False, name + ': own city already enjoying temporary happiness -> False (one show at a time)')
    for t in TERRAINS:
        reset([], 100)
        c = FakeCity(0, 0)
        r = mod.isPossible(u, FakePlot(t, c))
        want = (not space) or (t in OPEN4)
        check(r == want and isinstance(r, bool), name + ': own city on ' + t + ' -> ' + str(r))
    if space:
        reset([], 100)
        check(mod.isPossible(u, FakePlot(None, FakeCity(0, 0))) is False, name + ': terrain -1 -> False')
        reset(SPECIALISTS, 100)
        W.types = {'TERRAIN_GRASSLAND': 0}
        check(mod.isPossible(u, FakePlot('TERRAIN_GRASSLAND', FakeCity(0, 0))) is False, name + ': space terrains missing from the game -> False')
    # the show
    for speed, turns in ((100, TURNS), (300, 3 * TURNS), (1000, 10 * TURNS), (50, TURNS // 2), (25, 2)):
        reset([], speed)
        p, c = city_plot(space, 0)
        mod.doOutcome(u, p, -1, -1)
        if spec:
            want = ['timer ' + str(turns), 'specialist ' + str(W.types[spec]) + ' 1']
            wadd = {W.types[spec]: 1}
            label = ', one free ' + SPEC_NAME[spec]
        else:
            want = ['timer ' + str(turns)]
            wadd = {}
            label = ', no resident'
        check(W.calls == want and c.timer == turns and c.added == wadd and len(TRACE) == 0,
              name + ': show at speed ' + str(speed) + ' percent -> happiness timer ' + str(turns) + label)
    clean(name + ' doOutcome')
    if spec:
        # ceiling: three resident troupes per city, Artists and Celebrities counted together
        for a, cel, settles in ((2, 1, False), (0, 3, False), (3, 2, False), (1, 1, True), (2, 0, True), (0, 0, True)):
            reset([], 100)
            p, c = city_plot(space, 0)
            c.added = {40: a, 41: cel}
            mod.doOutcome(u, p, -1, -1)
            added = len([x for x in W.calls if x.startswith('specialist')])
            check(added == (settles and 1 or 0) and c.timer == TURNS,
                  name + ': city with ' + str(a) + ' resident Artists and ' + str(cel) + ' Celebrities -> ' + (settles and 'the troupe settles' or 'no new resident, the show still runs'))
            full = a + cel + added >= CAP
            d = mod.getDisplay(u, p)
            check(isinstance(d, UNICODE) and ('already live here' in d) == full and (('resident ' + SPEC_NAME[spec]) in d) == (not full),
                  name + ': display after that show (' + str(a + cel + added) + ' residents): ' + str(d))
    else:
        # an early troupe never adds a resident, whatever the city already has
        for a, cel in ((0, 0), (2, 1)):
            reset([], 100)
            p, c = city_plot(space, 0)
            c.added = {40: a, 41: cel}
            mod.doOutcome(u, p, -1, -1)
            d = mod.getDisplay(u, p)
            check(W.calls == ['timer ' + str(TURNS)] and c.added == {40: a, 41: cel} and isinstance(d, UNICODE)
                  and 'move on' in d and 'resident' not in d,
                  name + ': city with ' + str(a + cel) + ' residents -> no specialist call, display: ' + str(d))
    # a stack of five troupes in one city: one show, four troupes keep their turn (the DLL re-runs isPossible per unit)
    reset([], 100)
    p, c = city_plot(space, 0)
    n = 0
    k = 0
    while k < 5:
        if mod.isPossible(u, p) is True:
            mod.doOutcome(u, p, -1, -1)
            n = n + 1
        k = k + 1
    wadd = {}
    if spec:
        wadd = {W.types[spec]: 1}
    check(n == 1 and c.added == wadd and c.timer == TURNS, name + ': a stack of five in one city -> exactly one performs')
    # missing specialist type, failing API, defensive owner test
    if spec:
        reset([spec], 100)
        p, c = city_plot(space, 0)
        mod.doOutcome(u, p, -1, -1)
        check(c.added == {} and c.timer == TURNS and len(TRACE) == 0, name + ': specialist type missing from the game -> show without a resident, no error')
        reset([], 100)
        W.fail = 'changeFreeSpecialistCount'
    else:
        reset([], 100)
        W.fail = 'changeHappinessTimer'
    p, c = city_plot(space, 0)
    ok = True
    try:
        mod.doOutcome(u, p, -1, -1)
    except:
        ok = False
    check(ok and len(TRACE) == 1, name + ': a failing API call (' + W.fail + ') is caught and logged once, nothing propagates')
    reset([], 100)
    p, c = city_plot(space, 1)
    mod.doOutcome(u, p, -1, -1)
    check(W.calls == [] and len(TRACE) == 0, name + ": doOutcome in another player's city changes nothing")
    reset([], 100)
    p, c = city_plot(space, 0)
    d = mod.getDisplay(u, p)
    if spec:
        tail = 'resident ' + SPEC_NAME[spec]
    else:
        tail = 'move on to the next town'
    check(isinstance(d, UNICODE) and ('+1 happiness for ' + str(TURNS) + ' turns') in d and tail in d, name + ': display: ' + str(d))
    clean(name + ' getDisplay')
    return mod


def test_tour(name, culture, space):
    say('')
    say('== ' + name + ' (show on tour; ' + str(culture) + ' culture for the host' + (space and '; orbital cities only)' or ')'))
    mod = load(name)
    common(mod, name)
    u = FakeUnit(0)
    reset([], 100)
    check(mod.isPossible(u, FakePlot(terrain_of(space), None)) is False, name + ': no city on the plot -> False')
    reset([], 100)
    p, c = city_plot(space, 0)
    check(mod.isPossible(u, p) is False, name + ': own city -> False (that is the home outcome)')
    reset([], 100)
    p, c = city_plot(space, 1)
    check(mod.isPossible(u, p) is True, name + ': city of a civilization at peace, calm, no timer -> True')
    clean(name + ' isPossible')
    reset([], 100)
    p, c = city_plot(space, 1)
    c.npc = True
    check(mod.isPossible(u, p) is False, name + ': NPC (barbarian) city -> False')
    reset([], 100)
    W.wars = [(0, 1)]
    p, c = city_plot(space, 1)
    check(mod.isPossible(u, p) is False, name + ': city of a civilization at war with us -> False')
    reset([], 100)
    W.wars = [(0, 2)]
    p, c = city_plot(space, 1)
    check(mod.isPossible(u, p) is True, name + ': at war with somebody else only -> True')
    reset([], 100)
    p, c = city_plot(space, 1)
    c.disorder = True
    check(mod.isPossible(u, p) is False, name + ': host city in disorder -> False')
    reset([], 100)
    p, c = city_plot(space, 1)
    c.occupation = True
    check(mod.isPossible(u, p) is False, name + ': host city under occupation -> False')
    reset([], 100)
    p, c = city_plot(space, 1)
    c.timer = 1
    check(mod.isPossible(u, p) is False, name + ': host city already enjoying temporary happiness -> False (one show at a time)')
    for t in TERRAINS:
        reset([], 100)
        r = mod.isPossible(u, FakePlot(t, FakeCity(1, 1)))
        want = (not space) or (t in OPEN4)
        check(r == want and isinstance(r, bool), name + ': foreign city on ' + t + ' -> ' + str(r))
    # the show
    for speed, turns in ((100, TURNS), (300, 3 * TURNS), (25, 2)):
        reset([], speed)
        p, c = city_plot(space, 1)
        mod.doOutcome(u, p, -1, -1)
        cult = culture * speed // 100
        want = ['culture 1 ' + str(cult) + ' True', 'timer ' + str(turns), 'attitude 1->0 1']
        check(W.calls == want and c.culture == {1: cult} and c.timer == turns and W.players[1].att == {0: 1} and W.players[0].att == {}
              and W.players[2].att == {} and len(TRACE) == 0,
              name + ': show at speed ' + str(speed) + ' percent -> ' + str(cult) + ' culture on the HOST\'s account, timer ' + str(turns) + ', host likes us +1')
    clean(name + ' doOutcome')
    # the attitude ceiling
    for start in (0, 1, 2, 5, -3, -1):
        end = start
        if ATT_CAP > start:
            end = start + 1
        reset([], 100)
        W.players[1].att = {0: start}
        p, c = city_plot(space, 1)
        mod.doOutcome(u, p, -1, -1)
        check(W.players[1].att == {0: end} and c.culture == {1: culture}, name + ': host attitude extra ' + str(start) + ' -> ' + str(end) + ' (culture still given)')
        d = mod.getDisplay(u, FakePlot(terrain_of(space), FakeCity(1, 1)))
        check(isinstance(d, UNICODE) and (end >= ATT_CAP) == ('cannot raise' in d), name + ': display then: ' + str(d))
    # a stack of five in one host city, then a tour of three of the host's cities
    reset([], 100)
    p, c = city_plot(space, 1)
    n = 0
    k = 0
    while k < 5:
        if mod.isPossible(u, p) is True:
            mod.doOutcome(u, p, -1, -1)
            n = n + 1
        k = k + 1
    check(n == 1 and c.culture == {1: culture} and W.players[1].att == {0: 1}, name + ': a stack of five in one host city -> exactly one performs')
    reset([], 100)
    cities = [FakeCity(1, 1), FakeCity(1, 1), FakeCity(1, 1)]
    for c in cities:
        p = FakePlot(terrain_of(space), c)
        if mod.isPossible(u, p) is True:
            mod.doOutcome(u, p, -1, -1)
    check(W.players[1].att == {0: ATT_CAP} and len([c for c in cities if c.culture == {1: culture}]) == 3,
          name + ': three shows in three cities of one host -> attitude stops at +' + str(ATT_CAP) + ', every city gets its culture')
    # failing API, defensive owner test
    reset([], 100)
    W.fail = 'changeCulture'
    p, c = city_plot(space, 1)
    ok = True
    try:
        mod.doOutcome(u, p, -1, -1)
    except:
        ok = False
    check(ok and len(TRACE) == 1, name + ': a failing API call is caught and logged once, nothing propagates')
    reset([], 100)
    p, c = city_plot(space, 0)
    mod.doOutcome(u, p, -1, -1)
    check(W.calls == [] and len(TRACE) == 0, name + ': doOutcome in our own city changes nothing')
    reset([], 100)
    d = mod.getDisplay(u, FakePlot(terrain_of(space), FakeCity(1, 1)))
    check(isinstance(d, UNICODE) and (str(culture) + ' culture') in d and ('+1 happiness for ' + str(TURNS) + ' turns') in d and 'rises by 1' in d,
          name + ': display: ' + str(d))
    clean(name + ' getDisplay')
    return mod


def test_pair(home, tour, name, space):
    say('')
    say('== ' + name + ': home and tour split every city plot between them')
    u = FakeUnit(0)
    for owner, npc, war, want in ((0, False, False, 'home'), (1, False, False, 'tour'), (2, False, False, 'tour'),
                                  (1, True, False, 'none'), (1, False, True, 'none')):
        reset([], 100)
        if war:
            W.wars = [(0, owner)]
        c = FakeCity(owner, owner)
        c.npc = npc
        p = FakePlot(terrain_of(space), c)
        got = 'none'
        h = home.isPossible(u, p)
        t = tour.isPossible(u, p)
        if h and t:
            got = 'both'
        elif h:
            got = 'home'
        elif t:
            got = 'tour'
        check(got == want, name + ': city of player ' + str(owner) + (npc and ' (NPC)' or '') + (war and ' (at war)' or '') + ' -> ' + got)


say('interpreter: Python ' + sys.version.split(' ')[0])
for t in TROUPES:
    h = test_home('HzQpHome' + t[0], t[1], t[3])
    r = test_tour('HzQpTour' + t[0], t[2], t[3])
    test_pair(h, r, t[0], t[3])
say('')
n_ok = len([x for x in LINES if x.startswith('  ok')])
if FAIL:
    say('RESULT: ' + str(n_ok) + ' checks ok, ' + str(len(FAIL)) + ' FAILED')
else:
    say('RESULT: all ' + str(n_ok) + ' checks ok')
out = open(HZ_OUT, 'w')
out.write('\n'.join(LINES) + '\n')
out.close()
