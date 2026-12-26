# Batch AX - Outbound, part 2: worldships (round 6 "Atlas")

A megacity can build a Worldship Yard; the yard builds six named generation ships, each bound for a real nearby star,
each buildable ONCE in the whole game. "Depart" inside the yard city sends citizens away for good, consumes the ship,
raises a Departure Hall (memorial) and tells every civilization. Eight "letters" events follow from the ships.

## Files (all below `HorizonsDev\staging\AX\`)

| file | content |
|---|---|
| `Modules\Horizons\Horizons_AX_CIV4UnitInfos.xml` | 6 worldships, one `<Action>` each (MISSION_HZ_DEPART, one outcome, embedded Python) |
| `Modules\Horizons\Horizons_AX_CIV4ArtDefines_Unit.xml` | 6 unit art defines (live Seedship model, own buttons); XSD-valid |
| `Modules\Horizons\Horizons_AX_CIV4MissionInfos.xml` | `MISSION_HZ_DEPART` ("Depart"): tag set of QP's MISSION_HZ_PERFORM, EntityEventType NONE, own button |
| `Modules\Horizons\Horizons_AX_CIV4OutcomeInfos.xml` | `OUTCOME_HZ_WORLDSHIP_DEPART`: friendly territory only, city only, own message |
| `Modules\Horizons\Horizons_AX_CIV4BuildingInfos.xml` | `BUILDING_HZ_WORLDSHIP_YARD` (national wonder) + 6 `BUILDING_HZ_DEPARTURE_<STAR>` (event-only memorials) |
| `Modules\Horizons\Horizons_AX_CIV4EventTriggerInfos.xml` / `..._EventInfos.xml` | 8 letters, 24 choices, pure XML |
| `XML\GameText\Modules\Horizons\Horizons_AX_CIV4GameText.xml` | 83 keys |
| `art_AX.tsv` | 22 rows: yard icon + splash, 6 ship buttons, 6 hall icons, Depart button, 8 event pictures |
| `_work\gen_ax.py` | generator: ONE table (`SHIPS`, `LETTERS`, constants) -> every file above + `py_check\<PythonName>.py` + `py_check\table.txt` |
| `_work\verify_ax.py` | batch checker (design restated, not imported) |
| `py_check\` | `check_py.py` + `stub_test.py` (adapted from QP), `run_py24.ps1` (copied unchanged from QP/OU), the 6 blocks, outputs |

Re-run: `python _work\gen_ax.py`, `python _work\verify_ax.py`, `python py_check\check_py.py`, then
`python HZ\tools\hz_validate.py HZ\staging\AX`. No existing file is changed; no core patch, no new Python file in Assets.

## The ships

| unit (`UNIT_HZ_WORLDSHIP_...`) | star, distance | planets (status) | tech (x) | cost | citizens taken | city must have | culture burst | voyage |
|---|---|---|---|---|---|---|---|---|
| ALPHA_CENTAURI | Alpha Centauri, 4.37 ly (Proxima 4.24) | Proxima b, Proxima d confirmed; Alpha Cen A giant planet = JWST candidate (2024/2025) | Nuclear Pulse Propulsion (122) | 16,000 | 20 | 120 | 10,000 | ~250 years |
| BARNARDS_STAR | Barnard's Star, 5.96 ly | four sub-Earths b-e confirmed 2024-2025 (ESPRESSO, MAROON-X); older claims refuted | Fusion Spacecraft (126) | 26,000 | 24 | 124 | 12,000 | ~300 |
| EPSILON_ERIDANI | Epsilon Eridani, 10.5 ly | giant planet b (AEgir) confirmed; debris belts | Cosmic Perspective (128) | 36,000 | 28 | 128 | 14,000 | ~420 |
| ROSS_128 | Ross 128, 11.0 ly | Ross 128 b confirmed 2017 (min. 1.4 Earth masses, temperate if it has air) | ACNP Propulsion (131) | 46,000 | 32 | 132 | 16,000 | ~440 |
| TAU_CETI | Tau Ceti, 11.9 ly | four candidates (2017), still disputed | Antimatter Rockets (132) | 56,000 | 36 | 136 | 18,000 | ~400 |
| TEEGARDENS_STAR | Teegarden's Star, 12.5 ly | b, c confirmed 2019, d 2024 | Astroengineering (133) | 66,000 | 40 | 140 | 20,000 | ~420 |

The working list held up: all six stars and their planet statuses were checked against current sources (below); none
was replaced. Voyage lengths assume cruise speeds of about 1.75 to 3 percent of light speed (Dyson's 1968 momentum-limited
pulse ship was about 3 percent) and are stated as "about N years" in the texts and the news.

**All six (generated identically):** `iMaxGlobalInstances 1` directly after `<Type>` (the engine counts units EVER
created, `CvGame::isUnitMaxedOut`: once departed, or once lost, a ship of that name can never be built again; the help
text says so); `PrereqOrBuildings` = the Worldship Yard only (OU's proven gate tag); hull of the round-3 liners
(`MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`, Sun impassable, all-terrain / impassable / ignore terrain cost,
12 moves) so a ship can move to a new yard if its city is lost; `UNITCOMBAT_SETTLER`, no strength, **no `Capture`**
(review B AX-5: a defeated ship is destroyed, not turned into an Earth-only captive stranded in open space);
`DefaultUnitAI` and only UnitAI `UNITAI_MERCHANT`; **no `bFood`** (review B AX-2, below); `iHurryCostModifier 10000`;
`iAdvancedStartCost -1`; no upgrade, never obsolete.

**No `bFood` (review B AX-2).** The first staging had `bFood 1`. With it a queued ship takes the city's whole food
surplus as hammers (`CvCity.cpp` 3990-4005) and the stored food stops growing: right after a departure the freed
food (about 4,200 a turn in the example below) would build the next ship in a few turns while the city stayed
small. Without it the cost is hammers only and the city regrows while the next ship is built - the intended
rhythm: depart, regrow over tens of turns, build the next. The cost and recovery figures below assume this.

**Costs.** Megacity production measured in round 3: about 740 hammers at the end of Transhuman, 4,000 late Stellar
(6,000 in an AI-run 340-citizen city). So the Alpha Centauri ship is about 20 turns of a Transhuman-ceiling city and
the Teegarden's Star ship 11 to 16 turns of a late-Stellar megacity (Normal speed; costs and production both scale with
game speed). For comparison: Dyson Swarm Coordinator 160,000, Exodus 60,930, Solar Dyson Sphere 42,829, Bracewell
Probes 34,707. The six ships together (246,000) cost about one and a half Dyson Swarm Coordinators.

## The Worldship Yard (`BUILDING_HZ_WORLDSHIP_YARD`)

National wonder (`iMaxPlayerInstances 1`, `bNeverCapture 1`, `iCostCountModifier 0`, `iCostMaterialsModifier 0`,
`MovieDefineTag` + splash), orbital (`CISLUNAR` + `SOLAR_SYSTEM`), Nuclear Pulse Propulsion (x122, last Transhuman
column - the Orion idea), 24,255 hammers, `iHurryCostModifier 10000`. **Population gate:**
`ConstructCondition Greater ATTRIBUTE_POPULATION 120` - one-time, asked every turn while it is in the queue (round-3
finding); at x122 the orbital ceiling is about 132, so only a city at its ceiling can raise it. Own effects (modest,
so the yard is not a trap if no ship is ever built): +10 percent production, 4 Engineer posts, +30 culture, +3
happiness.

## Depart (`MISSION_HZ_DEPART` / `OUTCOME_HZ_WORLDSHIP_DEPART` + Python)

`isPossible` (all inside one try / bare except): a city on the plot, owned by the unit's owner, not in disorder (which
includes the owner's anarchy) or occupation, has the Worldship Yard (`hasBuilding`; the yard has no continuous
requirement), and `population - N >= 100`. The yard can only stand in an orbital city (map categories), so no terrain
test is needed: a surface city or a city without the yard is refused by the yard test.

`doOutcome` (one try / bare except, traceback to PythonErr.log): re-tests owner and population (the DLL also re-runs
`isPossible` before it executes), then
1. `city.changePopulation(-N)` - never below 100 (the DLL has no lower clamp: `setPopulation(pop + n)`);
2. **food store** capped at half the NEW growth threshold (`growthThreshold() // 2`, after the population change):
   otherwise a city with a full box would regrow a citizen at once; the departing people take the stores with them;
