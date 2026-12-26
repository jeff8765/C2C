# Batch QP - Travelling players (round 4 "Curiosities": 9 troupes + the "Perform" action)

Files (all below `HorizonsDev\staging\QP\`):

| file | content |
|---|---|
| `Modules\Horizons\Horizons_QP_CIV4UnitInfos.xml` | 9 units; each has ONE `<Action>` (`MISSION_HZ_PERFORM`) with TWO outcomes: show at home, show on tour |
| `Modules\Horizons\Horizons_QP_CIV4OutcomeInfos.xml` | `OUTCOME_HZ_PERFORM_HOME` (friendly territory only), `OUTCOME_HZ_PERFORM_TOUR` (friendly + neutral, never hostile / NPC) |
| `Modules\Horizons\Horizons_QP_CIV4MissionInfos.xml` | `MISSION_HZ_PERFORM` ("Perform"), tag set of core `MISSION_ENTERTAIN_CITY`, EntityEventType NONE, own button |
| `Modules\Horizons\Horizons_QP_CIV4ArtDefines_Unit.xml` | 9 art defines, each a verbatim copy of a live define with a new Type + Button (XSD-valid) |
| `XML\GameText\Modules\Horizons\Horizons_QP_CIV4GameText.xml` | 33 keys: name / `_HELP` / `_PEDIA` per unit, mission name + help, two outcome names + messages |
| `art_requests_QP.tsv` | 9 `icon` rows (item `unit`) + the mission button `hz_perform` (item `button`) |
| `_work\gen_qp.py` | generator of all of the above + `py_check\<PythonName>.py` + `py_check\table.txt` |
| `_work\survey_*.py` / `.txt` | read-only survey helpers (entertainment buildings, gates, tech implications, live art defines) |
| `py_check\` | the 18 blocks as `.py`, `check_py.py`, `stub_test.py`, `run_py24.ps1` (copied unchanged from OU), outputs |

Re-run: `python _work\gen_qp.py`, then `python py_check\check_py.py`. No existing file is changed; no core-file change is needed.

Validator: `staging\QP` -> `files: 5 (MissionInfo x1, OutcomeInfo x1, TEXT x1, UnitArtInfo x1, UnitInfo x1)`, `text keys: 33`,
**ERRORS: 0   WARNINGS: 0**. Whole tree `staging` -> `files: 98`, **ERRORS: 0   WARNINGS: 6** (2 are batch LD's leader names,
4 are batch QZ's event-only memorial buildings without PrereqTech; none is QP's).

## The design in one paragraph

Build a troupe in a city with a fitting entertainment building, walk it to a city and press **Perform** (the troupe is used
up). **In one of your own cities**: a burst of culture (the DLL's own outcome culture, scaled by game speed), +1 happiness for
10 turns (the city's happiness timer); from the Troubadours onwards the players also stay on as a **free resident
specialist** - Artist for Troubadours and Commedia Troupe, Celebrity for the four later ones - while the city has fewer than
**three** resident troupes (the three earliest troupes leave no resident: review of 2026-11-12). **In a city of a
civilization you are at peace with**: ticket money for you (the DLL's own outcome gold, half the troupe's cost), the same
burst of culture and the 10 happy turns for the HOST city (on the host's own culture account), and the host's ruler likes
you +1 ("Past events have brought our people together") while that "extra" attitude is below **+1** - once per
civilization. Never in a city in disorder, under occupation or
in anarchy; never in a city that is already celebrating (running happiness timer) - which is also the anti-stack ceiling:
one show per city at a time.

## The troupes

Costs, culture and gold are raw XML values (= Normal speed); the game scales all three by the speed percent.

| unit | era | tech (x) -> obsolete / upgrade | cost | trained in a city with | home show | tour |
|---|---|---|---|---|---|---|
| Bone-Flute Band | Prehistoric | Celebration (15) -> Folk Music / Epic Singers | 60 | Music Hut, Dance Hut or Dance Hall | 30 culture, +1 happy 10 t, no resident | 30 gold; host 30 culture, +1 happy 10 t, attitude +1 (once per civilization) |
| Epic Singers | Ancient | Folk Music (21) -> Drama / Thespian Wagon | 90 | Music Hut, Dance Hut, Dance Hall, Puppet Theater or Storyteller | 45, no resident | 45 gold; host 45 |
| Thespian Wagon | Classical | Drama (39) -> Chivalry / Troubadours | 200 | Theatre, Drama School or Odeon | 100, no resident | 100; host 100 |
| Troubadours | Medieval | Chivalry (48) -> Free Artistry / Commedia Troupe | 360 | Bardic Circle, Music School or Odeon | 180, Artist | 180; host 180 |
| Commedia Troupe | Renaissance | Free Artistry (52) -> Romanticism / Circus Caravan | 410 | Theatre, Drama School or Carnival | 200, Artist | 205; host 200 |
| Circus Caravan | Industrial | Romanticism (62) -> Electronics / Touring Band | 620 | Carnival or Hippodrome | 300, Celebrity | 310; host 300 |
| Touring Band | Atomic | Electronics (75) -> Holographics / Hologram Revue | 1050 | Jazz Club, Night Club, Dance Hall, Recording Studio or Major League Stadium | 500, Celebrity | 525; host 500 |
| Hologram Revue | Nanotech | Holographics (102), end of the Earth line | 3000 | Holographic Theater, Virtual Reality Theater, High-Tech Cultural Enrichment or Holodeck | 1500, Celebrity | 1500; host 1500 |
| Zero-G Acrobats | Transhuman | Weightless Flight (113), space troupe | 5600 | (orbital city) Zero-G Games Arena or Holographic Amphitheatre | 2800, Celebrity - orbital cities only | 2800; host 2800 - orbital cities only |

All nine: Combat `UNITCOMBAT_ENTERTAINER` (as the live Story Teller / Bard / Entertainer / Celebrity), `DefaultUnitAI` and the only
`UnitAI` = `UNITAI_MERCHANT`, `Capture` `UNIT_CAPTIVE_CIVILIAN`, `iAdvancedStartCost` -1, `bRivalTerritory` 1 (may enter
territory without open borders, as the live entertainers), no property manipulators, no constructible buildings, no combat.
Earth troupes: `MAPCATEGORY_EARTH`, `SPECIALUNIT_PEOPLE`, foot sub-combats with `GROUP_PARTY`, 2 moves (3 for Touring Band and
Hologram Revue). Zero-G Acrobats: hull of the installed OU Emigrant Liner (`MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`,
Sun impassable, all-terrain / impassable / ignore-terrain-cost, 24 moves) - it can only be trained, move and perform in orbital
space. Each troupe is obsolete exactly when its upgrade becomes available (checked); every unit has at least one gate building
already available at its own tech (checked through the tech prerequisites).

### Why nine (the brief says "about 7")
One troupe per era from Prehistoric to Transhuman except Information, so that the first three eras (where the player's game
is) get three troupes and the Earth line does not stop at the Atomic era. The guide's own example list had eight. If nine is
too many, the Hologram Revue is the one to drop (set the Touring Band's `ObsoleteTech` / `UnitUpgrades` to nothing).

## Numbers and the reasons for them

* **Cost** about 1.3x a same-era civilian unit of the live mod (Supply Merchant x11 47, Supply Caravan x25 115, Bard x31 151,
  Immigrant x35 235, Entertainer x45 250, Vaudeville Troupe x64 540, Celebrity x77 886, Cislunar Settler x100 2435, Deep Space
  Settler x111 4850). The three earliest troupes leave no resident since the review and cost 60 / 90 / 200 (no ordinary
  building or unit of the live mod gives a city a free specialist before x42; the first ordinary ones are the Seminary x42,
  Grand Estate x43 and Apprentice Workshop x45, so residents start with the Troubadours at x48). Unit costs scale with game
  speed (`getHammerCostPercent` = speed percent, era train percent 100 in every era, CvPlayer.cpp:7088-7176).
* **Culture** about half the cost, `Adapt ADAPT_DEFAULT` = x speed percent (CvGameObject.cpp:1602-1627; ADAPT_DEFAULT equals
  iSpeedPercent in all nine game speeds). At Normal speed the culture levels are POOR 20, MINISCULE 65, FLEDGLING 130, MINOR 260:
  an early show visibly lifts a young city one or two culture levels ("watch a city light up"). For comparison: live Story
  Teller's Entertain 4, Great Artist's Great Work 4,000.
* **Ticket money** half the cost (review: the live Wealth process converts 50 percent, and only from Currency x33,
  CIV4ProcessInfo.xml 23-30); no profit loop, and no better production-to-gold converter than the game's own.
* **Happiness** +1 (`TEMP_HAPPY` = 1, GlobalDefines.xml:915) for 10 turns x speed percent / 100, at least 2 (Python).
* **Resident specialist**: Artist (+4 culture, +1 research, 3 Great Artist points) or Celebrity (+3 gold, +1.5 happiness). For
  scale: Music Hut (25) +1 culture +1 happy; Theatre (270) +3 culture +2 happy + 2 artist slots; Movie Theatre (830) one FREE
  Celebrity + more; Apprentice Workshop (332) five free specialists.

## Ceilings (so that a stack of troupes cannot be abused)

1. **One show per city at a time.** Both outcomes refuse a city whose happiness timer runs (`getHappinessTimer() > 0`) and both
   start it. The DLL re-runs `isPossible` for every unit of a stack before it executes (CvSelectionGroup.cpp:1891-1897 ->
   CvUnit.cpp:10497 -> CvOutcomeList.cpp:122-131 -> CvOutcome.cpp:994), so in a stack of five exactly one performs and the
   other four keep their turn and stay alive (stub-tested, home and abroad). Consequence: a city that already has temporary
   happiness from an event or a wonder (The Motherland Calls, CvEventManager.py:2339) cannot host a show until it runs out;
   the help text says "One show at a time: not in a city ... already enjoying temporary happiness".
2. **At most three resident troupes per city**: `getAddedFreeSpecialistCount(ARTIST) + (CELEBRITY) >= 3` -> the show still
   runs (culture, happiness) but nobody settles; the hover says so before the player clicks.
3. **Attitude +1, once per civilization**: the host's `AI_getAttitudeExtra(you)` must be below 1 for +1 (review: was 2;
   the Cautious band is -2..+2 and Pleased starts at +3, `AI_getAttitudeFromValue`, CvPlayerAI.cpp:6561-6580). The bucket is
   shared with events and with live wonders (Taipei 101 gives +3, CvEventManager.py:1345), so a civ already at +1 or more
   gains nothing from shows, and a civ below 0 can be won back step by step up to +1.
4. The troupe is always used up (the Action's default `bKill`), and gold never exceeds the troupe's own cost.

## Engine facts (DLL source `HorizonsDev\engine\c2c\Sources`, this build)

* **Running an Action** - `CvUnit::doOutcomeMission` (CvUnit.cpp:10471-10516): `isPossible` -> `CvOutcomeMission::execute`
  (CvOutcomeMission.cpp:180-209: gold cost, ONE outcome of the list, `finishMoves`) -> kill if the Action's `bKill`, default
  true (CvOutcomeMission.cpp:26, read at :217). No `bKill` tag anywhere in QP (checked), so each troupe dies exactly once.
* **Two outcomes in one list** - `CvOutcomeList::isPossible` is "any outcome possible" (CvOutcomeList.cpp:39-53);
  `execute` sums the chances of the POSSIBLE outcomes only and rolls among them (:115-170). Home and tour each have chance 100
  and their Python splits every city plot (own owner / other owner), so exactly one runs, at 100 percent (stub-tested for
  own, foreign, NPC and enemy cities). The hover lists only the possible one (`buildDisplayString`, :268-315).
* **Territory flags** - `CvOutcome::isPossible` (CvOutcome.cpp:415-454): unowned -> neutral flag; NPC owner -> barbarian flag;
  at war -> hostile flag; own team or a vassal -> friendly flag; anyone else -> neutral flag. Defaults: friendly / neutral /
  hostile TRUE, barbarian FALSE (CvInfos.cpp:25972-25985, read :26012-26015). HOME = friendly only; TOUR = friendly + neutral
  (a vassal's or teammate's city is "friendly" but another owner -> tour). The Python also refuses NPC cities and war
  (`CyTeam.isAtWarWith`) so that a wrong flag could not open a hostile city.
* **Native outcome effects go to the OWNER's nearest city.** `CvOutcome::execute` (CvOutcome.cpp:1087-1187) applies yields,
  culture, great-people points, properties, `iHappinessTimer`, `iPopulationBoost` to `GC.getMap().findCity(x, y,
  kUnit.getOwner(), ...)` - never to a foreign city the unit stands in. Gold / research (:1189-1234) go to the owner's
  treasury. Therefore: home show = native culture (lands in the city the troupe stands in, distance 0) + Python; tour = native
  gold only + Python for everything that concerns the host. Native effects are worth having: they are shown in the hover
  (`buildDisplayString`, :1701-1965, "40[culture] to nearest city") and in the message after the show (`AddDLLMessage`,
  :1286-1290: "A full house! ( 40[culture] to Rome )" / "Sold out on tour! ( 60[gold] )").
* **Happiness timer** - one counter per city: +`TEMP_HAPPY` while > 0 (CvCity.cpp:5821-5824), -1 per turn (:1427-1430),
  `changeHappinessTimer` adds (:9637-9646). Bound as `CyCity.getHappinessTimer` / `changeHappinessTimer`
  (CvPythonCityLoader.cpp:165-166). The native `iHappinessTimer` is a plain int (CvOutcome.cpp:1500) and cannot scale with game
  speed, which is why the timer is set in Python (10 x speed percent / 100).
* **Free specialists** - `CyCity.changeFreeSpecialistCount` calls `changeFreeSpecialistCount(e, n, bUnattributed = true)`
  (CyCity.cpp:1472-1475 -> CvCity.cpp:13992-14000). Unattributed specialists are kept in their own array, re-added when the
  city recalculates its modifiers (CvCity.cpp:22267-22273), carried over when the city changes hands (CvPlayer.cpp:2504, 2633)
  and returned by `getAddedFreeSpecialistCount` (:13962). Settled great people use the same flag (CvUnit.cpp:9990) but join as
  GREAT_* specialists, and no live Python adds plain Artists or Celebrities, so the added count of those two types = resident
  troupes (plus the rare culture hero that joins as a Celebrity - it counts as a resident too). Events add free specialists
  without the flag (CvCity.cpp:18708) and are re-applied by the event replay of a recalculation (`adjustModifiersOnly`,
  CvPlayer.cpp:21731), so they never count as residents.
* **Culture for the host** - `CyCity.changeCulture(ePlayer, n, bPlots)` -> `changeCulture(e, n, bPlots, true)`
  (CyCity.cpp:1282-1285), the same call the native outcome makes for the owner (CvOutcome.cpp:1118). QP credits the HOST
  player, so a show abroad strengthens the host's own borders and never builds cultural pressure against the AI.
* **Attitude** - `AI_getAttitudeVal` adds `AI_getAttitudeExtra(ePlayer)` (CvPlayerAI.cpp:6679); `AI_changeAttitudeExtra`
  updates the attitude cache (:16608-16623); the diplomacy screen shows it as "+N: Past events have brought our people
  together" (CvGameTextMgr.cpp:30019-30025, TXT_KEY_MISC_ATTITUDE_EXTRA_GOOD). Saved with the game (:20446, :20569).
* **isDisorder** = occupation or the owner's anarchy (CvCity.cpp:5384-5387); C2C has no unhappiness "disorder".
* **Training gate** - `CvCity::isPlotTrainable` (CvCity.cpp:1952-2006): an OR-building must be ACTIVE (replaced or
  resource-less buildings fail) unless the team finds it obsolete; when every OR-building is obsolete the gate is waived (the
  troupes are obsolete long before that). Replacement chains were checked: the Dance Hut is replaced by the Dance Hall and
  Night Club, the Music Hut by the Music School, the Storyteller by the Library, the Hippodrome by Royal Tournament / Speedway,
  the Holographic and VR theatres by High-Tech Cultural Enrichment (which is in the Hologram Revue's list). `CvPlot::canTrain`
  also requires the unit's map category on the city plot (CvPlot.cpp:12326; plot categories come from the terrain,
  :13457-13466), so the Zero-G Acrobats can only be trained in cislunar / solar-system cities.
* **Hover** - the "Perform" button appears only where an outcome is possible (`CvOutcomeMission::isPossible` ignores
  `bTestVisible`, CvOutcomeMission.cpp:76-130; CvSelectionGroup.cpp:1189-1209); hovering shows the mission help, "Will consume
  the unit" and "100%: Home Show ( ... )" / "100%: Show on Tour ( ... )" (CvDLLWidgetData.cpp:3325-3361).

## The embedded Python

18 blocks (`HzQpHome<Troupe>`, `HzQpTour<Troupe>`), generated from two templates. Rules followed (memory
`c2c-outcome-mission-python`, all checked by `check_py.py`): no leading comment and no `#` at all, no `<` / `&` / `%`
(comparisons are written `3 > residents(city)`), tabs only, no blank lines, last line an indented `return`; Python 2.4 only
(no conditional expression, `with`, `as`, `finally`, `any`, `format`, true division); `isPossible`, `doOutcome` AND
`getDisplay` are one `try` / bare `except` each (an exception would reach `extract<bool>` / `extract<std::wstring>` with
NULL, CvOutcome.cpp:586 and :1957); `getAIValue` returns the int 0; the functions use the `plot` argument, never
`unit.plot()` (the DLL may evaluate another plot, `isPossibleInPlot`, CvOutcome.cpp:692-919); PythonNames unique and free.

API used - every call checked on the class its receiver really is, in the binding file, with the C++ argument count:
`CyGlobalContext.getInfoTypeForString/1, getPlayer/1, getTeam/1, getGame/0, getGameSpeedInfo/1, getDefineINT/1`
(CvPythonGlobalContextLoader.cpp); `CyGame.getGameSpeedType/0` (CyGameInterface.cpp); `CvGameSpeedInfo.getSpeedPercent/0`
(CyInfoInterface2.cpp); `CyTeam.isAtWarWith/1` (CyTeamInterface.cpp - NOT `isAtWar(bool)`, which means "at war with anybody");
`CyPlayer.AI_getAttitudeExtra/1, AI_changeAttitudeExtra/2`; `CyCity.getOwner, getTeam, isNPC, isDisorder, isOccupation,
getHappinessTimer, changeHappinessTimer/1, getAddedFreeSpecialistCount/1, changeFreeSpecialistCount/2, changeCulture/3`;
`CyPlot.getPlotCity, getTerrainType`; `CyUnit.getOwner, getTeam`. The three non-"Loader" files are published by
`DLLPublishToPython` (CvDLLPython.cpp:114-127; checked), and every one of these calls has live Python precedents
(`GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()` in CvRandomEventInterface.py:2449, `isAtWarWith` in
BUG/TradeUtil.py:111, `AI_changeAttitudeExtra` in CvEventManager.py:1448, `getAddedFreeSpecialistCount` in
CvEventManager.py:2122, `getDefineINT("TEMP_HAPPY")` in Civ4lerts.py:428).

### `py_check` - what was run (2026-11-12) and the result

`python py_check\check_py.py` -> `py_check\check_output.txt`: **316 static / structural checks and 887 stub checks, 0
failures, exit code 0** (rerun after the review of 2026-11-12; 902 before, the three troupes without residents have no cap
scenarios). The stub test ran twice, under Python 3 and **inside the game's own `python24.dll`** (Python 2.4.1,
32-bit PowerShell host, game not started; runner copied unchanged from batch OU), and the two result files are identical
apart from the interpreter line:

