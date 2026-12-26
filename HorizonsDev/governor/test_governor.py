# Offline test of CityGovernor.py. Runs UNCHANGED under the game's own interpreter (python24.dll, Python 2.4.1, no
# standard library) and under Python 3:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\BA\_work\py_check\run_py24.ps1
#       -Script <HZ>\governor\test_governor.py -Dir <HZ> -Out <result file>
#   python test_governor.py <HZ> <result file>
# The engine is faked with classes that have ONLY the methods the governor may call (an unknown one raises), and the
# fake canConstruct follows CvCity::canConstruct / CvPlayer::canConstructInternal as read in the engine source:
# techs (PrereqTech + TechTypes list), in-city prerequisites = ALL, OR prerequisites = ONE, other blockers.
# The test world copies the shape of the Delta Assembler's real requirements (Regular_CIV4BuildingInfos.xml).
import sys

if 'HZ_DIR' not in globals():
    HZ_DIR = sys.argv[1]
    HZ_OUT = sys.argv[2]

ModuleType = type(sys)
try:
    xrange
    XRANGE = xrange
except NameError:
    XRANGE = range

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok, detail))

# ------------------------------------------------------------------ fake engine

TECHS_KNOWN = {}


class BuildingInfo:
    def __init__(self, sType, food=0, prod=0, comm=None, kept=0, happy=0, health=0,
                 incity=None, ors=None, techs=None, turns=3, blocked=False):
        self.sType = sType
        self.food = food
        self.prod = prod
        self.comm = comm or [0, 0, 0, 0]
        self.kept = kept
        self.happy = happy
        self.health = health
        self.incity = incity or []
        self.ors = ors or []
        self.techs = techs or []
        self.turns = turns
        self.blocked = blocked   # a resource / power / population blocker buildings cannot fix
        self.techProd = {}       # tech -> extra hammers once the team knows it (TechYieldChanges)
        self.yieldMod = [0, 0, 0]
        self.capital = False     # bCapital: the Palace

    def isCapital(self):
        return self.capital

    def getYieldChange(self, i):
        return [self.food, self.prod, 0][i]

    def getYieldPerPopChange(self, i):
        return 0

    def getYieldModifier(self, i):
        return self.yieldMod[i]

    def getCommerceModifier(self, i):
        return 0

    def getCommercePerPopChange(self, i):
        return 0

    def getFoodKept(self):
        return self.kept

    def getHappiness(self):
        return self.happy

    def getHealth(self):
        return self.health

    def getCommerceChange(self, i):
        return self.comm[i]

    def getNumPrereqInCityBuildings(self):
        return len(self.incity)

    def getPrereqInCityBuilding(self, i):
        return B[self.incity[i]]

    def getNumPrereqOrBuilding(self):
        return len(self.ors)

    def getPrereqOrBuilding(self, i):
        return B[self.ors[i]]

    def getDescription(self):
        return self.sType.replace("BUILDING_", "").replace("_", " ").title()

    def getType(self):
        return self.sType

    def getButton(self):
        return "Art/" + self.sType + ".dds"


INFOS = []
B = {}


def addB(info):
    B[info.sType] = len(INFOS)
    INFOS.append(info)


def resetWorld(bUbiquitous):
    del INFOS[:]
    B.clear()
    if 'gov' in globals():
        gov.resetCaches()
    TECHS_KNOWN.clear()
    TECHS_KNOWN["TECH_ARC"] = True
    TECHS_KNOWN["TECH_UBIQUITOUS"] = bUbiquitous
    TECHS_KNOWN["TECH_NANO"] = False
    TECHS_KNOWN["TECH_THEOLOGY"] = False
    addB(BuildingInfo("BUILDING_GRANARY", food=1, kept=25, turns=4))
    addB(BuildingInfo("BUILDING_MONUMENT", comm=[0, 0, 2, 0], turns=2))
    addB(BuildingInfo("BUILDING_SMITH", prod=2, turns=2))
    addB(BuildingInfo("BUILDING_EPSILON_ASSEMBLER", prod=10, turns=5))
    addB(BuildingInfo("BUILDING_FACIAL_RECOGNITION_SOFTWARE", turns=2))
    addB(BuildingInfo("BUILDING_FACTORY_EXOSKELETONS", prod=3, incity=["BUILDING_SMITH"], turns=3))
    addB(BuildingInfo("BUILDING_NANOTECH_COMPLEX", prod=8, techs=["TECH_NANO"], turns=3))
    addB(BuildingInfo("BUILDING_DELTA_ASSEMBLER", prod=35, comm=[-10, 0, 0, 0],
                      incity=["BUILDING_EPSILON_ASSEMBLER", "BUILDING_FACIAL_RECOGNITION_SOFTWARE"],
                      ors=["BUILDING_FACTORY_EXOSKELETONS", "BUILDING_NANOTECH_COMPLEX"],
                      techs=["TECH_ARC", "TECH_UBIQUITOUS"], turns=10))
    addB(BuildingInfo("BUILDING_TEMPLE", happy=3, techs=["TECH_THEOLOGY"], turns=2))
    addB(BuildingInfo("BUILDING_SPRING_FED_BATHS", food=10, blocked=True, turns=2))