3. the ship's Departure Hall via `changeHasBuilding(i, True)` (OU-proven; not added twice);
4. `changeHappinessTimer(20 x speed percent / 100, at least 2)` - the celebration (QP's pattern; +1 happiness,
   TEMP_HAPPY, is flavour in a megacity - the hall carries the real happiness);
5. **news to every living civilization except the owner** (players 0 .. MAX_PC_PLAYERS-1, `isAlive`); the sentence
   comes from `TXT_KEY_HZ_AX_DEPARTURE_NEWS` through `CyTranslator().getText(key, (civ adjective, ship name from its
   own TXT_KEY, city name, citizens, star, distance, years))` (review B AX-6; 457 live calls of that shape in
   Assets\Python); the key is read only by Python, hence the validator's one "not referenced" warning;
   `CyInterface().addMessage(i, False, 16, text, None, 0, None, COLOR_HIGHLIGHT_TEXT, x, y, False, False)` - the
   argument pattern of live `Contrib\DynamicCivNames.py`. Text, e.g.: "The Lunarian Worldship Tau Ceti has departed
   from Lagrange Harbour with 36 citizens aboard, bound for Tau Ceti, 11.9 light-years away. It will not arrive for
   about 400 years." The owner gets the DLL's own outcome message instead ("The worldship has departed. Those aboard
   will not see the Sun again as more than a star. ( 18000 [culture] to <city> )").