```
== 5. stub test (fake unit / plot / city / player / team / game objects)
  host: embedded interpreter: Python 2.4.1 (#65, Mar 30 2005, 09:13:57) [MSC v.1310 32 bit (Intel)]
  host: PyRun_SimpleString returned 0
  ok    Python 3 run: RESULT: all 887 checks ok
  ok    game's python24.dll run: RESULT: all 887 checks ok
  ok    that run really was Python 2.4: interpreter: Python 2.4.1
  ok    Python 2.4 and Python 3 result files are identical apart from the interpreter line
CHECK RESULT: all checks passed
```

Static sections: (1) the 18 blocks equal the `.py` files after a port of `preparePython`, names unique and shadowing no
module / live or staged PythonName; (2) Python 2.4 screen; (3) API binding + arity on the inferred receiver class; (4) the
Action and both outcomes (MISSION_HZ_PERFORM, no bKill, no gold cost; home = native culture `Adapt(ADAPT_DEFAULT, c)` and
nothing else native; tour = native gold `Adapt(ADAPT_DEFAULT, g)` and nothing else), every Python constant against the
design table (10 turns, host culture = home burst, cap 3, attitude cap 2, specialist type), culture credited to the HOST,
attitude of host towards guest, the home / tour owner split, the timer gate in both, the terrain test only for the Zero-G
Acrobats, techs / obsolete / upgrade chain, `UNITAI_MERCHANT` only, map categories, gate buildings live and reachable at
the unit's tech, help texts naming every number and gate building, outcome flags, mission button, the art request rows,
and two source checks: `AI_unitValue` gives a MERCHANT-only unit value 0 (CvPlayerAI.cpp:10717-10736) and
`AI_outcomeMission` has exactly two callers, `AI_workerMove` and `AI_subduedAnimalMove` (CvUnitAI.cpp:2158, 6334).
Stub scenarios per home block (48-50 checks; 37 for the three troupes without residents): no city, own city, foreign city, disorder, occupation, running timer, twelve
terrains (Zero-G: only the four open-space ones), speeds 100 / 300 / 1000 / 50 / 25 percent (timer 10 / 30 / 100 / 5 / 2),
six resident mixes around the cap (Artists and Celebrities counted together; for the three early troupes instead: never a
specialist call, whatever the city holds), a stack of five (one show), specialist type missing, a failing API call (caught,
logged once), doOutcome in a foreign city (nothing), objects without API. Per tour block (49): own / foreign / NPC / at war /
at war with someone else / disorder / occupation / timer, terrains, speeds (culture x speed / 100 on the host's account), six
attitude starting values (0 -> 1, 1 -> 1, 2 -> 2, 5 -> 5, -3 -> -2, -1 -> 0), a stack of five, a tour of three cities of one
host (attitude stops at +1, every city gets its culture), failing API,
doOutcome in an own city (nothing). Plus a partition test per troupe (own -> home, foreign -> tour, NPC / war -> none).
Limits: the fakes are my reading of the bindings; the DLL's own culture / gold / message and the real AI are not exercised.

## The AI is never harmed

* It never trains a troupe: `AI_unitValue` returns 0 for every unit AI of a unit whose only UnitAI is `UNITAI_MERCHANT`
  (`case UNITAI_MERCHANT: break;` leaves `bValid` false, CvPlayerAI.cpp:10724-10736) - the same reason the installed OU liners
  are never built by the AI. No property manipulators, so property-control requests cannot pick them either.
* It never performs: `AI_outcomeMission` is only called for workers and subdued animals (CvUnitAI.cpp:2158, 6334); a troupe
  that ends up under AI control (human autoplay) runs `AI_merchantMove` (:6174), which finds nothing to do (no trade,
  discover, hurry, join or construct ability) and retreats to a city.
* Shows abroad take nothing from the host: the gold is created for the guest; the host gets culture on its own account,
  happiness and a better opinion of the guest. A captured troupe becomes a civilian captive, which the AI knows how to use.
  No free units, no upkeep for the AI.

## Art

Every model is one that live units already show; only the ten buttons are new (`Art/Interface/Buttons/Horizons/hz_*.dds`,
requested in `art_requests_QP.tsv`; the build step packs `item = unit` and `item = button` rows as plain buttons).
Mesh group 0 is the copied define (it supplies the button); the other groups point at live defines:

| unit | group 0 (copied define) | further groups |
|---|---|---|
| Bone-Flute Band | ART_DEF_UNIT_TENGRI_MISSIONARY (shaman with frame drum) | ART_DEF_UNIT_BAND_FEMALE, ART_DEF_UNIT_BAND_MALE (Ancestral Band) |
| Epic Singers | ART_DEF_UNIT_STORY_TELLER | ART_DEF_UNIT_ENTERTAINER_GREEK |
| Thespian Wagon | ART_DEF_UNIT_WORKER_WAGON (horse-drawn wagon) | ART_DEF_UNIT_ENTERTAINER_GREEK |
| Troubadours | ART_DEF_UNIT_BARD_MEAST | ART_DEF_UNIT_ENTERTAINER (Great Artist model) |
| Commedia Troupe | ART_DEF_UNIT_ENTERTAINER x2 | ART_DEF_UNIT_WORKER_WAGON (their cart) |
| Circus Caravan | ART_DEF_UNIT_PIONEER_CHILD (covered wagon train) | ART_DEF_UNIT_HORSEMAN (rider), ART_DEF_UNIT_CELEBRITY (ringmaster) |
| Touring Band | ART_DEF_UNIT_CELEBRITY | ART_DEF_UNIT_CELEBRITY_MEAST, ART_DEF_UNIT_ENTERTAINER_MODERN |
| Hologram Revue | ART_DEF_UNIT_WORKER_ANDROID (stage technician) | ART_DEF_UNIT_CELEBRITY |
| Zero-G Acrobats | ART_DEF_UNIT_SPACECRAFT_SETTLER (shuttle of the live space settlers) | - |

No dancing bear and no circus elephant (tone rule: no animal cruelty). The mission uses `EntityEventType NONE` because the
wagon, wagon-train and shuttle models have no great-person animation (OU's precedent).

## Text

Names checked against `hz_names.json` and all staged batches. Pedia 139-157 words, real history, legends flagged:
Bone-Flute Band - Hohle Fels / Geissenklosterle flutes, Mezin mammoth bones read as percussion instruments (the Divje Babe
bone was dropped in review: round 1 has a whole wonder about it); Epic Singers - Gilgamesh, Demodokos in Odyssey 8, Milman Parry and Albert Lord in Yugoslavia, Avdo Mededovic's 12,000
lines; Thespian Wagon - Thespis (c. 534 BC), Horace's wagon "whether history or a good story", the Artists of Dionysus;
Troubadours - Occitan, William IX, the trobairitz, jongleurs, 2,500 poems but melodies for a tenth; Commedia Troupe - the
Padua contract of 25 February 1545, masks, Isabella Andreini, the slapstick; Circus Caravan - Philip Astley 1768, the 13-metre
ring, the Royal Circus of Charles Hughes and Charles Dibdin 1782 (who coined "circus" is contested, so both are named), J. Purdy Brown's tent 1825; Touring Band - swing one-nighters, Duke Ellington's
Pullman cars, Shea Stadium 15 August 1965; Hologram Revue - Pepper's ghost 1862 (Dircks and Pepper), "hologram" concerts that
were not holograms; Zero-G Acrobats - Jules Leotard 1859, Jingle Bells on Gemini 6A (December 1965, the first musical INSTRUMENTS in space - Vostok 3/4 cosmonauts had sung in 1962). C2C units have no
`<Strategy>` tag, so (as in batch UA) the strategy sentence is the last line of the `_HELP` text, after five bullets that say
exactly what Perform does, where the troupe is trained and that amounts scale with game speed.

Fact-check of 2026-11-12 (coordinator, sources checked), applied in `gen_qp.py`: Zero-G "first music in space" ->
"first musical instruments played in space"; Circus Caravan names Hughes AND Dibdin; Bone-Flute Band "a set of drums" ->
"a set of percussion instruments".

## Review of 2026-11-12 (R4_review.md findings 1-3, coordinator's decisions) - applied

1. The Bone-Flute Band, Epic Singers and Thespian Wagon leave NO resident (their own home template without any specialist
   call; `spec=None` in `gen_qp.py`) and cost 60 / 90 / 200; culture burst 30 / 45 / 100. Residents start with the Troubadours
   (cap 3 as before). Help texts say "then the players move on (troupes stay on as residents from the Troubadours onwards)";
   strategy lines rewritten.
2. `ATT_CAP = 1`: help text "+1 attitude, once per civilization".
3. Ticket money half the cost: 30 / 45 / 100 / 180 / 205 / 310 / 525 / 1500 / 2800.
4. Bone-Flute Band pedia without the Divje Babe sentence (118 words).
`py_check` design table and stub test updated; rerun: 316 + 887 checks, 0 failures (Python 3 and python24.dll identical);
validator `staging\QP` ERRORS 0 / WARNINGS 0, whole tree ERRORS 0 / WARNINGS 6 (none QP's).

## "Automate Tour" (added 2026-11-12, user: "could you add an automate function to the touring groups?")

A real automation button like the missionaries' "spread religion", engine side in the Horizons game DLL `rebuilt6`
(`engine\apply_patches6.py`), content side in this batch:

* `Modules\Horizons\Horizons_QP_CIV4AutomateInfos.xml` - one type-less AutomateInfo (`COMMAND_AUTOMATE`,
  `AUTOMATE_PERFORM`, hot key A, button `hz_perform_auto.dds` = the Perform masks with a badge of two chasing arrows).
  The core file has 19 type-less entries and type-less module entries are appended, so this one is index 19 =
  `AUTOMATE_PERFORM`; it must stay the only module AutomateInfo. The type name is registered by the DLL (core
  `GlobalTypes.xml` untouched). Text: `TXT_KEY_ACTION_HZ_AUTOMATE_PERFORM` (+ `_HELP`).
* `CvUnit::canAutomate(AUTOMATE_PERFORM)`: the unit's UnitInfo has an `<Action>` with `MISSION_HZ_PERFORM`.
* `CvUnitAI::AI_performAutomated` (when the group has moves and no order): a target chosen earlier (kept as the
  group's `MISSIONAI_GREAT_WORK` plot) is kept while the action is still possible there and a way exists. Otherwise
  candidate cities = own cities and the revealed cities of met, non-NPC civilizations at peace, without a running
  happiness timer, not in disorder, not the target of another automated troupe group (own scan of the player's groups,
  not the engine's mission-target cache). Worth: own city 100 + 20 per missing resident (of 3) + 50 if unhappy + 10
  per culture level below 4; foreign city 140 while its ruler's attitude extra towards us is below +1, else 40 (ticket
  money only). The 24 best by worth / straight-line turns are asked the action's own `isPossibleInPlot` (the same
  Python rules as a click), up to 8 reachable ones are path-found (40 turns at most); best = worth / (1 + turns).
  Then: Perform if it stands there, else ONE `MOVE_TO` order for the whole way (no enemy territory, with caution, avoid
  enemy units; the engine drops the order when danger blocks the way and the group chooses again). Nothing possible:
  back to an own city and wait (`MISSION_SKIP`), still automated. A group stays together (one show per city, the next
  troupe goes on); units without the action travel along; no troupe left -> automation off. Every decision goes to
  `Logs\HorizonsTour.log` (only with the game's logging on).
* First version (re-chosen every turn, one turn of movement at a time, exclusion through the engine's mission-target
  cache) left two of three test troupes idle for several turns (run `bench\out\ta4`); the second version above fixed
  it (run `ta5`).
* Tested in the real game (`bench\scenarios\troupe_auto_check.py`, run `ta5`, 16 turns): Troubadours -> Sydney (9
  plots) and performed (timer 10, resident Artist, +190 culture); Commedia -> Melbourne (Sydney taken) and performed;
  Bone-Flute Band waited while both own cities were taken, then went to a foreign capital once it was revealed and
  performed there (host attitude extra 0 -> 1); a Band (no action) is refused the command. PythonErr empty. Travel
  was about one plot per turn on that early-era map (terrain, no roads). The player's save loads and plays a turn on
  this DLL (run `tasave`). Stacks and escorts were not tested (no `joinGroup` in Python).
* The AI never automates units, so AI play is unchanged; the AI still never trains or uses troupes.
* Only the Horizons DLL `rebuilt6` knows `AUTOMATE_PERFORM`. With an older engine (`dllswap.py use ...`) delete the
  AutomateInfos file; `dllswap.py` warns about it.

## Not sure / for the reviewer

1. **Balance of the resident specialist** (settled in review): residents start with the Troubadours (x48), next to the
   live Apprentice Workshop (x45, five free specialists); the three early troupes give the culture burst and the festival only.
2. **The timer gate is shared** with event / wonder happiness: a city that is already celebrating cannot host a show, and a
   show cannot start while another city effect runs. Simple and stack-proof, but a player may wonder why the button is gone;
   the help text explains it.
3. **Attitude cap is absolute** (+1 in the shared "past events" bucket), not "+1 from shows": after Taipei 101 (+3) shows add
   no attitude, and a civ pushed below 0 by events can be raised by several shows up to +1. Tracking "from shows" would need
   saved script data, which I avoided.
4. **"to nearest city"** - the DLL's own hover wording for native culture (TXT_KEY_OUTCOME_NEAREST_CITY); the culture does go
   to the city the troupe stands in.
5. **Foreign city plots**: with `bRivalTerritory` a troupe may enter foreign territory without open borders
   (CvUnit.cpp:5658); I did not trace `canMoveInto` far enough to be certain that every non-hostile foreign CITY tile can be
   entered by a non-combat unit (live Story Tellers and missionaries suggest yes). Test it (step 6 below).
6. **Models** - mixed mesh groups (wagon + walker, wagon train + rider + ringmaster, android + star) are untested by eye; a
   bad mix is cosmetic. The Tengri missionary model is a religious unit's model reused for a prehistoric shaman-drummer.
7. **Celebrity before its usual time**: the Circus Caravan (x62) settles a Celebrity a few columns before the Movie Theatre
   (x69) gives the first free one.
8. **Nine units instead of about seven** (see above).
9. The Epic Singers' gate list includes the Storyteller building, which most cities have replaced with a Library by then -
   harmless (another building of the list opens the gate).

## In-game test list (proposed `bench` steps P1-P10; every API name below is bound in this build)

1. **Load**: PythonErr.log empty (all 18 blocks compiled), no XML error for the module OutcomeInfos / MissionInfos (the first
   Horizons OutcomeInfos file; P2K_CIV4OutcomeInfos.xml is the live module precedent), `GC.getInfoTypeForString` > -1 for
   `MISSION_HZ_PERFORM`, `OUTCOME_HZ_PERFORM_HOME` / `_TOUR` and the nine `UNIT_HZ_*`.
2. **Home show** (initUnit a Troubadours unit in an own calm city): `canStartMission(MISSION_HZ_PERFORM)` True; push it;
   expect city culture +180 x speed / 100, `getHappinessTimer()` = 10 x speed / 100, `getAddedFreeSpecialistCount(SPECIALIST_ARTIST)`
   +1, the unit gone, the message "A full house!". A second troupe in the same city: `canStartMission` False, unit still there.
   A Bone-Flute Band / Epic Singers / Thespian Wagon show: culture 30 / 45 / 100 x speed / 100 and the timer, NO added specialist.
3. **Cap**: city with three added Artists/Celebrities (three resident shows a timer apart, or force with
   `changeFreeSpecialistCount`): after a show no new specialist, culture and timer still applied.
4. **Tour** (troupe in a city of a player at peace): `canStartMission` True; after it: our gold + half the troupe's cost x
   speed / 100 (Bone-Flute Band 30), the host city's `getCulture(host)` + the culture burst, host timer set,
   `host.AI_getAttitudeExtra(us)` 0 -> 1; second show there refused; a show in another city of the same host leaves it at +1.
5. **Refusals**: at war -> False; a barbarian city -> False; own city with `setOccupationTimer(3)` -> False; a city whose
   owner is in anarchy -> False.
6. **Movement**: a troupe can walk into a foreign (peace, no open borders) territory and onto the city tile (bRivalTerritory).
7. **Training gates**: `CyCity.canTrain(iUnit, False, False)` True with a Music Hut and False without any gate building;
   Zero-G Acrobats True in a cislunar city with the Holographic Amphitheatre, False in a Luna city with it and on Earth.
8. **Zero-G**: performs in a cislunar / inner / outer / trans-Neptunian city, the button absent in a Mercury or asteroid city.
9. **AI**: after an autoplay soak the number of `UNIT_HZ_*` troupes owned by AI players is 0.
10. **Save / reload** with residents, a running timer and the attitude bonus; then `recalculateModifiers`-style events (city
    capture) keep the residents. **Needs eyes**: the Perform button and hover text, the mixed models, the ten buttons.