def techsOk(info):
    for t in info.techs:
        if not TECHS_KNOWN.get(t):
            return False
    return True


class City:
    def __init__(self, cid, name, pop=5):
        self.cid = cid
        self.name = name
        self.pop = pop
        self.built = {}
        self.queue = []
        self.automated = False
        self.pushes = []
        self.automationSets = []
        self.prodRate = 30       # hammers per turn; 20 or more = no small-city weighting

    # ---- methods the governor may call
    def getOwner(self):
        return 0

    def getID(self):
        return self.cid

    def getFirstBuildingOrder(self, i):
        if i in self.queue:
            return self.queue.index(i)
        return -1

    def getNumBuildings(self):
        return len(self.built)

    # what the engine reports for one building in this city (CvCity::getBaseYieldRateFromBuilding100 and friends)
    def getBaseYieldRateFromBuilding100(self, iY, i):
        info = INFOS[i]
        v = [info.food, info.prod, 0][iY] * 100
        if iY == 1:
            for t in info.techProd:
                if TECHS_KNOWN.get(t):
                    v += info.techProd[t] * 100
        return v

    def getBuildingHappiness(self, i):
        return INFOS[i].happy

    def getBuildingHealth(self, i):
        return INFOS[i].health

    def getYieldRate(self, iY):
        return [12, self.prodRate, 8][iY]

    def getPlotYield(self, iY):
        return [10, self.prodRate, 8][iY]

    def getTradeYield(self, iY):
        return 0

    def getBaseCommerceRate(self, iC):
        return 10

    def getProductionBuilding(self):
        if self.queue:
            return self.queue[0]
        return -1

    def getName(self):
        return self.name

    def getX(self):
        return 3

    def getY(self):
        return 4

    def getPopulation(self):
        return self.pop

    def hasBuilding(self, i):
        return int(i in self.built)

    def isActiveBuilding(self, i):
        return i in self.built

    def isProduction(self):
        return len(self.queue) > 0

    def isProductionAutomated(self):
        return self.automated

    def setProductionAutomated(self, b):
        self.automated = b
        self.automationSets.append(b)

    def getBuildingProductionTurnsLeft(self, i, iNum):
        return INFOS[i].turns

    def canConstruct(self, i, bContinue, bTestVisible, bIgnoreCost):
        info = INFOS[i]
        if i in self.built or i in self.queue or not techsOk(info) or info.blocked:
            return False
        for p in info.incity:
            if B[p] not in self.built:
                return False
        if info.ors:
            for p in info.ors:
                if B[p] in self.built:
                    return True
            return False
        return True

    def getOrderQueueLength(self):
        return len(self.queue)

    def pushOrder(self, eOrder, iData1, iData2, bSave, bPop, bAppend, bForce):
        self.pushes.append(iData1)
        if eOrder == 1 and (self.canConstruct(iData1, False, False, False) or bForce):
            if bAppend:
                self.queue.append(iData1)
            else:
                self.queue.insert(0, iData1)

    # ---- test helpers (not engine methods; the governor must not call them)
    def t_finish(self):
        i = self.queue.pop(0)
        self.built[i] = 1
        return i


class Player:
    def __init__(self, cities):
        self.cityList = cities

    def isHuman(self):
        return True

    def getTeam(self):
        return 0

    def cities(self):
        return list(self.cityList)

    def canConstruct(self, i, bContinue, bTestVisible, bIgnoreCost):
        return techsOk(INFOS[i])


class Team:
    def isObsoleteBuilding(self, i):
        return False

    def getBuildingCommerceTechChange(self, iC, i):
        return 0


class Game:
    def getGameTurn(self):
        return WORLD["turn"]

    def isNetworkMultiPlayer(self):
        return False

    def getActivePlayer(self):
        return 0


WORLD = {"player": None, "turn": 7}


class GlobalContext:
    def getPlayer(self, i):
        return WORLD["player"]

    def getTeam(self, i):
        return Team()

    def getGame(self):
        return Game()

    def getBuildingInfo(self, i):
        return INFOS[i]

    def getNumBuildingInfos(self):
        return len(INFOS)

    def getInfoTypeForString(self, s):
        return B.get(s, -1)


class Enum:
    pass


