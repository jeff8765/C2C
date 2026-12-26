# Round 15 "The Long Voyages" - Python specification (design, nothing installed)

Written by `r15-design`, 2026-12-06. `<mod>`, `HZ`, `R15` as in `AGENT_RULES_R15.md`. `SRC` = the engine source the
facts were read in: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources` (rebuilt16, read only). Line numbers of
`HzCrescendo.py`, `HzHistory.py`, `HzDeepTime.py`, `HzAtlas.py` are those of the files installed under
`<mod>\Assets\Python\Contrib` on 2026-12-06. Game Python is 2.4: no `with`, no conditional expression, no `any` / `all`.
A fact without a file and line is marked UNVERIFIED.

## 1. Files (all new; no file of an older round is edited by hand)

| File | What |
|---|---|
| `Assets\Python\Contrib\HzVoyages.py` | ledger, pulse, seeding, markers, bursts, rivals' launches, Landfall rule, story rules, Book facts, the tab |
| `Assets\Python\Contrib\HzVoyagesData.py` | the tables: 12 ships (from `plan\ships_r15.tsv`), stage years, numbers, texts' keys |
| `Assets\Modules\Horizons\Horizons_LV_CIV4EventTriggerInfos.xml` + `..._EventInfos.xml` | ONE pulse trigger `EVENTTRIGGER_HZ_LV_PULSE` (model: `Horizons_LG_CIV4EventTriggerInfos.xml` line 32, `hzGrandeurPulse`) |
| block `# horizons-voyages begin / end` in `Assets\Python\EntryPoints\CvRandomEventInterface.py` | wrappers `hzVoyagesPulse`, `hzVoyagesStory`, written by `tools\integrate.py` (the installer owns that file; blocks of rounds 8-13 are at lines 7073-7497) |
| block `<!-- horizons-voyages begin / end -->` in `Assets\Config\init.xml` | `<events module="HzVoyages"/>` (model: lines 110-118, HzHistory / HzWorldwright / HzDeepTime) |

`tools\integrate.py` must learn the round name `voyages` (two fenced blocks, as it did for `deeptime`). That is the
tools agent's work, not an edit of an older round's file. Removal deletes the two blocks and the new files.

## 2. Data model

One record in the save, never `CyGame.setScriptData`:
`SdToolKit.sdGetGlobal("Horizons", "voyages")` (the way of `HzGrandeur._records`, HzGrandeur.py 217-232, and
`HzCrescendo._records`, HzCrescendo.py 836).

```
{"v": 1,
 "t0": turn of the first pulse in this game (activation),
 "old": [team ids that owned BUILDING_HZ_VOYAGE_FLEET_AWAY at t0],      # section 7
 "p": {iPlayer: {"civ": civilization Type,                               # slot reuse check, as HzGrandeur
                 "ships": {starKey: {"L": launch turn, "T": travel turns, "D": light delay in turns,
                                     "st": highest stage whose news was handled (0 none, 1-4),
                                     "ai": 1 if launched by the rivals' rule, "seed": 1 if found at activation,
                                     "o": 1 if the owner is gone (orphan)}},
                 "tech": {starKey: turn the pulse first saw the ship's technology},    # AI only
                 "last": turn of the AI's last launch}}}
```

Everything else is computed, never stored: with `S` = stage offsets in turns (`plan\ships_r15.tsv`, last line of
`make_tables_r15.py`'s output), the news of stage `s` (1 landfall .. 4 daughter world) reaches home on turn
`L + T + S[s-1] + D`. `T = max(2, ceil(years x speedPercent / 1000))`, `D = max(1, ceil(ly x speedPercent / 1000))`,
`S` = `ceil(colony years x speedPercent / 1000)` with at least 2 turns between stages; all fixed at launch. Speed
percent: `GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()` (HzCrescendo.py 182).

## 3. The pulse

`EVENTTRIGGER_HZ_LV_PULSE`: `iWeight -1`, recurring, `PrereqOrTechs TECH_HZ_GENERATION_SHIPS`, `PythonCanDo
hzVoyagesPulse`, which always returns False.

| Fact | Where |
|---|---|
| a trigger of weight -1 is tested once per turn for every player, human or AI, at the start of that player's turn | `CvPlayer::doEvents`, SRC\CvPlayer.cpp 22798-; weight -1 at 22828-22830 |
| nothing runs under GAMEOPTION_NO_EVENTS (the same limit as rounds 8, 11, 13) | CvPlayer.cpp 22801 |
| the technology gate is tested in C++ before Python is called, so a player without Generation Ships costs nothing | `getEventTriggerWeight` 23353 -> `isEventTriggerPossible` 23214 (PrereqOrTechs 23255, PrereqAndTechs 23274) |
| a player-wide building requirement is also tested before `PythonCanDo` | `initTriggeredData` 21093-: buildings 21162-21176, `PythonCanDo` 21519-21521 |

Steps of `HzVoyages.pulse(iPlayer)` (wrapped in try / except, a failure is logged once and returns False):

1. `_hook()` (section 7) if not yet done in this session.
2. **New halls.** For every star not yet in anybody's ledger (a world set kept in the module, rebuilt from the record
   after a load): `pPlayer.hasBuilding(iHall)` (SRC\CvPythonPlayerLoader.cpp 66). A hall without an entry makes one:
   `L` = this turn - 1 if the record was already active, else the turn of the hall's build year (section 4).
   This one path serves a new game, a running game and the rivals. At most 12 calls, 0 once all twelve are known.