Native effect: the outcome's `Commerces` culture `Adapt(ADAPT_DEFAULT, 10,000 ... 20,000)`, which the DLL gives to
`findCity(owner)` = the city the ship stands in (QP's proven route; scales with game speed). The ship is consumed by the
Action's default `bKill` (no `bKill` tag anywhere). `getDisplay` returns a unicode text with the numbers;
`getAIValue` 0.

**What happens to the departed citizens' jobs and food** (decided): the engine reassigns at once -
`setPopulation` marks work dirty and `CvCityAI::AI_assignWorkingPlots` removes "the worst citizen" until the work force
fits (`while (extraPopulation() < 0)`), i.e. exactly what happens after starvation: the least valuable specialists /
plots go. Free specialists (from buildings, troupes, great people) are not population and stay. The food store is
capped as above. Food consumption falls with the population (0.2 x pop per citizen), so the city regrows - slowly:
at a 300-citizen ceiling with 36 gone the surplus is about 4,200 food against a threshold of about 6,700 (Normal),
some 0.6 citizens a turn, falling as it nears the ceiling again; so a departure costs a megacity some tens of turns of
those citizens' output. That is the "hurt".

## The Departure Halls (`BUILDING_HZ_DEPARTURE_<STAR>`)

Event-only (`iCost -1`, no PrereqTech, the round-4 memorial pattern), never obsolete, orbital categories (they are put
into the yard city, where they are active), `bNukeImmune`. Effects (N = citizens taken):

| hall | city: happiness / research / culture | city: Great Scientist points | every city of the owner |
|---|---|---|---|
| Alpha Centauri (N 20) | +5 / +160 / +160 | 3 | +1 happiness, +2 percent research |
| Barnard's Star (24) | +6 / +192 / +192 | 3 | same |
| Epsilon Eridani (28) | +7 / +224 / +224 | 3 | same |
| Ross 128 (32) | +8 / +256 / +256 | 3 | same |
| Tau Ceti (36) | +9 / +288 / +288 | 3 | same |
| Teegarden's Star (40) | +10 / +320 / +320 | 3 | same |

Scale: OH's Axial Park makes about 510 culture and the Freefall Institutes about 680 research at 340 citizens; the OE
census gives +6 to +15 permanent happiness. All six halls: +6 happiness in every city, +12 percent research empire-wide.

**Capture: `bNeverCapture 1` - a hall is destroyed when its city is taken.** Reason: it carries empire-wide effects
(pride and telemetry belong to the civilization whose people left; round 5 used the same rule for its crowns) and it
is the gate of the letters, which make no sense for a conqueror. Because a ship can be built only once, a lost hall
is lost for good - a real war risk for the yard city, stated in the strategy text.

No `iMaxGlobalInstances` on the halls: that would make them world wonders (wonder lists, validator rules) for no gain;
each hall can only come from its unique ship.

## The letters (`EVENTTRIGGER_HZ_AX_<NAME>`)

All eight: not recurring (once per player), **`iWeight -1` + `<PythonCanDo>hzAtlasStoryTurn</PythonCanDo>`** (paced, see
below), `iPercentGamesActive 100`, `bPickCity 1` +
`BuildingsRequired` the six halls + `iNumBuildings 1` (ENGINE_FACTS D16: the picked city has an active hall and `%s5`
names it), no tech gate, `EventArt` `Art/Event_Images/Horizons/hz_ax_<name>.dds`, three choices, each with
`bPickCity` (effects land in the hall's city). Gotchas applied: one choice per trigger without gold or culture (always
available, also in a city at the culture ceiling); gold only as costs, all `bGameSpeedScale`; no `iTechPercent` (the
6M-beaker victory tech), no `iFood`, no `BuildingExtra*` (the picked city's hall is one of six), no chains, no
population change. Permanent `iHappy` 4-5 (megacity scale of OE); festivals 15-20 turns; culture 10,000-15,000; great
people as the "great-people points" reward: **two settled great specialists of one kind for 15,000 gold**
(`FreeSpecialistCounts` with `SPECIALIST_GREAT_SCIENTIST` / `_ARTIST` / `_ENGINEER`; `CvCity::applyEvent` takes any
specialist type, `CvCity.cpp` 18704-18710; live precedent: core events and the AW batch). Review B AO-1 / AX-1: the
first staging granted great-person UNITS, which are `MAPCATEGORY_EARTH` only and would have been stranded in the
orbital hall city. A settled great specialist stays in the city by nature (Great Scientist +6 research +1 hammer,
Great Artist +12 culture +3 gold, Great Engineer +3 hammers +3 research, before the city's modifiers). The price
fell from 20,000-30,000 for a unit to 15,000 for two specialists (AW charges 20,000 for two Great Scientists).

| letter | light-lag stated | choices (1 = free) |
|---|---|---|
| 1. SUN_A_STAR - at Neptune's distance the Sun barely shows a disc | a little over 4 hours | darken the city: 15 festival / two great painters settle: -15,000, 2 settled Great Artists / feast day: -10,000, +5 happy |
| 2. HELIOPAUSE - beyond 100 AU (about 120 where the Voyagers crossed, farther toward the tail) | a day or so | read aloud: 10,000 culture / two chairs of heliophysics: -15,000, 2 settled Great Scientists / beside Voyager's numbers: 15 festival |
| 3. THE_FOCUS - 550 AU, the Sun's gravitational focus | 3 days | hang the picture: 10,000 culture / two astronomers settle: -15,000, 2 settled Great Scientists / city emblem: +4 happy |
| 4. FIRST_HARVEST - first bread from wheat grown aboard | 4 days (was 2: now after the 550 AU focus) | same bread here: 20 festival / seed exchange: -20,000, +6 health / harvest feast: 12,000 culture |
| 5. FIRST_CHILD - first child born under way | 3 weeks | bells: 20 festival turns / school named after her: -20,000 gold, +5 happy / every child writes: 15,000 culture |
| 6. THE_VOTE - blight, quarrel over the sealed seed reserve, settled by vote | 5 weeks (and 5 back) | honour it: +4 happy / agronomists' advice: -15,000, 12,000 culture / adopt their rationing: +6 health, 4 anger |
| 7. SILENCE - a solar storm, then a dish fault, then the carrier | 7 weeks | vigil lamps: 20 festival / larger array, its designers settle: -15,000, 2 settled Great Engineers / holiday for ever: +5 happy, 4 anger |
| 8. OLD_SONGS - the children ask for the songs the city sings now | 2 months (answer: 4 months round trip) | record the city singing: 15,000 culture / two great composers settle: -15,000, 2 settled Great Artists / the archive: 15 festival |

Hard science only: no aliens, no arrival, no signals; every lag matches the distance named (1 light-day = 173 AU).
**Pacing and order (team-lead decision on review B AX-4, 2026-11-13).** The letters are `iWeight -1` triggers (tested
every turn, outside the random roll) gated by the pacer `hzAtlasStoryTurn` that author-AY adds to batch AY's HzAtlas
module with a thin wrapper in `CvRandomEventInterface.py`. **Approved rule (team-lead, 2026-11-13): the letters are
timed from the first departure.** t0 = the player's earliest Departure Hall time (`CyCity.getBuildingOriginalTime`
over the six halls in its cities, only where `hasBuilding`; `changeHasBuilding` records `getGameTurnYear()`,
CvCity.cpp 14255); T0 = the latest turn whose year is <= t0 (never early when several turns share a year); the
letter of file rank r may fire once `gameTurn - T0 >= 12 * (r + 1)` - a lower bound only, so no letter can be lost.
O(1) form sent to AY: allowed iff `getTurnYear(gameTurn - 12(r+1) + 1) > t0`. No hall, an unknown trigger or any
exception: True (unpaced but alive), logged once per session. No saved state, so multiplayer-safe.
Order still holds without an upper bound: `CvPlayer::doEvents` triggers every `-1` trigger every turn in ascending
index (CvPlayer.cpp 22641-22647; module triggers keep file order), rank r opens twelve turns after rank r-1, and
nothing can block a letter on its first allowed turn (a hall always exists when T0 does, halls have no continuous
requirement, no tech / population / event gate, a choice without gold or culture so the popup always opens, AI
and autoplay apply at once). If two ranks are open in one turn, the lower fires first. Exception: with
GAMEOPTION_NO_EVENTS no letter fires at all. If the earliest hall's city is captured, t0 moves to the next hall:
letters already received stay, the rest follow the later schedule. Stub cases for AY's suite were sent with the
spec (mid-game departure, two halls of different dates, several turns sharing one year, long after, no hall,
failing calls, foreign trigger, order sweep).
The file is therefore in voyage order (the table above, numbered), by the light-lag each letter states, which rises
strictly: 4 hours, a day or so, 3 days, 4 days, 3 weeks, 5 weeks, 7 weeks, 2 months. FIRST_HARVEST's lag went from 2
to 4 days so that it follows the 550 AU focus; THE_VOTE (a blight on the wheat) follows the first harvest; the texts
refer to no other letter. `verify_ax.py` requires the weight, the hook, the file order and each stated lag.
* Each letter fires once per player: **a player who departs a second ship after all eight letters have come gets no
  more letters**; the halls' own effects still come with every ship. The letters start twelve turns after the FIRST
  departure and the last one comes 96 turns after it.
* **Implemented by author-AY (2026-11-13):** `hzAtlasStoryTurn` in batch AY's `Python\Contrib\HzAtlas.py` (rank =
  position in its hard-coded `AX_LETTERS`, which `verify_ay` checks against this file's order; halls `AX_HALLS`;
  spacing 12), wrapper written into `staging\AY\_work\apply_core_patch_ay.py`. AY's stub cases a-h (mid-game
  departure, two halls, twelve turns in one year, long after, no hall, failing calls, foreign trigger, order sweep)
  pass in python24.dll and Python 3. **AX depends on AY being installed**: without the wrapper `Cy::call` returns
  False and no letter ever fires.