ext = ModuleType("CvPythonExtensions")
ext.CyGlobalContext = GlobalContext
ext.YieldTypes = Enum()
ext.YieldTypes.YIELD_FOOD = 0
ext.YieldTypes.YIELD_PRODUCTION = 1
ext.YieldTypes.YIELD_COMMERCE = 2
ext.CommerceTypes = Enum()
ext.CommerceTypes.NUM_COMMERCE_TYPES = 4
ext.CommerceTypes.COMMERCE_GOLD = 0
ext.CommerceTypes.COMMERCE_CULTURE = 2
ext.OrderTypes = Enum()
ext.OrderTypes.ORDER_CONSTRUCT = 1
CLEARS = []


class Interface:
    def clearSelectedCities(self):
        CLEARS.append(1)


ext.CyInterface = Interface
ext.WidgetTypes = Enum()
ext.WidgetTypes.WIDGET_GENERAL = 0
ext.FontTypes = Enum()
ext.FontTypes.GAME_FONT = 0
ext.PanelStyles = Enum()
ext.PanelStyles.PANEL_STYLE_MAIN_BLACK25 = 0
sys.modules["CvPythonExtensions"] = ext

MESSAGES = []
cvutil = ModuleType("CvUtil")


def sendMessage(szTxt, iPlayer=None, iTime=16, szIcon=None, eColor=-1, iMapX=-1, iMapY=-1, bOffArrow=False, bOnArrow=False):
    MESSAGES.append(szTxt)


cvutil.sendMessage = sendMessage
sys.modules["CvUtil"] = cvutil

SD = {}
sdtk = ModuleType("SdToolKit")


def sdObjectExists(mod, obj):
    return (mod, obj.cid) in SD


def sdObjectInit(mod, obj, d):
    SD[(mod, obj.cid)] = d


def sdObjectGetVal(mod, obj, var):
    d = SD.get((mod, obj.cid))
    if d is None:
        return None
    return d.get(var)


def sdObjectSetVal(mod, obj, var, val):
    d = SD.get((mod, obj.cid))
    if d is None:
        return False
    d[var] = val
    return True


def sdObjectGetDict(mod, obj):
    return SD.get((mod, obj.cid), {})


def sdObjectSetDict(mod, obj, d):
    SD[(mod, obj.cid)] = d


def sdObjectWipe(mod, obj):
    if (mod, obj.cid) in SD:
        del SD[(mod, obj.cid)]
        return True
    return False


sdtk.sdObjectGetDict = sdObjectGetDict
sdtk.sdObjectSetDict = sdObjectSetDict
sdtk.sdObjectWipe = sdObjectWipe
sdtk.sdObjectExists = sdObjectExists
sdtk.sdObjectInit = sdObjectInit
sdtk.sdObjectGetVal = sdObjectGetVal
sdtk.sdObjectSetVal = sdObjectSetVal
sys.modules["SdToolKit"] = sdtk

LOG = []
sp = ModuleType("SystemPaths")
sp.modDir = HZ_DIR + "/governor/testout"
sys.modules["SystemPaths"] = sp

try:
    import traceback
except ImportError:
    tb = ModuleType("traceback")
    tb.format_exc = lambda: "(no traceback module in the bare interpreter)"
    sys.modules["traceback"] = tb

# ------------------------------------------------------------------ load the governor

path = HZ_DIR + "/governor/CityGovernor.py"
src = open(path).read().replace("\r\n", "\n")
code = compile(src, path, "exec")
gov = ModuleType("CityGovernor")
gov.__dict__["xrange"] = XRANGE
exec(code, gov.__dict__)
LOGFILE = gov._logFile()
try:
    open(LOGFILE, "w").close()
except:
    pass


def readLog():
    try:
        return open(LOGFILE).read()
    except:
        return ""


def names(lst):
    return [INFOS[i].sType for i in lst]

# ------------------------------------------------------------------ A-D: MODE_AUTO (the v2 behaviour)
# ------------------------------------------------------------------ A: the Delta Assembler path, all techs known

gov.MODE_AUTO = True

resetWorld(True)
a = City(1, "Portland")
WORLD["player"] = Player([a])
SD.clear()
del MESSAGES[:]
gov.runPlayerTurn(0)
check("A1 an idle city gets a building", a.isProduction(), str(names(a.queue)))
check("A2 first step toward the Delta Assembler is the Epsilon Assembler",
      names(a.queue) == ["BUILDING_EPSILON_ASSEMBLER"], str(names(a.queue)))
check("A3 Delta Assembler committed as the target", SD.get(("CityGovernor", 1), {}).get("target") == "BUILDING_DELTA_ASSEMBLER",
      str(SD.get(("CityGovernor", 1))))
check("A4 on-screen message shows the whole path",
      len(MESSAGES) == 1 and "Delta Assembler" in MESSAGES[0] and "->" in MESSAGES[0], str(MESSAGES))
order = []
for n in XRANGE(12):
    if a.isProduction():
        order.append(INFOS[a.t_finish()].sType)
    gov.runPlayerTurn(0)