3. **Stages.** For each own ship with `st < 4`: while the news turn of stage `st + 1` is <= this turn: give the
   marker `BUILDING_HZ_LV_<STAR>_S<n>` to the capital and take the earlier one away (`CyCity.changeHasBuilding`,
   CvPythonCityLoader.cpp 340; `CvCity::changeHasBuilding` -> `setHasBuilding`, SRC\CvCity.cpp 14295-14305, has no
   location, map-category or technology check); the burst (section 5); a message to the player and a world news
   line to everyone who has met them (`CyInterface().addMessage`, `CyGame.addReplayMessage`, CyGameInterface.cpp
   259); `st += 1`.
4. **Keep.** Every 4th turn: the capital must hold exactly the marker of each colony's stage; if the capital moved
   or the marker is gone it is given again, and a copy in another city is removed (the pattern of
   `HzCrescendo._keep`, HzCrescendo.py 556-584).
5. **Rivals** (section 6) if the player is not human.
6. **Orphans.** For every record whose player is no longer alive (`CyPlayer.isAlive`, loader line 356): set `"o"`;
   its later stage news becomes world news only, no marker for anyone. Run by the first living player's pulse each turn.

The pulse gives nothing by itself to a player without a ship: steps 2-6 are a dozen calls.

## 4. Seeding a running game