## Embedded Python - rules met (OU / QP notes, memory `c2c-outcome-mission-python`)

No comment before the first line and no `#` / `<` / `&` / `%` anywhere; tabs only; no blank lines; last line an
indented `return`; Python 2.4 only (no conditional expressions, `with`, `as`, `any`, `format`, true division);
`isPossible`, `doOutcome`, `getDisplay` each one try / bare except; `getAIValue` returns int 0; the `plot` argument is
used, never `unit.plot()`; PythonNames `HzAxDepart<Star>` unique (no Assets\Python module, no standard module, no live
or staged PythonName). API (each looked up in the binding tables with the C++ argument count):
`CvGameSpeedInfo.getSpeedPercent/0, CyCity.changeHappinessTimer/1, changeHasBuilding/2, changePopulation/1, getFood/0,
getName/0, getOwner/0, getPopulation/0, getX/0, getY/0, growthThreshold/0, hasBuilding/1, isDisorder/0, isOccupation/0,
setFood/1, CyGame.getGameSpeedType/0, CyGlobalContext.getGame/0, getGameSpeedInfo/1, getInfoTypeForString/1,
getMAX_PC_PLAYERS/0, getPlayer/1, CyPlayer.getCivilizationAdjective/1, isAlive/0, CyPlot.getPlotCity/0,
CyUnit.getOwner/0`, and `CyInterface.addMessage/12` (bound in the closed exe; checked against the 12-argument live
calls in Assets\Python). The adjective and the city name are `std::wstring` = unicode, so the message is built from
unicode only.