iDelta = B["BUILDING_DELTA_ASSEMBLER"]
check("A5 the Delta Assembler gets built", iDelta in a.built, str(order))
seq = order
if "BUILDING_DELTA_ASSEMBLER" in order:
    seq = order[:order.index("BUILDING_DELTA_ASSEMBLER") + 1]
check("A6 every prerequisite is built before it, Nanotech (no tech) never",
      seq == ["BUILDING_EPSILON_ASSEMBLER", "BUILDING_FACIAL_RECOGNITION_SOFTWARE", "BUILDING_SMITH",
              "BUILDING_FACTORY_EXOSKELETONS", "BUILDING_DELTA_ASSEMBLER"], str(order))
check("A7 target cleared once built", not SD.get(("CityGovernor", 1), {}).get("target"), str(SD.get(("CityGovernor", 1))))
check("A8 no tech-blocked or resource-blocked building is ever queued",
      not [x for x in order if x in ("BUILDING_NANOTECH_COMPLEX", "BUILDING_TEMPLE", "BUILDING_SPRING_FED_BATHS")], str(order))
check("A9 the engine accepted every order (no forced or refused push)",
      len(a.pushes) == len(order) + len(a.queue), "pushes %d, finished %d, queued %d" % (len(a.pushes), len(order), len(a.queue)))

# ------------------------------------------------------------------ B: Ubiquitous Computing unknown -> no Delta path

resetWorld(False)
b = City(2, "Seattle")
WORLD["player"] = Player([b])
SD.clear()
gov.runPlayerTurn(0)
order = []
for n in XRANGE(10):
    if b.isProduction():
        order.append(INFOS[b.t_finish()].sType)
    gov.runPlayerTurn(0)
check("B1 the Delta Assembler is never a target without its second tech",
      not [k for k in SD.values() if k.get("target") == "BUILDING_DELTA_ASSEMBLER"] and "BUILDING_DELTA_ASSEMBLER" not in order,
      str(order))
check("B2 the city still builds (growth first: the Granary leads)", order and order[0] == "BUILDING_GRANARY", str(order))

# ------------------------------------------------------------------ C: busy city untouched, automated city governed

resetWorld(True)
c = City(3, "Houston")
c.queue = [B["BUILDING_MONUMENT"]]
d = City(4, "Querns")
d.automated = True
d.queue = [B["BUILDING_MONUMENT"]]   # the engine's automation always refills an automated city's queue
WORLD["player"] = Player([c, d])
WORLD["turn"] = 7
SD.clear()
gov.runPlayerTurn(0)
check("C1 a city with a queued order is not touched", c.pushes == [] and names(c.queue) == ["BUILDING_MONUMENT"], str(names(c.queue)))
check("C2 an automated city is left alone between re-check turns", d.pushes == [] and d.automated is True,
      "automated %s pushes %s" % (d.automated, d.pushes))
WORLD["turn"] = 10
gov.runPlayerTurn(0)
check("C3 on a re-check turn the governor takes it back, its building in FRONT of the engine's order",
      d.automated is False and len(d.queue) == 2 and names(d.queue)[1] == "BUILDING_MONUMENT"
      and names(d.queue)[0] != "BUILDING_MONUMENT",
      "automated %s queue %s" % (d.automated, names(d.queue)))
check("C4 the manual city is still not touched on a re-check turn", c.pushes == [], str(c.pushes))
WORLD["turn"] = 7

# ------------------------------------------------------------------ D: nothing left -> engine automation

resetWorld(True)
e = City(5, "Austin")
for i in XRANGE(len(INFOS)):
    if techsOk(INFOS[i]) and not INFOS[i].blocked:
        e.built[i] = 1
WORLD["player"] = Player([e])
SD.clear()
gov.runPlayerTurn(0)
check("D1 nothing to build -> handed to the engine's automation", e.automated is True and e.pushes == [],
      "automated %s pushes %s" % (e.automated, e.pushes))
# the engine then queues something; later a tech unlocks the Temple: the governor must notice on a re-check turn
e.queue = [B["BUILDING_SMITH"]]
del e.built[B["BUILDING_SMITH"]]
TECHS_KNOWN["TECH_THEOLOGY"] = True
WORLD["turn"] = 15
gov.runPlayerTurn(0)
check("D2 a handed-back city returns to the governor when a building scores again",
      e.automated is False and names(e.queue)[0] == "BUILDING_TEMPLE", "automated %s queue %s" % (e.automated, names(e.queue)))
WORLD["turn"] = 7

# ------------------------------------------------------------------ R: recommend mode (v3 default)

gov.MODE_AUTO = False


