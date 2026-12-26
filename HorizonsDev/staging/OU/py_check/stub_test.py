# Stub test for the Python blocks embedded in Horizons_OU_CIV4UnitInfos.xml.
# This file runs UNCHANGED under the game's own interpreter (python24.dll, Python 2.4.1, no standard library) and
# under Python 3.  It loads each <PythonName>.py the way the DLL does (CvOutcome::compilePython: compile the exact
# string - no trailing newline - then execute it as a new module and pick isPossible / doOutcome / getDisplay /
# getAIValue out of the module dictionary) and calls the functions with fake unit / plot / city / player objects.
# The expectations below restate the staged design (and, for the historical variant, the original brief); they are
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
TERRAINS = ['TERRAIN_GRASS', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
            'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_LUNAR_MARE', 'TERRAIN_MARTIAN_PLAINS', 'TERRAIN_MERCURY',
            'TERRAIN_ASTEROID_SURFACE', 'TERRAIN_TITAN', 'TERRAIN_ORBIT', 'TERRAIN_SUN']
OPEN3 = ['TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM']
OPEN4 = OPEN3 + ['TERRAIN_TRANSNEPTUNIAN_SPACE']
B1 = ['BUILDING_HZ_BERNAL_SPHERE']
B4 = B1 + ['BUILDING_HZ_STANFORD_TORUS', 'BUILDING_HZ_SLAG_SHIELD_SHELL', 'BUILDING_HZ_RADIATOR_VANE_ARRAY']
B8 = B4 + ['BUILDING_HZ_CYLINDER_ARCHIPELAGO', 'BUILDING_HZ_COMET_CISTERN', 'BUILDING_HZ_SPINDLE_WORKSHOPS', 'BUILDING_HZ_RING_COLLEGES']
B12 = B8 + ['BUILDING_HZ_RING_BAZAAR', 'BUILDING_HZ_ZERO_G_ASSEMBLY_HALLS', 'BUILDING_HZ_FREEFALL_INSTITUTES', 'BUILDING_HZ_INTER_HABITAT_EXCHANGE']
# which head-start table the staged files were generated with (gen_ou.py writes variant.txt):
#   shift = the STAGED table (coordinator's decisions, 2026-11-12): 4 / 8 / 12 buildings, population 20 / 50 / 100
#   brief = the original table of the OU brief (gen_ou.py --brief): 1 / 4 / 8 buildings, population 6 / 15 / 30
f = open(HZ_DIR + '/variant.txt', 'r')
VARIANT = f.read().strip()
f.close()
if VARIANT == 'shift':
    SEEDS = [('HzSeedHabitat', OPEN3, 20, B4), ('HzSeedArk', OPEN4, 50, B8), ('HzSeedSwarm', OPEN4, 100, B12)]
elif VARIANT == 'brief':
    SEEDS = [('HzSeedHabitat', OPEN3, 6, B1), ('HzSeedArk', OPEN4, 15, B4), ('HzSeedSwarm', OPEN4, 30, B8)]
else:
    SEEDS = []
    LINES.append('  FAIL  variant.txt names an unknown head-start table: ' + VARIANT)
    FAIL.append('variant')
LINERS = [('HzLinerEmigrant', 3), ('HzLinerExodus', 10)]


def reset(missing):
    W.types = {}
    i = 0
    for t in TERRAINS:
        W.types[t] = i
        i += 1
    i = 500
    for b in B12 + ['BUILDING_SPACE_COLONY_DEEP_SPACE']:
        if b not in missing:
            W.types[b] = i
        i += 1
    W.players = [FakePlayer(0), FakePlayer(1)]
    W.can_found = True
    W.found_works = True
    W.start_pop = 1
    W.free = []
    W.fail_change = False
    W.calls = []
    del UNKNOWN[:]
    del TRACE[:]


class FakeGC(Strict):
    def getInfoTypeForString(self, name, bHideAssert=False):
        return W.types.get(name, -1)

    def getPlayer(self, i):
        return W.players[i]