### `py_check` - what was run (2026-11-13) and the result

`python py_check\check_py.py` -> `py_check\check_output.txt`: **118 static / structural checks and 297 stub checks,
0 failures**. The stub test ran under Python 3 and **inside the game's own `python24.dll`** (Python 2.4.1, 32-bit
PowerShell host, game not started), and the two result files are identical apart from the interpreter line:

```
== 5. stub test (fake unit / plot / city / player / game / interface objects)
  host: embedded interpreter: Python 2.4.1 (#65, Mar 30 2005, 09:13:57) [MSC v.1310 32 bit (Intel)]
  host: PyRun_SimpleString returned 0
  ok    Python 3 run: RESULT: all 297 checks ok
  ok    game's python24.dll run: RESULT: all 297 checks ok
  ok    that run really was Python 2.4: interpreter: Python 2.4.1
  ok    Python 2.4 and Python 3 result files are identical apart from the interpreter line
== HzAxDepartAlphaCentauri ... HzAxDepartTeegardensStar      (49 ok each)
== all six worldships in one city of 170                       (3 ok)
RESULT: all 297 checks ok
CHECK RESULT: all checks passed
```

Scenarios per ship (48): no city; own city with the yard at exactly N+100 (True) and N+99, 1, 50, N, 100 citizens
(False); own megacity of 450 (True); **foreign city** with yard and 450 (False); own city **without the yard**
(False); **surface cities** (Luna mare, Mars plains; no yard can stand there) (False); disorder; occupation; yard
Type missing from the game; a plot object with no API (False, no exception); doOutcome at speeds 100 / 300 / 1000 /
50 / 5 percent (population -N, hall built, timer 20 / 60 / 200 / 10 / 2, small food store untouched); full food
store cut to half the new threshold, right after the population change; the news (filled from the text key by a fake
`CyTranslator` that substitutes `%s1_name` / `%d4_name` as the game does; check_py confirms the stub's template is
the text file's) to players 1, 2, 4 (alive, not
the owner; player 3 dead), text and plot; from exactly N+100 the city keeps 100; doOutcome refused (nothing changed)
at N+99, N and 1 citizens, in a foreign city and without a city; hall already present (not added twice); hall Type
missing (no call, no error, the rest happens); **exception paths**: a failing changePopulation, changeHasBuilding,
changeHappinessTimer, addMessage, getText or speed lookup, and a plot without API, each caught and logged once; getDisplay text,
at speed 300, its fallback when a lookup fails, and with a broken plot. Cross-ship: all six ships stacked in a city of
170 - Alpha Centauri (170 -> 150) and Barnard's Star (150 -> 126) depart, the other four are refused; in a city of 450
all six depart and 270 stay. Limits: the fakes are my reading of the bindings; the real `addMessage`, growth arithmetic
and the DLL's culture are not exercised.