class Screen:
    def __init__(self):
        self.widgets = []
        self.texts = {}
        self.deleted = []

    def attachPanelAt(self, sParent, sName, a, b, c, d, eStyle, x, y, w, h, eWid, i1, i2):
        self.widgets.append(sName)

    def addDDSGFCAt(self, sName, sParent, sArt, x, y, w, h, eWid, i1, i2, bOpt):
        pass

    def setImageButtonAt(self, sName, sParent, sArt, x, y, w, h, eWid, i1, i2):
        self.widgets.append(sName)

    def setTextAt(self, sName, sParent, sTxt, iJust, x, y, z, eFont, eWid, i1, i2):
        self.widgets.append(sName)
        self.texts[sName] = sTxt

    def deleteWidget(self, sName):
        self.deleted.append(sName)


def draw(city):
    scr = Screen()
    n, y = gov.drawAdminRows(scr, city, "CityTabScrPnl", 5, 0, 300, 64, 20, "<font=3>", "<font=2>")
    return scr, n, y


def firstSteps(rows):
    return [INFOS[p[0]].sType for p, sc in rows]


resetWorld(True)
r = City(11, "Denver")
auto = City(12, "Tulsa")
auto.automated = True
auto.queue = [B["BUILDING_MONUMENT"]]
WORLD["player"] = Player([r, auto])
WORLD["turn"] = 10      # a re-check turn of the automatic mode
SD.clear()
del MESSAGES[:]
gov.runPlayerTurn(0)
check("R1 an idle city is left idle (the game opens its build list)", r.pushes == [] and not r.isProduction()
      and r.automationSets == [], "pushes %s automation %s" % (r.pushes, r.automationSets))
check("R2 an automated city is not touched, no message is sent", auto.pushes == [] and auto.automated is True and MESSAGES == [],
      "pushes %s automated %s messages %s" % (auto.pushes, auto.automated, MESSAGES))
rows = gov.recommend(r)
check("R3 the pick is the first step toward the Delta Assembler, with two other first steps after it",
      len(rows) == 3 and firstSteps(rows)[0] == "BUILDING_EPSILON_ASSEMBLER" and len(dict([(k, 1) for k in firstSteps(rows)])) == 3
      and INFOS[rows[0][0][-1]].sType == "BUILDING_DELTA_ASSEMBLER", str(firstSteps(rows)))
check("R4 recommending does not queue anything", r.pushes == [] and not r.isProduction(), str(r.pushes))
scr, n, y = draw(r)
iEps = B["BUILDING_EPSILON_ASSEMBLER"]
check("R5 three rows are drawn, counters advance", n == 8 and y == 3 * 68 and len([w for w in scr.widgets if w.startswith("CT|GovRow")]) == 3,
      "n %s y %s widgets %s" % (n, y, scr.widgets))
check("R6 the first row is a build button for the pick (name the interface's input handler understands)",
      ("WID|BUILDING|CityWork%d|img5" % iEps) in scr.widgets and ("WID|BUILDING|CityWork%d|5" % iEps) in scr.widgets,
      str(scr.widgets))
t1 = scr.texts.get("WID|BUILDING|CityWork%d|5" % iEps, "")
t2 = scr.texts.get("WID|BUILDING|CityWork%d|b5" % iEps, "")
check("R7 the row says what, how long and where it leads", "Governor:" in t1 and "Epsilon Assembler" in t1 and "5 turns" in t1
      and "step 1 of 5" in t2 and "Delta Assembler" in t2, "%s / %s" % (t1, t2))
# the player follows the advice, one click per finished building
order = []
bStable = True
for k in XRANGE(8):
    rows = gov.recommend(r)
    if not rows:
        break
    if firstSteps(gov.recommend(r)) != firstSteps(rows) or firstSteps(gov.rankForCity(r, 3)) != firstSteps(rows):
        bStable = False
    r.pushOrder(1, rows[0][0][0], -1, False, False, True, False)
    gov.runPlayerTurn(0)                 # the turn events, city busy
    order.append(INFOS[r.t_finish()].sType)
    gov.runPlayerTurn(0)                 # city idle again
    if order[-1] == "BUILDING_DELTA_ASSEMBLER":
        break
check("R8 following the first row every time builds the whole path to the Delta Assembler",
      order == ["BUILDING_EPSILON_ASSEMBLER", "BUILDING_FACIAL_RECOGNITION_SOFTWARE", "BUILDING_SMITH",
                "BUILDING_FACTORY_EXOSKELETONS", "BUILDING_DELTA_ASSEMBLER"], str(order))
check("R9 asking again in the same idle moment (cached or not) gives the same rows", bStable)
check("R10 the plan is forgotten once the target stands", SD.get(("CityGovernor", 11), {}).get("target") != "BUILDING_DELTA_ASSEMBLER",
      str(SD.get(("CityGovernor", 11))))
check("R11 the governor itself never pushed an order", len(r.pushes) == len(order), "pushes %d built %d" % (len(r.pushes), len(order)))