class FakePlayer(Strict):
    def __init__(self, i):
        self.i = i
        self.n = 3

    def canFound(self, x, y):
        W.calls.append('canFound')
        p = W.plot
        return W.can_found and p.city is None and x == p.x and y == p.y

    def found(self, x, y):
        W.calls.append('found')
        p = W.plot
        if not W.found_works or not self.canFound(x, y):
            return
        c = FakeCity(self.i, W.start_pop)
        for b in W.free:
            c.b.append(W.types[b])
        p.city = c
        self.n += 1

    def getNumCities(self):
        return self.n


class FakePlot(Strict):
    def __init__(self, terrain):
        self.x = 17
        self.y = 23
        self.terrain = terrain
        self.city = None

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    def getTerrainType(self):
        if self.terrain is None:
            return -1
        return W.types[self.terrain]

    def getPlotCity(self):
        return self.city


class BrokenPlot(Strict):
    pass


class FakeCity(Strict):
    def __init__(self, owner, pop):
        self.owner = owner
        self.pop = pop
        self.b = []
        self.disorder = False
        self.occupation = False
        self.food = 100000      # food yield of the city; every citizen of the fake eats 4

    def getOwner(self):
        return self.owner

    def foodConsumption(self, bNoAngry, iExtra):
        W.calls.append('foodConsumption %s %d' % (bNoAngry, iExtra))
        return (self.pop + iExtra) * 4

    def getYieldRate(self, eYield):
        W.calls.append('getYieldRate %d' % eYield)
        return self.food

    def getPopulation(self):
        return self.pop

    def setPopulation(self, n):
        W.calls.append('setPopulation %d' % n)
        self.pop = n

    def hasBuilding(self, i):
        if i in self.b:
            return 1
        return 0

    def changeHasBuilding(self, i, bNew):
        W.calls.append('changeHasBuilding %d' % i)
        if W.fail_change:
            raise RuntimeError('forced failure')
        if bNew and i not in self.b:
            self.b.append(i)

    def isDisorder(self):
        return self.disorder or self.occupation

    def isOccupation(self):
        return self.occupation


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
    return mod, src


def names(city):
    out = []
    for i in city.b:
        for k in W.types:
            if W.types[k] == i:
                out.append(k)
    return out


def clean(what):
    check(len(UNKNOWN) == 0, what + ': only API names of the fakes were used' + (UNKNOWN and (' ' + ','.join(UNKNOWN)) or ''))


def test_common(mod, name, has_do):
    check(hasattr(mod, 'isPossible') and hasattr(mod, 'getDisplay') and hasattr(mod, 'getAIValue'), name + ': isPossible, getDisplay, getAIValue defined')
    check(hasattr(mod, 'doOutcome') == has_do, name + ': doOutcome ' + (has_do and 'defined' or 'absent (the effect is the XML iPopulationBoost)'))
    reset([])
    W.plot = FakePlot('TERRAIN_CISLUNAR_SPACE')
    d = mod.getDisplay(FakeUnit(0), W.plot)
    check(isinstance(d, UNICODE) and len(d) > 10, name + ': getDisplay returns a unicode string: ' + str(d))
    v = mod.getAIValue(FakeUnit(0), W.plot)
    check(isinstance(v, int) and v > 0, name + ': getAIValue returns a positive int: %d' % v)
    r = mod.isPossible(FakeUnit(0), BrokenPlot())
    check(r is False, name + ': isPossible on an object without any API returns False instead of raising')