Source checks in the same run: `AI_unitValue` gives a MERCHANT-only unit 0 (the AI never trains a worldship);
`AI_outcomeMission` is called only from `AI_workerMove` and `AI_subduedAnimalMove` (an AI never departs);
`changePopulation` has no clamp; `AI_assignWorkingPlots` removes surplus citizens.

## Validators

```
python HZ\tools\hz_validate.py HZ\staging\AX
  files: 8  (BuildingInfo, EventInfo, EventTriggerInfo, MissionInfo, OutcomeInfo, TEXT, UnitArtInfo, UnitInfo)
  new buildings: 7 (WW 0, NW 1, regular 6); events: 24; triggers: 8; text keys: 83
  ERRORS: 0   WARNINGS: 6   <- "no <PrereqTech>" on the six event-only halls: intended (QZ / SR / SA); the earlier
                               "not referenced" warning on TXT_KEY_HZ_AX_DEPARTURE_NEWS (read by the Depart Python only)
                               no longer appears with the current validator
python HZ\tools\hz_validate.py HZ\staging  -> no AX line except those six warnings (the tree's errors belong to
  AN / AS feature batches in progress and _spike3d)
python _work\verify_ax.py   -> verify_ax: 2945 checks, all passed
python _work\gen_ax.py      -> self-check OK
```