# the advised step waits in the queue: plan kept, the step is not offered again
resetWorld(True)
q = City(13, "Reno")
WORLD["player"] = Player([q])
SD.clear()
rows = gov.recommend(q)
q.pushOrder(1, rows[0][0][0], -1, False, False, True, False)
rows2 = gov.recommend(q)
check("R12 a queued step is not offered again and the plan stays", "BUILDING_EPSILON_ASSEMBLER" not in firstSteps(rows2)
      and SD.get(("CityGovernor", 13), {}).get("target") == "BUILDING_DELTA_ASSEMBLER"
      and SD.get(("CityGovernor", 13), {}).get("step") == "BUILDING_EPSILON_ASSEMBLER",
      "%s %s" % (firstSteps(rows2), SD.get(("CityGovernor", 13))))
scr = Screen()
gov.onAdminBuildingClicked(scr, iEps)
check("R13 a clicked row is removed", scr.deleted == ["CT|GovRow%d" % iEps], str(scr.deleted))

# the player builds something else instead: the plan is dropped
resetWorld(True)
x = City(14, "Boise")
WORLD["player"] = Player([x])
SD.clear()
rows = gov.recommend(x)
bPlan = SD.get(("CityGovernor", 14), {}).get("target") == "BUILDING_DELTA_ASSEMBLER"
x.pushOrder(1, B["BUILDING_MONUMENT"], -1, False, False, True, False)
gov.runPlayerTurn(0)
check("R14 building something else drops the plan", bPlan and not SD.get(("CityGovernor", 14)), str(SD.get(("CityGovernor", 14))))
x.t_finish()
rows = gov.recommend(x)
check("R15 and the next recommendation starts fresh (same best pick again here)", firstSteps(rows)[0] == "BUILDING_EPSILON_ASSEMBLER",
      str(firstSteps(rows)))

# nothing scores: no rows, the city is NOT handed to the engine's automation
resetWorld(True)
z = City(15, "Fargo")
for i in XRANGE(len(INFOS)):
    if techsOk(INFOS[i]) and not INFOS[i].blocked:
        z.built[i] = 1
WORLD["player"] = Player([z])
SD.clear()
gov.runPlayerTurn(0)
scr, n, y = draw(z)
check("R16 nothing to recommend: no rows, city stays manual", n == 5 and y == 0 and scr.widgets == [] and z.automationSets == [],
      "n %s y %s widgets %s automation %s" % (n, y, scr.widgets, z.automationSets))

# a save made under v2 (record with a target only) is read without trouble
resetWorld(True)
o = City(16, "Macon")
WORLD["player"] = Player([o])
SD.clear()
SD[("CityGovernor", 16)] = {"target": "BUILDING_DELTA_ASSEMBLER"}
rows = gov.recommend(o)
check("R17 a v2 plan (no step stored) is replaced by a fresh one", firstSteps(rows)[0] == "BUILDING_EPSILON_ASSEMBLER"
      and SD.get(("CityGovernor", 16), {}).get("step") == "BUILDING_EPSILON_ASSEMBLER", str(SD.get(("CityGovernor", 16))))
WORLD["turn"] = 7

# ------------------------------------------------------------------ V: a building is worth what it gives here today
# The user's case (2026-11-30): the Stone Tool Maker is +1 hammer in XML and +5 with four early techs known, "which
# is quite a bit for a small city" - the governor must count the 5 and weigh hammers by how few the city makes.


def toolWorld(bTechs):
    resetWorld(True)
    TECHS_KNOWN["TECH_FLINT_KNAPPING"] = bTechs
    stm = BuildingInfo("BUILDING_STONE_TOOL_MAKER", prod=1, comm=[1, 0, 0, 0], turns=4)
    stm.techProd = {"TECH_FLINT_KNAPPING": 4}
    addB(stm)
    addB(BuildingInfo("BUILDING_TUBER_GATHERER", food=1, turns=3))
    mill = BuildingInfo("BUILDING_WATER_WHEEL", turns=4)
    mill.yieldMod = [0, 25, 0]
    addB(mill)


def onlyThese(city, names_):
    """Everything else already stands, so the comparison is between the named buildings."""
    for i in XRANGE(len(INFOS)):
        if INFOS[i].sType not in names_:
            city.built[i] = 1


THREE = ("BUILDING_STONE_TOOL_MAKER", "BUILDING_TUBER_GATHERER", "BUILDING_WATER_WHEEL")
toolWorld(True)
v1 = City(31, "Olympia")
v1.prodRate = 5
onlyThese(v1, THREE)
WORLD["player"] = Player([v1])
SD.clear()
rows = gov.recommend(v1)
check("V1 small city, techs known: the Stone Tool Maker (5 hammers) is the pick, ahead of +1 food",
      firstSteps(rows)[:2] == ["BUILDING_STONE_TOOL_MAKER", "BUILDING_TUBER_GATHERER"], "%s %s" % (firstSteps(rows), [sc for p, sc in rows]))