def test_seed(name, allowed, pop, blds):
    say('')
    say('== ' + name + ' (seed ship: ' + str(pop) + ' population, ' + str(len(blds)) + ' buildings)')
    mod, src = load(name)
    test_common(mod, name, True)
    u = FakeUnit(0)
    for t in TERRAINS:
        reset([])
        W.plot = FakePlot(t)
        r = mod.isPossible(u, W.plot)
        check(r == (t in allowed) and isinstance(r, bool), name + ': isPossible on ' + t + ' with canFound true -> ' + str(r))
        clean(name + ' isPossible ' + t)
    reset([])
    W.plot = FakePlot(allowed[0])
    W.can_found = False
    check(mod.isPossible(u, W.plot) is False, name + ': isPossible false where the player cannot found')
    reset([])
    W.plot = FakePlot(None)
    check(mod.isPossible(u, W.plot) is False, name + ': isPossible false for terrain -1')
    reset(OPEN4)                # terrain types missing from the game: -1 must never match
    W.plot = FakePlot('TERRAIN_GRASS')
    check(mod.isPossible(u, W.plot) is False, name + ': isPossible false when the space terrains do not exist')

    reset([])
    W.plot = FakePlot(allowed[0])
    r = mod.doOutcome(u, W.plot, -1, -1)
    c = W.plot.city
    check(r is None and c is not None and c.pop == pop and names(c) == blds, name + ': doOutcome founds, population %d, buildings in order' % pop)
    check(len(TRACE) == 0, name + ': no exception inside doOutcome')
    clean(name + ' doOutcome')

    reset(blds)                 # every head-start building missing
    W.plot = FakePlot(allowed[0])
    mod.doOutcome(u, W.plot, -1, -1)
    c = W.plot.city
    check(c is not None and c.pop == pop and c.b == [] and len(TRACE) == 0, name + ': all buildings missing -> city of %d, no building, no error' % pop)

    reset(blds[-1:])            # only the last one missing
    W.plot = FakePlot(allowed[0])
    mod.doOutcome(u, W.plot, -1, -1)
    c = W.plot.city
    check(c is not None and names(c) == blds[:-1] and len(TRACE) == 0, name + ': last building missing -> the other %d are added' % (len(blds) - 1))

    reset([])                   # the city already got the first building while it was founded (NewCityFree)
    W.free = blds[:1]
    W.plot = FakePlot(allowed[0])
    mod.doOutcome(u, W.plot, -1, -1)
    c = W.plot.city
    n = len([x for x in W.calls if x.startswith('changeHasBuilding')])
    check(names(c) == blds and n == len(blds) - 1, name + ': a building the city already has is not added again (%d calls)' % n)

    reset([])                   # start population already above the head start
    W.start_pop = pop + 2
    W.plot = FakePlot(allowed[0])
    mod.doOutcome(u, W.plot, -1, -1)
    c = W.plot.city
    check(c.pop == pop + 2 and len([x for x in W.calls if x.startswith('setPopulation')]) == 0, name + ': a larger start population is not reduced')

    reset([])                   # found() refuses silently, empty plot
    W.found_works = False
    W.plot = FakePlot(allowed[0])
    r = mod.doOutcome(u, W.plot, -1, -1)
    check(r is None and W.plot.city is None and len(TRACE) == 0 and W.calls == ['found'], name + ': found refuses, no city -> nothing else is called, no error')

    reset([])                   # found() refuses and an own city already stands there
    W.found_works = False
    W.plot = FakePlot(allowed[0])
    old = FakeCity(0, 2)
    W.plot.city = old
    mod.doOutcome(u, W.plot, -1, -1)
    check(old.pop == 2 and old.b == [] and len(TRACE) == 0, name + ': found refuses on an existing own city -> that city is not touched')

    reset([])                   # an API call fails inside doOutcome
    W.fail_change = True
    W.plot = FakePlot(allowed[0])
    ok = True
    try:
        mod.doOutcome(u, W.plot, -1, -1)
    except:
        ok = False
    check(ok and len(TRACE) == 1 and W.plot.city is not None and W.plot.city.pop == pop, name + ': a failing API call is caught and logged once, nothing propagates')