## Sources for the facts

Barnard's Star: Basant et al. 2025, ApJL 982 L1 (four sub-Earths, MAROON-X + ESPRESSO); AAS Nova 2025-03-11.
Alpha Centauri A candidate: Beichman / Sanghi et al. 2025 ApJL (JWST MIRI, August 2024 image, not recovered 2025);
Science News, Universe Today, Aug 2025. Teegarden's Star: Zechmeister et al. 2019 (CARMENES), Dreizler et al. 2024
(planet d); NASA Exoplanet Archive. Tau Ceti: Feng et al. 2017; NASA Exoplanet Archive (status disputed). Epsilon
Eridani b: Mawet et al. 2019, Llop-Sayson et al. 2021; IAU NameExoWorlds 2015 (Ran / AEgir). Ross 128 b: Bonfils et
al. 2018 (HARPS, announced 15 Nov 2017). Goddard, "The Ultimate Migration" (January 1918, printed 1972): Centauri Dreams
2013-05-06. Project Hyperion 2025 / Chrysalis: i4is results (23 July 2025), Centauri Dreams 2025-08-12. Dyson,
"Interstellar Transport", Physics Today, October 1968. Voyager heliopause crossings 2012 / 2018 at about 122 / 119 AU.
Solar gravitational focus begins at about 550 AU.

## Fact-check of 2026-11-13 (`review_parts\R6_facts_misc.md`, section AX) - all 8 items applied in `gen_ax.py`