scr, n, y = draw(v1)
t2 = scr.texts.get("WID|BUILDING|CityWork%d|b5" % B["BUILDING_STONE_TOOL_MAKER"], "")
check("V2 its row shows the hammers it really gives", "+5 production" in t2, t2)
ctx = gov._Ctx(v1)
check("V3 value = 5 hammers x 3 (city at 5 hammers) + 1 gold", abs(gov._value(ctx, B["BUILDING_STONE_TOOL_MAKER"]) - 16.0) < 0.001,
      str(gov._value(ctx, B["BUILDING_STONE_TOOL_MAKER"])))
check("V4 a +25% production building counts on the city's own hammers (5 x 25% = 1.25, x 3)",
      abs(gov._value(ctx, B["BUILDING_WATER_WHEEL"]) - 3.75) < 0.001, str(gov._value(ctx, B["BUILDING_WATER_WHEEL"])))
toolWorld(False)
v2 = City(32, "Tacoma")
v2.prodRate = 5
onlyThese(v2, THREE)
WORLD["player"] = Player([v2])
rows = gov.recommend(v2)
check("V5 without the techs it is 1 hammer and food leads again", firstSteps(rows)[0] == "BUILDING_TUBER_GATHERER", str(firstSteps(rows)))
toolWorld(True)
v3 = City(33, "Spokane")
v3.prodRate = 60
onlyThese(v3, THREE)
WORLD["player"] = Player([v3])
ctx = gov._Ctx(v3)
check("V6 in a city with plenty of hammers each hammer counts once", abs(gov._value(ctx, B["BUILDING_STONE_TOOL_MAKER"]) - 6.0) < 0.001,
      str(gov._value(ctx, B["BUILDING_STONE_TOOL_MAKER"])))

# ------------------------------------------------------------------ X: the build panel closes on the first choice


class UiCity:
    def __init__(self, city):
        self.CyCity = city
        self.iCityID = city.cid


class CityOptFake:
    def __init__(self):
        self.full = False

    def isFullCityScreenOnEmptyBuildQueue(self):
        return self.full


class Ui:
    """The attributes of CvMainInterface that the governor touches."""
    def __init__(self, city):
        self.InCity = UiCity(city)
        self.bCityScreen = False
        self.iCityTab = 0
        self.CityOpt = CityOptFake()
        self.NewQueueRowTime = ["BUILDING", 1, "0", 0, False, 100, ""]
        self.GovExitCity = None
        self.tabExits = 0

    def exitCityTab(self, screen):
        self.tabExits += 1
        self.iCityTab = -1


def frames(ui, n):
    for k in XRANGE(n):
        if getattr(ui, "GovExitCity", None) is not None:      # the test in the redraw block
            gov.checkPopupExit(ui, None)


resetWorld(True)
c1 = City(21, "Salem")
WORLD["player"] = Player([c1])
SD.clear()
iGran = B["BUILDING_GRANARY"]
iMon = B["BUILDING_MONUMENT"]
ui = Ui(c1)
del CLEARS[:]
gov.onBuildChoice(ui, c1, False)
frames(ui, 3)
check("X1 nothing closes while the order has not arrived", CLEARS == [] and ui.GovExitCity == 21, "%s %s" % (CLEARS, ui.GovExitCity))
c1.pushOrder(1, iGran, -1, False, False, True, False)      # the exe carries the click out
frames(ui, 3)
check("X2 once the city has production the city is deselected (panel gone), exactly once",
      CLEARS == [1] and ui.GovExitCity is None and ui.NewQueueRowTime == [] and ui.tabExits == 0,
      "%s %s %s" % (CLEARS, ui.GovExitCity, ui.NewQueueRowTime))