At activation (no record yet) every living player's Departure Halls are found by step 2. The launch turn is the
LATEST turn whose game year is <= the hall's build year: `CyCity.getBuildingOriginalTime(iHall)`
(CvPythonCityLoader.cpp 389; the engine stores `getGameTurnYear()` there, CvCity.cpp 14305-) searched with
`CyGame.getTurnYear` (CyGameInterface.cpp 79), the rule `HzAtlas._departureYear` (HzAtlas.py 1156-) and
`HzCrescendo._turnsSince` (HzCrescendo.py 256-263) already use. The city is found once by a loop over
`pPlayer.cities()`. A ship that should already have arrived arrives at once: its stages are caught up in one
pulse, one marker (the last) and the bursts of every stage passed, with ONE summary message ("while you were not
looking"). Teams that already owned The Fleet Is Away at activation go into `"old"` (section 7).

## 5. What comes home (delivery)

- **Standing effects: XML only.** The 48 markers carry them (`plan\items_r15.tsv`, batch LK), with the tags the
  live Departure Hall proves (`Horizons_AX_CIV4BuildingInfos.xml`): `CommerceChanges`, `GlobalCommerceModifiers`,
  `iGlobalHappiness`, great people points. Not `GlobalBuildingExtraCommerces` and not any "+N from every X" tag:
  those double on a recalculation until engine rebuilt17 (`HZ\content\ROUND14_GUIDE.md`). Python never writes a
  city value, so a recalculation changes nothing.
- **Bursts: state.** At the news of stage n the player gets research worth 10 / 10 / 15 / 25 percent of the cost
  of the technology being researched: `CyTeam.getResearchCost(iTech)` (CyTeamInterface.cpp 48) x percent, x 1.5
  with the Long Watch Receiver (`CyPlayer.hasBuilding`), put in with `CyTeam.changeResearchProgress(iTech,
  iChange, iPlayer)` (CyTeamInterface.cpp 158). Python long arithmetic, then clamped to 10^9 (the int32 trap of
  `c2c-event-authoring-gotchas`). No current research (`CyPlayer.getCurrentResearch`, loader 112, is -1): the
  burst waits in the record as `"due"` and is paid on the first pulse with a research goal.
- **The feast** at word of landfall: `CyCity.changeHappinessTimer` in the capital (CvPythonCityLoader.cpp 166),
  the call the Depart outcome itself uses.

## 6. Rivals

Facts: the AI never trains the ships (`CvPlayerAI::AI_unitValue`, SRC\CvPlayerAI.cpp 10323: `case
UNITAI_MERCHANT` at 10810 breaks without `bValid`, `return 0` at 10819-10822); it never runs an outcome mission
(memory note `c2c-outcome-mission-python`); the Worldship Yard needs an orbital city of more than 120 citizens
(`Horizons_AX_CIV4BuildingInfos.xml`), which rivals do not have. So nothing in the engine launches for an AI.

Mechanism: step 5 of the AI's own pulse, every 4th turn (staggered by player id), launches for it in Python.

```
for the cheapest ship (iCost) that passes every test:
  team has the ship's technology                         CyTeam.isHasTech, CyTeamInterface.cpp 163
  first seen at least AI_LAG turns ago                   record "tech"; AI_LAG = 15 x speed / 100
  star free                                              not CyGame.isUnitMaxedOut(iUnit, 0), CyGameInterface.cpp 181
                                                         (CvGame::isUnitMaxedOut, SRC\CvGame.cpp 4981-4992)
  reserve                                                free stars after this launch >= the most any HUMAN team
                                                         still needs for FLEET_NEEDED (4) halls
  own count < AI_MAX_PER_TEAM (4)                        question 1 of the plan
  turn - "last" >= AI_GAP                                AI_GAP = 12 x speed / 100
  largest city has population >= citizens + 3            CyCity.getPopulation (AI_POP_MARGIN; 25 until decision 20)
  gold >= 10 % of CyPlayer.getUnitProductionNeeded(iUnit) loader 87; CyPlayer.getGold 143 (int64) (AI_GOLD_PERCENT;
                                                         100 % until decision 20)
  no human on the AI's team
then:
  u = pPlayer.initUnit(iUnit, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)    loader 30
        -> CvUnit::init increments the world count (SRC\CvUnit.cpp 398), so the star is taken for everyone
           (CvPlayer::canTrain tests isUnitMaxedOut, CvPlayer.cpp 6590, 6625)
  city.changePopulation(-citizens); pPlayer.changeGold(-price)                                 loaders 115, 145
  city.changeHasBuilding(iHall, True)                    no location check, see section 3; the hall is the live
                                                         Departure Hall, so HzCrescendo counts it (FLEET_NEEDED)
  city.changeCulture(iPlayer, culture of the live outcome, True)                               loader 299
  the live departure news (TXT_KEY_HZ_AX_DEPARTURE_NEWS / _DV_) to everyone
  u.kill(False, -1)                                      CvPythonUnitLoader.cpp 12; the world count stays
  record "last"; step 2 of the same pulse writes the ledger entry
```

Numbers are constants in `HzVoyagesData.py`. UNVERIFIED and to be measured on the bench before they are fixed:
the size of the rivals' largest cities and their gold at columns 178-185. A Departure Hall has map categories
CISLUNAR + SOLAR_SYSTEM; that a hall standing in an Earth city behaves normally afterwards is proven only as far
as "nothing in `setHasBuilding` or the turn loop tests the category" (`isValidBuildingLocation`, CvCity.cpp
18370-18400, is called from `canConstruct` 2696 and `setFreeBuilding` 14793 only): the bench must look at it.

## 7. The Landfall rule

`HzCrescendo` looks its rules up by name at pulse time: `_RULES = {"fleet": _ruleFleet, "landfall":
_ruleLandfall, ...}` (HzCrescendo.py 483-493), `rule = _RULES.get(sRule)` (636). The live rule is a flat timer:
`LANDFALL_TURNS` 40 x speed after The Fleet Is Away (46-47, 266-275). Signature `(iPlayer, pPlayer, iTeam,
pTeam, iGate)`.

```
def _hook():
    import HzCrescendo
    rules = getattr(HzCrescendo, "_RULES", None)
    if rules is None or "landfall" not in rules: return          # round 8 not installed: nothing to do
    if rules["landfall"] is not _ruleLandfall:
        _ORIG[0] = rules["landfall"]; rules["landfall"] = _ruleLandfall

def _ruleLandfall(iPlayer, pPlayer, iTeam, pTeam, iGate):
    try:
        if iTeam in record["old"]: return _ORIG[0](iPlayer, pPlayer, iTeam, pTeam, iGate)   # promise kept
        return a player of the team has a ship with news turn of stage 1 <= this turn
    except: return _ORIG[0](...)                                  # any doubt: the old rule
```

Called from the class `__init__` (BUG builds it at start and after a Python reload), from `OnLoad` and
`GameStart`, and from step 1 of the pulse. No file of round 8 is touched; with `HzVoyages.py` gone the dictionary
is the one in the file again. The gate (The Fleet Is Away must stand first) and "a marker once given is never
taken away" (611-612) stay HzCrescendo's own. Backward compatible: a team that had The Fleet Is Away before
round 15 was active keeps the flat timer; Word of Landfall already owned stays.

## 8. Stories

54 XML events (`plan\events_r15.tsv`), all `iWeight -1`, once per player, each with an XML gate so that Python is
asked only for the one or two players concerned (section 3, facts 3 and 4). Half need no Python at all: their gate
is the marker building the pulse gives on the very turn the news arrives. The others name `PythonCanDo
hzVoyagesStory`; the wrapper passes the trigger's Type, `HzVoyages.story(sTrigger, iPlayer)` looks the rule up in
a dictionary and answers from the record in constant time (the pattern of `HzAtlas._letterAllowed`). Traps for
the authors: with `bPickCity` the building requirement is tested on the picked city, without it player-wide
(21162-21176); every event has one choice that costs nothing; see `c2c-event-authoring-gotchas`.

## 9. The Voyages tab

`HzHistory.registerTab(3, "HzHistTabVoyages", <label>, voyagesPage, voyagesInput)` and
`HzHistory.registerFacts(voyagesFacts)` (HzHistory.py 2358-2367; codes 0-2 are the Book, the Ledger and round
13's World), called from `HzVoyages.__init__` behind `hasattr(HzHistory, "registerTab")` exactly as
`HzDeepTime.__init__` does (HzDeepTime.py 3191-3199). The registry is run-time state: no edit of round 12's or
13's files. Without round 13's patch there is no tab; then `Alt Ctrl V` (free: only `Alt Ctrl H` and `Alt Ctrl F`
are taken, HzHistory.py 698, HzDeepTime.py 3191) opens a plain text popup with the same table.

`voyagesPage(scr)` draws with the kit `HzDeepTime.worldPage` uses (2910-3010): `screen.setLabel(scr.add(name),
...)`, `screen.addDrawControl` + line drawing for the chart. Left: a chart of the near sky, the Sun in the middle,
rings at 5, 10 and 15 light years, the twelve stars at their real directions (TRAPPIST-1 on the rim with its
distance written), each ship a dot on its line at the fraction of the way covered, in its owner's colour. Right:
one row per ship the player may know (own; of civilizations met; others as "an unknown power"): star, light
years, owner, launched (year), arrival (expected, or "confirmed" once the word is in), stage, next news due, what
the colony gives. A click on an own row shows the colony card: the star's facts and the stage texts so far.
Nothing is computed while the screen is closed; the page reads the record when drawn.

## 10. Save tolerance

| Case | Behaviour |
|---|---|
| save from before round 15 | no record: activation and seeding (section 4) on the first pulse |
| new game | the same path; the record starts empty |
| round 15 removed | the record stays in the save unread (as the records of rounds 8, 11, 13 do); the Landfall rule is round 8's again; markers leave with their XML (the pack's usual removal; a marker's effects end) |
| removed and installed again | the record is found; ships that arrived meanwhile are caught up as in section 4 |
| round 8 removed | no halls, no `_RULES`: the module idles |
| a record of an unknown version, or damaged | set aside under `"bad"`, a fresh one seeded from the halls |
| player slot reused | `"civ"` differs: that player's part starts fresh |

## 11. Turn cost

Target: all players together under 20 ms a turn (DECISIONS_R15); expected well under 2 ms: the pulse is a dozen
calls for a player with ships and is not called at all before Generation Ships; stories cost one dictionary look-up
for the players their gates let through. Measure as round 11 did (`HzGrandeur.py` header; BENCH_R11: 5.6 ms mean,
19.9 ms worst for a far heavier pulse): the two wrappers add up `time.clock()` and a call count in
`HzVoyages.STATS`, the bench reads them after 50 turns of a late game with all twelve ships in ledgers, and the
per-phase sampler of round 12 (`bench\r12tools`, `sampler_r12`) shows that the turn outside the wrappers did not
grow. The tab: time to open, once.

## 12. Tests under python24 (before any game run)

The harness of `staging\OU\py_check` / `staging\QP\py_check` with stub `CyGame` / `CyPlayer` / `CyCity`: the
turn arithmetic at all nine speeds against `plan\ships_r15.tsv`; seeding from a build year; catch-up; the keep
step after a capital move; the reserve rule (humans can always reach four); the hook put in twice, and with
`_RULES` missing; a damaged record.