1. SILENCE: a solar conjunction only happens for destinations near the ecliptic (Ross 128, Teegarden's), so the cause is
   now a storm on the Sun that fills the band with noise. 2. FIRST_CHILD: "her descendants, ten generations on" (the
   voyages are 8 to 15 generations long). 3. HELIOPAUSE: distance hedged ("beyond a hundred times the Earth's distance,
   about 120 where the Voyagers crossed, farther on other headings"), lag "a day or so". 4. Tau Ceti pedia: one of the
   four signals ruled out, the other three "confirmed but disputed" in the NASA archive. 5. THE_FOCUS: the focus is a
   line starting at 550 AU; the ship reached its start and could not steer to hold one target. 6. SUN_A_STAR: the Sun
   "barely" shows a disc at 30 AU (64 arc-seconds). 7. Epsilon Eridani b: "about every seven and a third years".
8. Chrysalis: "up to 2,400 people". Re-run afterwards: gen self-check OK, verify_ax 2878 checks passed, check_py all
passed (291 stub checks, python24.dll and Python 3 identical), hz_validate ERRORS 0 / WARNINGS 6 (the halls).

## Review B of 2026-11-13 (`review_parts\R6_review_B.md`, section AX) - decisions applied

1. AX-2 (major): `bFood` removed from the six ships; the help text no longer says the city stops growing.
2. AO-1 / AX-1 (major): the five great-person UNIT grants replaced by two settled great specialists each (see "The
   letters"). **The halls keep their 3 Great Scientist points** (`GreatPeopleUnitType UNIT_SCIENTIST`): a great person
   born from them appears in the orbital city and cannot leave it, but it can still settle there or use its in-place
   actions, and an orbital megacity already makes great-people points from its specialists anyway (the live C2C space
   wonders do the same). Content with that; drop the two tags if not.
3. AX-5: `Capture` removed - a defeated worldship is destroyed; help line "a defeated worldship is destroyed and lost for
   ever".
4. AX-6: the news line comes from `TXT_KEY_HZ_AX_DEPARTURE_NEWS` via `CyTranslator().getText`; the stub harness covers it
   (fake translator, template checked against the text file, a failing getText is caught).
5. AX-4: decided later by team-lead - paced `iWeight -1` letters with `hzAtlasStoryTurn`, in voyage order (see "The
   letters").
6. AX-3 (gold buys ships) and AX-7 (liners refill a departed city): unchanged, stated plainly under "Not sure" 0 and 1.
Re-run: gen self-check OK; verify_ax 2928 checks passed; check_py all passed (118 static + 297 stub checks, python24.dll
and Python 3 identical); hz_validate ERRORS 0 / WARNINGS 7.

## Not sure / for the reviewer

0. **Liners refill a departed city (review B AX-7, no change).** The round-3 Emigrant Liner and Exodus Fleet add +3 / +10
   citizens to an orbital city up to its food ceiling, and a departed city is below it: two to four Exodus Fleets from
   Earth undo a departure. Defensible (the people come from Earth); the guide should present it as a strategy.
1. **Gold buys every ship in a rich game (review B AX-3, no change).** No XML tag forbids hurrying a unit;
   `iHurryCostModifier 10000` (house rule) makes it cost 100 times
   the usual gold. The user's treasury (1.3 billion) could still buy a ship. A true "cannot be hurried" needs an engine
   or Python change - not done.
2. **Letter order** (superseded by the pacer, see "The letters"; kept for the record). Before the pacer each letter
   fired on its own random roll, so "the first child" could arrive after "the Sun became a star". Non-quest events expire from the occurred list after two turns (round-5
   finding), so `PrereqEvents` cannot chain them; a chain would need quest events (round-5 machinery) or a Python
   `PythonCanDo`. Each letter is written to stand alone and its light-lag is self-consistent.
3. **A player with several halls gets each letter once**, not once per ship; `%s5` names one hall of the picked city.
4. **Two humans building the same ship**: the first to finish takes it; the other's queue entry becomes impossible
   (world limit) - production behaviour for a maxed-out unit was not traced.
5. **A ship traded or gifted to an AI** (C2C has unit-trade valuation) would never be used and would be lost to the
   world. Not guarded.
6. **`isDisorder` includes the owner's anarchy**: no departure during a revolution.
7. **The +1 happiness celebration** is flavour in a megacity (TEMP_HAPPY 1); it also blocks a QP troupe show in that
   city for 20 turns (QP's one-show-at-a-time gate reads the same timer).
8. **Food-store cap** is my addition (prevents an instant regrow); harmless if the store is already low.
9. **Model**: the Seedship model at scale 0.85 is untested by eye; all six ships look alike, only the buttons differ.
10. **Teegarden's Star at Astroengineering (x133)**: chosen for the ladder; any Stellar tech after x132 would do.

## In-game test list (proposed bench steps X1-X8; every API name is bound)

1. Load: PythonErr.log empty (six blocks compiled); `getInfoTypeForString` > -1 for MISSION_HZ_DEPART,
   OUTCOME_HZ_WORLDSHIP_DEPART, the six units, yard and halls.
2. Yard gate: `canConstruct(yard, True, False, False)` False in an orbital city of 120, True at 121; False on Luna,
   Mars and Earth.
3. Train: `canTrain(UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI, False, False, False, False)` True in the yard city, False
   elsewhere; after `initUnit` + kill, False everywhere (world limit counts created units).
4. Depart: ship in the yard city of 300: `canStartMission(MISSION_HZ_DEPART)` True; push: population 280, hall
   present and active, culture +10,000 x speed, happiness timer 20 x speed, food <= half threshold, unit gone,
   a message in another human player's log; city of 119: False.
5. A turn later: no unassigned citizens, `getSpecialistPopulation` + worked plots = population.
6. Letters: with a hall present, `initTriggeredData(trigger, True, cityId, ...)` for each of the 8; the popup names
   the city and the hall; every choice applies; the paid choices add two GREAT_* specialists to the city (free
   specialist count +2), which survive a modifier recalculation (event replay).
7. Capture the hall city: the hall is gone; the yard too (bNeverCapture).
8. AI soak: no AI player owns a worldship or a yard-built unit. Needs eyes: Depart button and hover, the model,
   the news line, the event pictures.