def test_liner(name, pop):
    say('')
    say('== ' + name + ' (liner: +' + str(pop) + ' population by iPopulationBoost)')
    mod, src = load(name)
    test_common(mod, name, False)
    u = FakeUnit(0)
    reset([])
    W.plot = FakePlot('TERRAIN_CISLUNAR_SPACE')
    check(mod.isPossible(u, W.plot) is False, name + ': no city on the plot -> False')
    clean(name + ' no city')
    for t in TERRAINS:
        reset([])
        W.plot = FakePlot(t)
        W.plot.city = FakeCity(0, 9)
        r = mod.isPossible(u, W.plot)
        check(r == (t in OPEN4) and isinstance(r, bool), name + ': own city on ' + t + ' -> ' + str(r))
        clean(name + ' ' + t)
    reset([])
    W.plot = FakePlot('TERRAIN_INNER_SOLAR_SYSTEM')
    W.plot.city = FakeCity(1, 9)
    check(mod.isPossible(u, W.plot) is False, name + ": another player's city -> False")
    reset([])
    W.plot = FakePlot('TERRAIN_INNER_SOLAR_SYSTEM')
    W.plot.city = FakeCity(0, 9)
    W.plot.city.disorder = True
    check(mod.isPossible(u, W.plot) is False, name + ': own city in disorder -> False')
    reset([])
    W.plot = FakePlot('TERRAIN_INNER_SOLAR_SYSTEM')
    W.plot.city = FakeCity(0, 9)
    W.plot.city.occupation = True
    check(mod.isPossible(u, W.plot) is False, name + ': own city under occupation -> False')
    reset([])                   # food ceiling (review of 2026-11-12): the city must be able to feed the newcomers
    W.plot = FakePlot('TERRAIN_INNER_SOLAR_SYSTEM')
    W.plot.city = FakeCity(0, 9)
    W.plot.city.food = (9 + pop) * 4
    r = mod.isPossible(u, W.plot)
    check(r is True and ('foodConsumption False %d' % pop) in W.calls and 'getYieldRate 0' in W.calls,
          name + ': city with exactly the food for %d more -> True; asked foodConsumption(False, %d) and getYieldRate(0)' % (pop, pop))
    clean(name + ' food test')
    reset([])
    W.plot = FakePlot('TERRAIN_INNER_SOLAR_SYSTEM')
    W.plot.city = FakeCity(0, 9)
    W.plot.city.food = (9 + pop) * 4 - 1
    check(mod.isPossible(u, W.plot) is False, name + ': city one food short of feeding %d more -> False' % pop)
    reset([])                   # a stack of liners: each is tested against the population the earlier ones left behind
    W.plot = FakePlot('TERRAIN_INNER_SOLAR_SYSTEM')
    c = FakeCity(0, 9)
    c.food = (9 + 2 * pop) * 4 + 3
    W.plot.city = c
    n = 0
    while n < 5 and mod.isPossible(u, W.plot) is True:
        c.pop = c.pop + pop     # what the DLL's iPopulationBoost does after a True
        n = n + 1
    check(n == 2 and c.pop == 9 + 2 * pop, name + ': of a stack of five, exactly two unload in a city with food for two loads')
    reset([])
    W.plot = FakePlot(None)
    W.plot.city = FakeCity(0, 9)
    check(mod.isPossible(u, W.plot) is False, name + ': terrain -1 -> False')
    reset(OPEN4)
    W.plot = FakePlot('TERRAIN_GRASS')
    W.plot.city = FakeCity(0, 9)
    check(mod.isPossible(u, W.plot) is False, name + ': space terrains missing from the game -> False')
    d = mod.getDisplay(u, W.plot)
    check(d.startswith(UNICODE(str(pop)) + UNICODE(' population')), name + ': display text names %d population' % pop)


say('interpreter: Python ' + sys.version.split(' ')[0])
say('head-start table: ' + VARIANT)
for s in SEEDS:
    test_seed(s[0], s[1], s[2], s[3])
for l in LINERS:
    test_liner(l[0], l[1])
say('')
n_ok = len([x for x in LINES if x.startswith('  ok')])
if FAIL:
    say('RESULT: %d checks ok, %d FAILED' % (n_ok, len(FAIL)))
else:
    say('RESULT: all %d checks ok' % n_ok)
out = open(HZ_OUT, 'w')
out.write('\n'.join(LINES) + '\n')
out.close()