# a busy city: adding to its queue does not close anything
del CLEARS[:]
gov.onBuildChoice(ui, c1, False)
c1.pushOrder(1, iMon, -1, False, False, True, False)
frames(ui, 3)
check("X3 an order for a city that already builds something closes nothing", CLEARS == [] and ui.GovExitCity is None, str(CLEARS))
# Shift held on an idle city: stay open
c2 = City(22, "Eugene")
ui = Ui(c2)
gov.onBuildChoice(ui, c2, True)
c2.pushOrder(1, iGran, -1, False, False, True, False)
frames(ui, 3)
check("X4 with Shift held the panel stays", CLEARS == [] and ui.GovExitCity is None, str(CLEARS))
# inside the city screen the player opened himself: only the build panel closes
c3 = City(23, "Bend")
ui = Ui(c3)
ui.bCityScreen = True
gov.onBuildChoice(ui, c3, False)
c3.pushOrder(1, iGran, -1, False, False, True, False)
frames(ui, 3)
check("X5 in the city screen only the build panel closes", CLEARS == [] and ui.tabExits == 1, "%s %s" % (CLEARS, ui.tabExits))
# ... unless the city screen is itself the pop-up (BUG option)
c4 = City(24, "Astoria")
ui = Ui(c4)
ui.bCityScreen = True
ui.CityOpt.full = True
gov.onBuildChoice(ui, c4, False)
c4.pushOrder(1, iGran, -1, False, False, True, False)
frames(ui, 3)
check("X6 a city screen opened as the pop-up is left altogether", CLEARS == [1] and ui.tabExits == 0, "%s %s" % (CLEARS, ui.tabExits))
# the engine refuses the order: the click is forgotten after a while and a later selection is not closed
del CLEARS[:]
c5 = City(25, "Medford")
ui = Ui(c5)
gov.onBuildChoice(ui, c5, False)
frames(ui, gov.EXIT_WAIT_FRAMES + 5)
bForgot = ui.GovExitCity is None
c5.pushOrder(1, iGran, -1, False, False, True, False)
frames(ui, 3)
check("X7 a refused order is forgotten", bForgot and CLEARS == [], "%s %s" % (bForgot, CLEARS))
# the player selects another city before the order arrives: nothing is closed
c6 = City(26, "Albany")
ui = Ui(c6)
gov.onBuildChoice(ui, c6, False)
ui.InCity = UiCity(c5)
frames(ui, 3)
check("X8 a changed selection cancels the pending close", CLEARS == [] and ui.GovExitCity is None, str(CLEARS))
gov.EXIT_ON_CHOICE = False
c7 = City(27, "Hood River")
ui = Ui(c7)
gov.onBuildChoice(ui, c7, False)
check("X9 EXIT_ON_CHOICE = False switches it off", ui.GovExitCity is None)
gov.EXIT_ON_CHOICE = True

# ------------------------------------------------------------------ P: the Palace is never advised
# The user (2026-12-04): building a Palace moves the capital - empire-wide, so the governor must not recommend it,
# neither as a pick nor as a step toward something that needs it.

resetWorld(True)
pal = BuildingInfo("BUILDING_PALACE", food=8, prod=8, comm=[5, 5, 5, 0], turns=1)
pal.capital = True
addB(pal)
addB(BuildingInfo("BUILDING_ROYAL_GARDEN", food=6, incity=["BUILDING_PALACE"], turns=1))
p1 = City(41, "Corvallis")
onlyThese(p1, ("BUILDING_PALACE", "BUILDING_ROYAL_GARDEN", "BUILDING_GRANARY"))
WORLD["player"] = Player([p1])
SD.clear()
rows = gov.recommend(p1)
steps = firstSteps(rows)
check("P1 the Palace (the best value on paper) is not among the rows", "BUILDING_PALACE" not in steps and len(steps) > 0, str(steps))
check("P2 nor is it advised as a step toward a building that needs it", gov._path(gov._Ctx(p1), B["BUILDING_ROYAL_GARDEN"], 0, []) is None)
gov.MODE_AUTO = True
path, sc = gov.pickForCity(p1)
gov.MODE_AUTO = False
check("P3 the automatic pick does not take it either", path is not None and B["BUILDING_PALACE"] not in path, str(path))

# The user (2026-12-04): buildings that spawn barbarian units (Thieves Hideout ...) are never advised either.
resetWorld(True)
addB(BuildingInfo("BUILDING_THIEVES_HIDEOUT", comm=[30, 0, 0, 0], turns=1))
addB(BuildingInfo("BUILDING_FENCE_MARKET", food=6, incity=["BUILDING_THIEVES_HIDEOUT"], turns=1))
p2 = City(42, "Roseburg")
onlyThese(p2, ("BUILDING_THIEVES_HIDEOUT", "BUILDING_FENCE_MARKET", "BUILDING_GRANARY"))
WORLD["player"] = Player([p2])
SD.clear()
steps = firstSteps(gov.recommend(p2))
check("P4 the Thieves Hideout (30 gold) is not among the rows", "BUILDING_THIEVES_HIDEOUT" not in steps and len(steps) > 0, str(steps))
check("P5 nor as a step toward a building that needs it", gov._path(gov._Ctx(p2), B["BUILDING_FENCE_MARKET"], 0, []) is None)

# ------------------------------------------------------------------ the log

text = readLog()
check("L1 the log is written", "Portland" in text and "Delta Assembler" in text, text[:200])
check("L2 no error in the log", "ERROR" not in text, text[text.find("ERROR"):text.find("ERROR") + 400])

# ------------------------------------------------------------------ report

out = open(HZ_OUT, "w")
nFail = 0
for name, ok, detail in RESULTS:
    if ok:
        out.write("PASS %s\n" % name)
    else:
        nFail += 1
        out.write("FAIL %s  -- %s\n" % (name, detail))
out.write("RESULT: %d checks failed of %d\n" % (nFail, len(RESULTS)))
out.close()
