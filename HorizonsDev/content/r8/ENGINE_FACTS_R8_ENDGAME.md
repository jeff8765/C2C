# Round 8 - engine facts: endgame, victories, votes, projects (r8-res-endgame, 2026-11-14)

Sources: DLL source `HZ\engine\c2c\Sources` (= `SRC`), live XML under `MOD\Assets` read on a comment-blanked view,
live Python `MOD\Assets\Python` (= `PY`). Tags: **READ** = seen in source / XML, **RUN** = seen in an earlier game run
(file cited), **GUESS** = inferred, not proven. Helper scripts and raw tables:
`HZ\content\r8\research\r8-res-endgame\` (`inv.py` live inventory, `bq.py` building query, `capdead.py` reachability,
`late_techs.tsv/.md`, `projects.tsv`, `buildings_late.tsv`, `capstone.txt`, `columns.txt`, `reach.json`).

## Verdict

1. **New victories: SAFE (XML).** `Horizons_<B>_CIV4VictoryInfo.xml` loads, appended after the 11 core ones. Conditions
   (all ANDed): score, time, conquest, diplo vote, population lead, land %, religion %, N cities at culture level,
   culture ratio, **"team owns >= N of building B"** (any set of buildings), project counts. Building threshold = proven
   carrier (Dyson Swarm). **No condition at all = every team wins at turn 11.** Use `iVictoryDelayTurns 0` (a delay
   needs a spaceship launch) and never project thresholds (one shared `starshipLaunched` flag per team).
2. **Python-decided finale: SAFE pattern, RISKY alternative.** No Python victory gate exists in this DLL. Route:
   Python grants an unbuildable marker building (`iCost -1`, `changeHasBuilding`, AX-proven) carrying the threshold.
   `CyGame.setWinner` is bound and ends the game cleanly, but skips the enabled switch, Mastery and tie rules.
3. **Old saves: CRITICAL.** Victory on/off switches are saved as a bare bool array BY INDEX (`CvInitCore`), not by
   Type: a victory added later reads as **OFF** in older saves. So in the user's 2024 save VICTORY_DYSON_SWARM is
   (almost certainly, test V0) off and the Coordinator cannot be built; any round-8 victory would be off there too.
   IMPOSSIBLE to fix in XML / Python; ~10-line DLL fix E1. Never insert a victory mid-list.
4. **AI:** never reads building victory thresholds (values only ordinary effects; GUESS: never builds the
   Coordinator). No VICTORY_ name hard-coded in the DLL. Worldship / marker finales are human-only.
5. **Votes: new source SAFE, distinct vote victory RISKY.** Three sources coexist today (UN, Apostolic Palace,
   Congress of Vienna; only the UN survives TECH_MASS_MEDIA). Any passed `bVictory` vote of any source wins EVERY
   `bDiploVote` victory; the "United Nations" game option forbids victory votes everywhere. Distinct Assembly finale =
   a secretary-type vote read by Python -> marker building (test D3). Resolutions only use the engine's fixed flags.
6. **Projects: chains SAFE, building <-> project gates IMPOSSIBLE in XML** (no tags; bridge via `onProjectBuilt`
   Python or `EveryoneSpecialBuilding`). Stage effects: commerce %, happy / health, maintenance, inflation, world
   effects. Space Race is alive, ~15 columns before the capstone (parts x130-134).
7. **Engine changes:** E1 (victory switches on load) recommended; E2-E4 optional, not needed for the designs above.

---

## 1. Victories

### 1a. Live VictoryInfos and the Dyson Swarm wiring (READ)

Only file: `XML\GameInfo\CIV4VictoryInfo.xml` (backup `.pre-endgame.bak` = the July state with 10 entries). No module
holds a VictoryInfo today. Index = file order.

| idx | Type | tags (all others default) | carried by |
|---|---|---|---|
| 0 | VICTORY_SCORE | bTargetScore, bPermanent | game setting "target score" |
| 1 | VICTORY_TIME | bEndScore | max turns |
| 2 | VICTORY_CONQUEST | bConquest, movie | - |
| 3 | VICTORY_DOMINATION | iPopulationPercentLead 25, iLandPercent 78, iMinLandPercent 51, movie | - |
| 4 | VICTORY_CULTURAL | CityCulture CULTURELEVEL_MONUMENTAL, iNumCultureCities 10, movie | - |
| 5 | VICTORY_RELIGIOUS | iReligionPercent 67, Civilopedia | holy city + spread |
| 6 | VICTORY_SPACE_RACE | iVictoryDelayTurns 20, movie | 7 SS projects (section 4) |
| 7 | VICTORY_DIPLOMATIC | bDiploVote | VOTE_VICTORY (UN), VOTE_RELIGIOUS_VICTORY (Pope) |
| 8 | VICTORY_SCIENTIFIC | (none) | BUILDING_ASCENSION_GATE threshold 1 - **unwinnable**: the live entry (P2K `bForceOverwrite`) needs `BUILDING_OMNIVERSE` and `BUILDING_INTERSTELLAR_UNOBTAINIUM_SOURCE`, both on disabled techs (`capdead.py`) |
| 9 | VICTORY_TOTAL (Mastery) | bConquest, bTotalVictory, iLandPercent 100, movie | score at max turns |
| 10 | VICTORY_DYSON_SWARM | Description only | BUILDING_DYSON_SWARM_COORDINATOR threshold 1 |

Tags a VictoryInfo can carry (`SRC\CvInfos.cpp` 11164-11194 `CvVictoryInfo::read`): `bTargetScore bEndScore bConquest
bDiploVote bPermanent bTotalVictory iPopulationPercentLead iLandPercent iMinLandPercent iReligionPercent
iNumCultureCities iTotalCultureRatio iVictoryDelayTurns CityCulture VictoryMovie` (+ CvInfoBase: Type, Description,
Civilopedia, Help, Button ...). `bPermanent` has no reader in the DLL (exe setup screen only, GUESS).

**Dyson Swarm end to end (READ):**
* Victory entry: `CIV4VictoryInfo.xml` 66-69, text `TXT_KEY_VICTORY_DYSON_SWARM`.
* Carrier `BUILDING_DYSON_SWARM_COORDINATOR` (`Modules\Pepper2000\P2K_CIV4BuildingInfos.xml` ~31200-31241): world
  wonder (`iMaxGlobalInstances 1`), `VictoryPrereq VICTORY_DYSON_SWARM`, `VictoryThresholds` VICTORY_DYSON_SWARM 1,
  PrereqTech `TECH_KARDASHEV_ASCENSION` (x149, iCost 6,000,000), iCost 160,000, `iHurryCostModifier 10000`,
  `iPrereqPopulation 100`, `MAPCATEGORY_SOLAR_SYSTEM`, in-city `BUILDING_SOLAR_DYSON_SPHERE`, empire-wide
  `BUILDING_SOLAR_MATRIOSHKA_BRAIN` x1 + `BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER` x5, `bForceNoPrereqScaling`
  (Horizons), `iConquestProb 0`, `bNukeImmune`, `iAsset 100`, `iPower 100`, FLAVOR_SCIENCE 10. No yields.
* `VictoryPrereq` = `CvPlayer::canConstruct` refuses the building when the victory is switched off or the team's
  countdown for it is running (`SRC\CvPlayer.cpp` 6834-6842).
* Engine: `CvGame::doTurn` -> `testVictory()` once per game turn (`SRC\CvGame.cpp` 5871) -> the building loop
  (7400-7411) passes when the team owns the building -> delay 0 -> countdown set to 0 (7457-7461) -> success rate 100
  (`CvTeam::getLaunchSuccessRate`, no project thresholds) -> `setWinner` (7660-7664).
* Python: nothing victory-specific. Related: `Modules\Horizons\Horizons_PD_CIV4NewConceptInfos.xml` (pedia concept
  `TXT_KEY_CONCEPT_HZ_SOL_VICTORY_PEDIA`), event `EVENTTRIGGER_HZ_DYSON_SWARM_COORDINATOR` (batch EV "Sol Chronicle"
  milestone, fires when the building exists - it can only show on the winning turn).
* Never won in any test run on record (no hit in `HZ\bench`; memory `smoke-test-checklist` still lists "confirm the
  Dyson-Swarm victory path end-to-end").

### 1b. `CvGame::testVictory(eVictory, eTeam)` - every condition (READ, `SRC\CvGame.cpp` 7245-7429)

Starts `bValid = true`, returns false at once if `!isVictoryValid(eVictory)` (the game-setup switch). Then each block
can only turn it false (logical AND):

| order | condition (tag) | passes when |
|---|---|---|
| 1 | `bEndScore` | max turns reached and the team has the strictly highest score |
| 2 | `bTargetScore` | target score set and reached, strictly highest |
| 3 | `bConquest` | team has cities and every other living team without a vassal tie has none |
| 4 | `bDiploVote` | **any** VoteInfo with `bVictory` has `getVoteOutcome == eTeam` (7326-7337) - not tied to a source |
| 5 | `iPopulationPercentLead` | team pop share >= second-best share + lead (`getAdjustedPopulationPercent` 2686-2721) |
| 6 | `iLandPercent` (+`iMinLandPercent`) | land share >= iLandPercent - 2 x civ teams ever alive, floored at iMinLandPercent (2730-2742) |
| 7 | `iReligionPercent` | more civ cities than 2 x civs alive, and a holy city of a religion with that world share (7348-7363) |
| 8 | `CityCulture` + `iNumCultureCities` | N cities at or above the culture level, team-wide |
| 9 | `iTotalCultureRatio` | no other team above own culture x 100 / ratio |
| 10 | building `VictoryThreshold` | for EVERY building: team `getBuildingCount(b) >=` its threshold for this victory (7400-7411) |
| 11 | project `VictoryMinThreshold` | only while `starshipLaunched[team]` is false: every project count >= min threshold; on success sets `starshipLaunched[team] = true` (7412-7427) |

`CvGame::testVictory()` (7431-7674): skipped once a winner exists, in GAMESTATE_EXTENDED, or while elapsed turns <=
speed percent / 10 (10 turns at Normal). For every living non-minor team and every victory: if test passes and the
victory's delay (`iVictoryDelayTurns` x speed%) is 0, the countdown is set to 0 at once; delay > 0 needs a LAUNCH
(`CvPlayer::launch`, called only by the spaceship screen's net message `CvMessageData.cpp` 738 and `AI_launch`) -
**a delayed non-spaceship victory would never start its countdown**. At countdown 0 a success roll against
`getLaunchSuccessRate` (projects only; 100 without project thresholds), then all winners of the turn go into one list
and **one is picked at random** (7660-7664). Overrides afterwards: if VICTORY_TOTAL (any `bTotalVictory`) is enabled
the list is CLEARED - no ordinary victory can ever win in a Mastery game (7485-7503); Mercy rule (modder option)
appends. A guard for GAMEOPTION_ENABLE_UNITED_NATIONS (7640-7658) compares `getVictory()` - still NO_VICTORY at that
point - with the UN's victory, so it never clears anything; the real block of that option sits in
`canDoResolution` (section 3).

Consequences for authors:
* **No condition at all = instant win** for every team at turn 11 (Normal): every block keeps `bValid` true, and
  the project block even sets `starshipLaunched` (7413-7426).
* **Project thresholds are a trap for new victories:** `starshipLaunched[team]` is ONE flag per team shared by all
  victories; once any victory test passes for the team (also the silent probe `CvTeam::processProjectChange` 4522-4528
  that runs whenever a project with thresholds is completed), the project block is skipped for every victory of that
  team. A second project-threshold victory would then pass on its other conditions alone. (The July note in memory
  `sol-endgame-redesign` reached the same verdict.)
* Building thresholds count `CvTeam::getBuildingCount` - every copy the team owns, so a threshold can say "own 3 of
  X" or combine several buildings ("own A and B and C"). There is no OR between buildings and no "N of this list".
* Conditions combine freely: e.g. `CityCulture` + `iNumCultureCities` + a building threshold = "legacy" finale;
  `iPopulationPercentLead` + building = "mind / population" finale. The victory screen shows each part (1f).

### 1c. Python and victories (READ)

* No Python gate: the DLL calls only these `CvGameUtils` functions: `cannotMaintain`, `getOrderArray`,
  `doHeadquarters`, `doCityCaptureGold`, `calculateScore`, `canBuild`, `doPillageGold` (grep of
  `PYGameModule, "..."` in `SRC`). No `isVictory` / `isVictoryTest`; `PY\CvGameUtils.py` has none; there is no
  `PythonCallbackDefines.xml` in this mod.
* `CyGame.setWinner(iTeam, iVictory)` is bound (`SRC\CyGameInterface.cpp` 161, `CvPythonMiscLoader.cpp` 206) ->
  `CvGame::setWinner` (4713-4745): stores winner + victory, fires Python `onVictory` (`PY\CvEventManager.py` 2720:
  prints only), adds the replay line `TXT_KEY_GAME_WON`, then GAMESTATE_OVER (or EXTENDED under AI autoplay) ->
  `setGameState` -> Python `onGameEnd`, `showEndGameSequence` (8720-8804: "X has won a Y victory" popup, victory movie
  if `VictoryMovie` set, else the UN screen for `bDiploVote`, replay, info screen, Dan Quayle, Hall of Fame) and the
  "one more turn?" popup. So the game ends properly. setWinner does NOT check `isVictoryValid`, Mastery, or the UN
  rule - the Python must check `CyGame().isVictoryValid(i)` itself.
* **Recommended Python-decided victory** (each step READ, the chain untested): VictoryInfo `V` with no tags except
  texts + one marker building `M` (`iCost -1`, no PrereqTech, `VictoryThresholds V 1`, `bNeverCapture 1`, `bNukeImmune
  1`). Python decides (e.g. "six worldships departed", "N terraformed plots") and calls `city.changeHasBuilding(M,
  True)` in one of the winner's cities. The next `testVictory` wins it through every normal rule (switch, Mastery,
  random tie-break, movie). `changeHasBuilding` is the AX-proven call (RUN: `HZ\bench\ATLAS_TESTS.md` r6a3e, halls
  granted, letters fired). `iCost -1` makes `canConstruct` refuse it (`SRC\CvPlayer.cpp` 6810-6813). Caveat: the
  marker sits in a city; if that city is captured before the end of turn it is destroyed (bNeverCapture), so grant it
  in the capital and test in the same turn.
* Whole-condition Python checks have no engine slot; run them from a per-turn hook (section 6).

### 1d. Loading from modules (READ)

`CvXMLLoadUtility::LoadGlobalClassInfo` (`SRC\CvXMLLoadUtilitySet.cpp` 1793-1860) loads the core file(s), then every
`modules\*_<FileRoot>.xml`. Calls: VictoryInfo `"CIV4VictoryInfo"` (line 793), VoteSourceInfo `"CIV4VoteSourceInfos"`
(798), ProjectInfo `"CIV4ProjectInfo"` (857), VoteInfo `"CIV4VoteInfo"` (1031). So module files are
`Horizons_<B>_CIV4VictoryInfo.xml`, `Horizons_<B>_CIV4VoteSourceInfos.xml`, `Horizons_<B>_CIV4VoteInfo.xml`,
`Horizons_<B>_CIV4ProjectInfo.xml` (the last is live: `Horizons_PJ_CIV4ProjectInfo.xml`, RUN in rounds 1-2). The
suffix rule (text after the last `_CIV4` = file root, case-insensitive) is in ENGINE_FACTS_R7_BONUS 434-436. Victories
load early (793, before buildings), so building `VictoryThresholds` / `VictoryPrereq` and project thresholds can name
module victories. New entries are APPENDED after all core entries; several module victory files load in file-name
order - a later file whose name sorts before an existing one would shift that one's index (matters for saves, 1e).
No module victory has ever been loaded here (no live example) - test V1.

### 1e. Saves (READ) - the finding of this report

* `CvInitCore` holds the switches: `m_iNumVictories` + `bool m_abVictories[]`, written and read as a plain count +
  array (`SRC\CvInitCore.cpp` 1745-1751 read, 1990-1991 write) - **not** a remapped class array. `getVictory(i)`
  returns **false for any index >= the saved count** (1125-1133). `refreshVictories` (all true, 1055-1067) runs only
  for a new game (`resetGame`, 589); loading copies the saved count (`setVictories`, 671).
* Everything else per victory is remapped by Type and safe: `CvTeam` `m_abCanLaunch`, `m_aiVictoryCountdown`
  (`REMAPPED_CLASS_TYPE_VICTORIES`, `CvTeam.cpp` 6554, 6583; reset values false / -1, 293-298, 353-357). Raw ints:
  `CvGame::m_eVictory` (8288) and `CvStatistics` (279) - only meaningful after a win.
* So: **a victory appended after a save was made is DISABLED in that save; a victory inserted mid-list shifts every
  later switch by one.** The user's 2024 save (memory `c2c-performance-findings`) was made with 10 victories (GUESS:
  C2C's list was the 10 of `.pre-endgame.bak`), so VICTORY_DYSON_SWARM (index 10, July 2026) reads as off: the
  Coordinator is refused by `canConstruct` and the victory is never tested. Round-8 victories would be dead there too.
  Verify with test V0. Pure XML / Python cannot repair this (`setVictoryValid` is not bound and would be out of
  bounds anyway); the DLL fix is in section 7. Without it, a Python fallback for that save only: `onBuildingBuilt` of
  the Coordinator -> `setWinner` when `not isVictoryValid(V)` - but Python cannot tell "off because old save" from
  "player unticked it" (no binding for the saved count; GUESS: `CyGame.getInitCore` not bound).
* New VoteSources, Votes, Projects are remapped (`CvGame.cpp` 8311-8318, `CvTeam.cpp` 6540-6577, `CvPlayer.cpp`
  18791, 19212, `CvCity.cpp` 16896): adding them is save-safe (same rule as techs, ENGINE_FACTS_R7_TECH section 5).

### 1f. UI (READ)

* `PY\Screens\CvVictoryScreen.py` loops `GC.getNumVictoryInfos()` and shows every victory with `isVictoryValid`
  (584-587), generically: score / turns (600), conquest (614), population and land % (633-649), religion (651),
  culture ratio (665), **every building with a threshold for it, "N x Building", own count vs best rival
  (674-698)**, project thresholds (700-811), every vote-source building under `bDiploVote` victories unless the UN
  game option is on (812-824, list built 257-273 from any building with a `DiploVoteType`), culture cities (826-).
  A new building-threshold victory shows with its buildings and no code change (the Dyson Swarm row proves the
  pattern; READ, not seen on screen - test V3). A Python-only condition shows only the victory name + the marker row
  ("1 x <marker>"), so put the real rule in the marker's name / Help or the pedia.
* The BUG "members" tab (`showMembersScreen` 1102-1134) assumes one religious and one secular source: with two
  secular sources active the later index wins the display (cosmetic; needs a Python edit to show both).
* `CvHallOfFameScreen.py` 138-140 lists all victories by Description; `CvReplayInfo.cpp` 95 uses `isVictoryValid`.
* Game setup (custom game) lists VictoryInfos from the exe - GUESS: by Description, all ticked by default
  (`refreshVictories`); a new one appears without code. `VictoryMovie` plays a movie art define through
  `CvVictoryMovieScreen.py` (`playMovie`): whether a static `.dds` splash works there is unknown (GUESS: no; leave
  `VictoryMovie` empty - the Dyson victory has none).

---

## 2. AI and victories (READ unless marked)

* Building `getVictoryThreshold` has exactly one reader in the DLL: `CvGame::testVictory` (grep). `CvCityAI`
  building valuation never looks at it, nor at `VictoryPrereq` beyond `canConstruct`. The AI values a victory
  building only by its ordinary effects; the flavour bonus is added only to a base value > 0 (`CvCityAI.cpp`
  4516-4528). The Coordinator has no yield, commerce, happiness or health -> GUESS: base value about 0, the AI never
  queues it (test A1). To make an AI pursue a building finale, give the building real effects (or accept that the
  finale is human-only, as the worldships already are: `AI_unitValue` 0 for the MERCHANT-only ships, notes_AX 250).
* Projects: `CvCityAI::AI_projectValue` (6312-6349) adds 20 per missing victory-threshold count of a valid victory,
  10 per project it unlocks, and values happiness / health / commerce modifiers per city.
* BBAI victory strategies (all five enabled, `XML\BBAI_Game_Options_GlobalDefines.xml`): SPACE = the FIRST valid
  victory with `iVictoryDelayTurns > 0` (`CvPlayerAI.cpp` 21793-21805; its projects = those whose `VictoryPrereq` is
  that victory); DIPLOMACY = any valid `bDiploVote` victory + a vote source where the team is eligible (22142-22196);
  CULTURE / CONQUEST / DOMINATION read the matching tags. No `VICTORY_` Type is hard-coded in the DLL (grep); one
  Python event reads `VICTORY_SPACE_RACE` by name (`PY\EntryPoints\CvRandomEventInterface.py` 4733).
* AI launch: `CvPlayerAI::AI_doTurnPost` calls `AI_launch` for every victory (517-524).
* AI votes (`CvPlayerAI::AI_diploVote` 7213-7255): in a team vote it votes for its own team if eligible, else for
  its vassal master, else for the eligible team with the best attitude above 7 (victory votes) or above 0 (other
  team votes, e.g. secretary general).
* Side note from round 6 (RUN, `HZ\bench\ATLAS_TESTS.md` r6a3d): an AI may split lone space cities off as a colony
  (`AI_doSplit`) - an AI's space-only finale buildings can leave its empire that way.

---

## 3. Diplomatic victory and vote sources

### 3a. Live data (READ)

VoteSources (`XML\GameInfo\CIV4VoteSourceInfos.xml`, no module file):

| idx | Type | interval | civic | free specialist | created by (building, tech, obsolete) |
|---|---|---|---|---|---|
| 0 | DIPLOVOTE_UN | 5 | NONE | NONE | BUILDING_UNITED_NATIONS (WW, TECH_GLOBALIZATION Atomic x84, needs Skyscraper in city + power, 3 teams ever alive, `VictoryPrereq VICTORY_DIPLOMATIC`, never obsolete) |
| 1 | DIPLOVOTE_POPE | 9 | NONE | NONE (+2 production religion yield) | BUILDING_APOSTOLIC_PALACE (WW, TECH_PAPACY x45, state religion in city, `VictoryPrereq VICTORY_DIPLOMATIC`, **obsolete TECH_MASS_MEDIA x84**) |
| 2 | DIPLOVOTE_CVIENNA | 5 | NONE | SPECIALIST_NOBLE | BUILDING_CONGRESS_OF_VIENNA (WW, TECH_GRAND_WAR x65, **obsolete TECH_MASS_MEDIA**) |

`BUILDING_UN_MISSION` (NW, TECH_MASS_MEDIA) has `VictoryPrereq VICTORY_DIPLOMATIC` + `bForceTeamVoteEligible` but no
`DiploVoteType`. So in the Stellar era only the UN source can still be active (GUESS: an obsolete building stops
feeding `CvGame::m_aiDiploVote` through `processBuilding(-1)`; test D2).

VoteInfos (`XML\GameInfo\CIV4VoteInfo.xml`, 30 entries; `iMinVoters 3` everywhere):

| source | votes (iPopulationThreshold %) | bVictory |
|---|---|---|
| UN (15) | SECRETARY_GENERAL 40 (bSecretaryGeneral); **VICTORY 62**; SINGLE_CURRENCY 51 (iTradeRoutes 1); FREE_TRADE 51; NO_NUKES 51; force civic 51: UNIVERSAL_SUFFRAGE (CIVIC_DEMOCRACY), FREE_SPEECH (LEGISLATURE), EMANCIPATION (EGALITARIAN), ENVIRONMENTALISM (GREEN), FREE_RELIGION (SECULARISM), WELFARE (SOCIALIZED); UN_FORCE_PEACE / _NO_TRADE / _WAR / UN_ASSIGN_CITY 62 | VOTE_VICTORY |
| Pope (8, iStateReligionVotePercent 100) | POPE 40 (bSecretaryGeneral); **RELIGIOUS_VICTORY 75**; OPEN_BORDERS, DEFENSIVE_PACT, FORCE_PEACE, FORCE_NO_TRADE, FORCE_WAR, ASSIGN_CITY 62 | VOTE_RELIGIOUS_VICTORY |
| Vienna (7) | CONGRESS_CHAIR 40 (bSecretaryGeneral); CONGRESS_OPEN_BORDERS, DEFENSIVE_PACT_CV, CONGVIENNA_FORCE_PEACE / _NO_TRADE / _WAR / _ASSIGN_CITY 62 | none |

Both victory votes win VICTORY_DIPLOMATIC (there is no separate "religious-vote" victory; VICTORY_RELIGIOUS is the
spread condition).

### 3b. Engine rules (READ)

* **A building creates the source:** `DiploVoteType` on BuildingInfo -> `CvGame::processBuilding` ->
  `changeDiploVote(source, +1)` (`CvGame.cpp` 9600-9611); `isDiploVote(source)` = count > 0 (4039-4042).
  `bForceTeamVoteEligible` makes the owner's team a permanent candidate (`CvTeam::processBuilding` 990-1002,
  `CvGame::isTeamVoteEligible` 2757-2806); other candidates fill up to `TEAM_VOTE_MIN_CANDIDATES` = 2 by votes among
  FULL members. With `bNeedStateReligionInCity` the source takes the city's religion (`CvCity.cpp` 14401-14404).
* **Votes per player** (`CvPlayer::getVotes` 24020-24071): default = total population (religion source: population
  of that religion, +`iStateReligionVotePercent` % if it is the state religion); `bCityVoting` = number of cities (or
  of cities with the religion); `bCivVoting` = 1 per civ. Voting member = population > 0 (24331-24334). Full member
  = voting member + loyal (never defied) + has the source's `Civic` if set + state religion if religious
  (24316-24329) - only full members can be candidates.
* **Cycle** (`doVoteSelection` 9463-9551): every `iVoteInterval` x speed% turns per active source: all members meet
  each other; if the source has a `bSecretaryGeneral` vote, one is held every `DIPLO_VOTE_SECRETARY_GENERAL_INTERVAL`
  (4) cycles; otherwise the secretary proposes one resolution (human popup / `AI_chooseElection`). A source with no
  secretary vote at all gets as secretary the owner of its building (`getSecretaryGeneral` 2871-2894).
* **Result** (`doVoteResults` 9258-9461): a team vote passes when the leading team's votes >= `iPopulationThreshold`
  % of all possible votes; outcome stored per VOTE TYPE (`setVoteOutcome`). A yes/no vote passes on yes-votes and can
  be defied (`PLAYER_VOTE_NEVER`, anger + loss of loyalty).
* **Victory:** `testVictory` checks every `bVictory` VoteInfo's outcome (7326-7337). So **any passed victory vote of
  any source satisfies every `bDiploVote` victory**; a VoteInfo cannot name a victory. Two `bDiploVote` victories
  would both pass for the same team and the random tie-break picks one - unless the other conditions differ (e.g. a
  building threshold only the Assembly owner meets, and VICTORY_DIPLOMATIC unticked).
* **Victory votes need everyone** (`canDoResolution` 4079-4120): every alive non-minor player must be a voting
  member, none may already hold enough votes alone, and **with GAMEOPTION_ENABLE_UNITED_NATIONS no victory vote can
  be proposed at all** (the `bUN ||` at 4090 makes any voting member block it). That option also forces the first
  `bDiploVote` victory valid at game start (301-313) so the UN can be built.
* **Several sources side by side:** fully supported (the loops run per source; live game has three).
* **Resolutions** can only use the engine's effect flags (`CvVoteInfo::read` 16650-16680): `iTradeRoutes`,
  `bFreeTrade`, `bNoNukes`, `ForceCivics`, `bOpenBorders`, `bDefensivePact`, `bForcePeace`, `bForceNoTrade`,
  `bForceWar`, `bAssignCity`, `bSecretaryGeneral`, `bVictory`. No "grant yields / buildings" resolution. Python can
  read results (`CyGame.getVoteOutcome`, `isVotePassed`, `getSecretaryGeneral`, `isDiploVote` are bound) and add
  effects itself.
* VoteSourceInfo tags (`CvVoteSourceInfo::read` 25265-25305): `iVoteInterval PopupText SecretaryGeneralText
  FreeSpecialist Civic ReligionYields ReligionCommerces` (the last three are per-city bonuses through
  `CvCity::processVoteSourceBonus`, not traced further).
* **AI:** values a vote-source building at +100 (x5 under DIPLOMACY1) or by shared state religion (`CvCityAI.cpp`
  6012-6039, 6103-6106); votes as in section 2.
* Modules: VoteSourceInfo and VoteInfo load through the generic loader (1d) - no live module example (test D1).

### 3c. What this means for a "Sol Assembly" finale

* SAFE: a fourth source `DIPLOVOTE_HZ_SOL_ASSEMBLY` created by a Stellar world wonder, with ordinary resolutions
  (e.g. force a Stellar civic, free trade) and a `Civic` requirement for candidacy.
* RISKY: making its result a separate victory. Route A: give the Assembly a `bVictory` vote and a new victory
  `bDiploVote` + building threshold on the Assembly building, and tell players to untick VICTORY_DIPLOMATIC (else
  both pass, random pick). Route B (cleaner): the Assembly's top vote is a `bSecretaryGeneral` "First Speaker" vote
  with a high `iPopulationThreshold` (e.g. 75); Python sees `getVoteOutcome(VOTE_HZ_FIRST_SPEAKER)` / secretary ==
  team (bound) and grants the marker building of a non-diplo victory (1c). Route B is not blocked by the UN option
  and does not trigger VICTORY_DIPLOMATIC; but a secretary vote happens only every 4 cycles and the AI votes more
  freely in non-victory team votes (attitude > 0 instead of > 7). Both untested (tests D3, D4).

---

## 4. Projects

### 4a. Live projects (READ; `projects.tsv`) - 35 (25 core + 10 Horizons PJ), all on enabled techs

| group | projects (tech column) |
|---|---|
| Space Race (VictoryPrereq VICTORY_SPACE_RACE) | APOLLO_PROGRAM (x91, team, gate of the parts); SS_COCKPIT (x132), SS_LIFE_SUPPORT (x134), SS_STASIS_CHAMBER (x134), SS_DOCKING_BAY (x130): threshold 1; SS_ENGINE (x134): 2, min 1, delay +50 %; SS_CASING (x131): 5, min 1, success -20 % per missing; SS_THRUSTERS (x133): 5, min 1, delay +100 %. All `bSpaceship`, Earth, `PrereqProjects` Apollo 1 |
| world (iMaxGlobalInstances 1) | INTERNET, FIRST_CLONED_MAMMAL, HUBBLE, ENCYCLOPEDIA, IMF, EDEN_PROJECT (x131), CURE_FOR_CANCER, HUMAN_GENOME, LONGEVITY (x116), THEORY_OF_EVOLUTION, THEORY_OF_EVERYTHING; Horizons: TRANSIT_OF_VENUS, PRIME_MERIDIAN, SMALLPOX, NUBIAN_MONUMENTS, GEOPHYSICAL_YEAR, SUBMARINE_CABLE_RING, SEED_BANK_PARTNERSHIP (x117) |
| team (iMaxTeamInstances 1) | SDI, AA_MISSILE_DEFENSES, LASER_AUTO_DEFENSES, ANTI_MISSILE_RAILGUN, ISS, ITER; Horizons: CASSINI_SURVEY, TRANSCONTINENTAL_TELEGRAPH, SPACEGUARD_SURVEY (x131) |

No project sits in the Stellar era; the latest are Transhuman x130-134.

### 4b. Tags (READ, `CvProjectInfo::read` `SRC\CvInfos.cpp` 17027-17124)

`VictoryPrereq TechPrereq iMaxGlobalInstances iMaxTeamInstances iCost iNukeInterception iTechShare
iGlobalMaintenanceModifier iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier
iConnectedCityMaintenanceModifier EveryoneSpecialUnit EveryoneSpecialBuilding bSpaceship bAllowsNukes MovieDefineTag
BonusProductionModifiers VictoryThresholds VictoryMinThresholds iVictoryDelayPercent iSuccessRate CreateSound
iWorldHappiness iGlobalHappiness iWorldHealth iGlobalHealth iWorldTradeRoutes bTechShareWithHalfCivs
iInflationModifier CommerceModifiers PrereqProjects (ProjectType + iNeeded) Categories MapCategoryTypes
AnyonePrereqProject`. Note the spelling: **`AnyonePrereqProject`** (the brief's "AnyoneProjectPrereq" is the getter
name). No tag for a building prerequisite, a free building, yields, or a Python callback.

* Prerequisites checked (`CvPlayer::canCreate` 6944-7026, `CvCity::canCreate` 3047-3060): cost != -1, tech,
  victory switch + no running countdown, global / team limits, no-nukes, `AnyonePrereqProject` built by anyone,
  `PrereqProjects` counts of the own team, map category of the city. Nothing else; no Python hook.
* Effects (`CvTeam::processProjectChange` 4510-4580): team nuke interception, tech share; for each member player
  (only when the count rises): `iGlobalHappiness`, `iGlobalHealth`, `iInflationModifier`, the four maintenance
  modifiers, `CommerceModifiers` (empire-wide %, `changeCommerceRateModifierfromBuildings`); for EVERY living player:
  `iWorldHappiness`, `iWorldHealth`, `iWorldTradeRoutes`; game-wide `EveryoneSpecialUnit` / `EveryoneSpecialBuilding`
  (makes a special-building group constructible for everyone). Note: effects are applied only on increments, not
  reversed on decrement (4530).
* Python: `onProjectBuilt(CyCity, iProject)` fires (`PY\CvEventManager.py` 1857; it already runs hard-coded effects,
  e.g. the Eden Project's terraforming around its city 1871-); `CyTeam.getProjectCount / changeProjectCount` and
  `CyGame.getProjectCreatedCount` are bound.

### 4c. Answers

* **Megaproject chain from projects alone: SAFE.** Stage N with `PrereqProjects` stage N-1 (`iNeeded 1`), team-unique
  (`iMaxTeamInstances 1`) or world-unique; each stage carries one of the effects above. Live pattern: the SS parts'
  `PrereqProjects` on Apollo. Limits: no yields, no per-city effects, no buildings - add those through
  `onProjectBuilt` Python (grant a building in the capital) or `EveryoneSpecialBuilding`.
* **Building requires project: IMPOSSIBLE in XML** (no tag, `CvBuildingInfo` has no project field). Workarounds: a
  special-building group opened by `EveryoneSpecialBuilding` (opens it for everyone in the world), or Python grant.
* **Project requires buildings: IMPOSSIBLE in XML.** Workaround: gate the project on a tech / another project, or
  on a "token" project created by Python (`changeProjectCount`) when the buildings exist (GUESS-level design).
* **Projects as victory carriers: AVOID** (`starshipLaunched` shared flag, 1b). `iVictoryDelayPercent` /
  `iSuccessRate` only matter for delayed (launched) victories.
* **Space Race today: alive.** VICTORY_SPACE_RACE is a normal valid victory in new games; Apollo (x91) and every
  part (x130-134, Transhuman) are on enabled techs; launch from the spaceship screen, arrival after 20 turns x speed
  (+50 % / +100 % if the second engine / thrusters are missing). It is reachable about 15 columns before
  `TECH_KARDASHEV_ASCENSION` (x149) and far cheaper (memory `horizons-pack` "Open findings": reported to the user, not
  changed). BUILDING_SPACE_ELEVATOR (x117, Earth) has `VictoryPrereq VICTORY_SPACE_RACE` only.

---

## 5. Inventory of the live endgame (READ; `inv.py`, core + modules merged, disabled = `bDisable 1`)

### 5a. The last two eras after the round-7 weave

Era names: `C2C_ERA_TRANSHUMAN` ("Transhuman") and `C2C_ERA_GALACTIC` (shown as "Stellar"). 1,085 techs, 965 enabled.

| era | columns | enabled techs | of them round 7 (`TECH_HZ_*`) | unlocks (buildings / units / civics / projects) | iCost per column |
|---|---|---|---|---|---|
| Transhuman | x122 (TRANSHUMAN_LIFESTYLE, gateway) - x134 | 83 | 7 | 567 / 43 / 11 / 9 | 61,449 (x122) ... 93,709 (x134) |
| Stellar | x135 (GALACTIC_LIFESTYLE, gateway) - x147, **x148 empty**, x149 capstone alone | 56 | 5 | 527 / 27 / 31 / 0 | 122,420 (x135) ... 186,934 (x147); **x149 6,000,000** (32x x147) |

Building counts include entries that can never be built on the Sol map (interstellar map categories, prerequisites
on disabled techs); `capdead.py` / `reach.json` tell them apart. Round-7 late techs: HZ_PULSAR_NAVIGATION,
HZ_OCEAN_WORLDS (x123), HZ_PROGRAMMABLE_MATTER (x126), HZ_COMET_HARVESTING, HZ_CLOSED_ECOSYSTEMS (x129),
HZ_BEAMED_PROPULSION (x130), HZ_SELF_REPLICATING_MACHINES (x133), HZ_LAUNCH_LOOPS (x136), HZ_STATITES (x137),
HZ_PLANETARY_SUNSHADES (x138), HZ_GENERATION_SHIPS (x139), HZ_GRAVITATIONAL_LENSING (x141).
The capstone `TECH_KARDASHEV_ASCENSION` (x149, y9): OR `STELLAR_ENGINE`, AND `STAR_LIFTING`, `STELLAR_COMPUTING`,
`ASTROENGINEERING`; no tech requires it. Real cost = iCost x 500 % x era 600 % x speed (ENGINE_FACTS_R7_TECH 499):
180,000,000 beakers at Normal. The full per-tech table (x, y, cost, prerequisites, unlock counts, R7 mark) is the
appendix at the end of this file.

### 5b. Megastructure-like buildings that can be built on the Sol map (`bq.py`, `beff.py`; all live unless marked)

CommerceChanges order = gold, research, culture, espionage; YieldChanges = food, production, commerce.

| building | tech (x) | cost | kind / where | prerequisites | main effect |
|---|---|---|---|---|---|
| Cislunar / Deep Space O'Neill Cylinder | ORBITAL_MEGASTRUCTURES (127) | 2,793 / 1,452 | regular, cislunar / deep space | colony economy buildings | (habitat line) |
| Cislunar Dyson-Harrop Satellite | PHOTONIC_SATELLITES (129) | 3,362 | regular, cislunar | nanosatellite constellation, O'Neill | (power line) |
| The Clarke Ring (FB10) | ANTI_GRAVITY_FIELDS (126) | 36,255 | WW, cislunar | cislunar colony | - |
| Ecumenopolis Earth | PLANETARY_MEGASTRUCTURES (134) | 46,830 | WW, Earth | Palace, Orbital Heat Sink | - |
| Orbital Ring | HZ_LAUNCH_LOOPS (136, re-homed by R7 zDepend) | 54,630 | WW, Earth | Spacescraper, Lofstrom Loop | +6 F +20 P, free Lofstrom Loop, +3 on three launch buildings |
| Halo | COLONY_ARCOLOGY (136) | 16,494 | WW, deep space | - | - |
| Statite Power Constellation (TD) | HZ_STATITES (137) | 52,530 | WW, deep space, near Sun / Mercury / inner | deep-space colony | +1.5 P per citizen, 3 beamed power |
| Terraformed Mars / Venus / Mercury / Luna / Titan / 8 moons / 4 giants | PLANETARY_TERRAFORMING (137) ... JOVIAN_TERRAFORMING (145) | 14,476 - 42,829 | 16 WWs, one per body | long local building lists (Mars: 9 kinds) | +100 culture, free effect building |
| Venus Sunshade (TD) / Mercury Sunshade | HZ_PLANETARY_SUNSHADES (138) | 54,630 / 9,454 | WW | Venus colony / cometary bombardment | - |
| Exodus | COSMIC_PERSPECTIVE (140) | 60,930 | WW, Earth | 3 Launch Arcologies | -1 population in every city (`iGlobalPopulationChange`), +1 gold/+0.5 research |
| 10,000 Year Clock | COSMIC_PERSPECTIVE (140) | 58,830 | WW, Earth, peak | - | 3 priests |
| Encyclopedia Galactica | DATA_ARCHIVAL (141, re-homed by FB zDepend) | 75,930 | WW, Earth | Universal Library x3 | free Universal Library, education |
| The Dyson Tree Grove (OW) | ADAPTIVE_RADIATION (142) | 36,755 | WW, deep space | deep-space colony | +2 health everywhere |
| Bracewell Probes | ACNP_PROPULSION (143) | 34,707 | WW, deep space | Bishop Ring | +800 research +100 espionage |
| Deep Space Bishop Ring | COLONY_ARCOLOGY (136) | 4,123 | regular, deep space | 3 bonus conditions | +10 F +250 P +10 C, radius 3 |
| Deep Space McKendree Cylinder | PLANET_ENGINEERING (144) | 9,636 | regular, deep space | Bishop Ring | +10 F +300 P +20 C |
| Star-Lift Volatiles Terminal (FB12) | STAR_LIFTING (144) | 14,055 | regular, cislunar | - | +3 trade routes |
| The Topopolis (OW) | ORBITAL_ENGINEERING (145) | 60,255 | WW, inner deep space, pop > 249 | colony + habitat belt | +4,000 F, +1.5 P +2.5 C per citizen, +2 happy everywhere |
| Solar Dyson Sphere | ASTROENGINEERING (145) | 42,829 | WW, deep space | Bishop Ring + 3 McKendree | +1,000 gold +25,000 research (+1,200 research with the capstone) |
| Swarm Collector Station | ASTROENGINEERING (145) | 15,000 | regular, every space colony | any solar array | +2,000 research, power |
| Swarm Computation Relay | STELLAR_COMPUTING (146) | 25,000 | regular, every space colony | Swarm Collector | +3,000 research, +50 % research |
| Solar Matrioshka Brain | STELLAR_COMPUTING (146) | 47,590 | WW, deep space | McKendree in city + Dyson Sphere | +50,000 research +100 culture, 1 free tech |
| Solar Core Probe | ARTIFICIAL_STARS (146) | 59,621 | WW, deep space next to the Sun | McKendree, Sun Scoop | +900 research |
| Computronium Titan | STELLAR_COMPUTING (146) | 69,062 | WW, Titan | - | +100 commerce, free Computronium Tower |
| Dyson Swarm Coordinator | KARDASHEV_ASCENSION (149) | 160,000 | WW, deep space, pop 100 | see 1a | **wins VICTORY_DYSON_SWARM** |
| Time Ship | KARDASHEV_ASCENSION (149) | 161,730 | WW, Earth | Time Machine | +10 happy, small yields |

Not buildable on the Sol map (interstellar / plasma / Milky Way / universal map categories or disabled techs): every
`BUILDING_INTERSTELLAR_*` (Dyson Sphere, Dyson Swarm, Matrioshka, Shkadov Thruster, Banks Orbital, Topopolis,
Unobtainium Source ...), `BUILDING_TRANSTELLAR_*`, `BUILDING_INTERGALACTIC_*`, Galactic Core Dyson Sphere, Omniverse,
Earth History Backup, Project Persephone, the Kepler / Gliese / Hyades colonies, Artificial Constellation. There is
no Sol "stellar engine" building (TECH_STELLAR_ENGINE x147 unlocks only map-dead or ordinary entries; see the
appendix count).

### 5c. Round 6 "Outbound" (staging `AO`, `AX`; READ in the live module + notes)

* **AO** (`Horizons_AO_*`): 6 world wonders (live techs after the round-7 re-homes) - The Lunar Ark (CRYONICS x125),
  Starshade Flotilla (OPTRONICS x126), Sailbeam Array (HZ_BEAMED_PROPULSION x130), Project Daedalus
  (NUCLEAR_PULSE_PROPULSION x134), Oort Relay Chain (FUSION_SPACECRAFT x138), Solar Gravitational Lens Telescope
  (HZ_GRAVITATIONAL_LENSING x141) - and 15 one-time "report" events (`EVENTTRIGGER_HZ_AO_*`, `iWeight -1`, paced by
  `hzAtlasStoryTurn`, `bPickCity` + the wonder). Pure XML.
* **AX** (`Horizons_AX_*`): `BUILDING_HZ_WORLDSHIP_YARD` (national wonder, orbital, `TECH_HZ_GENERATION_SHIPS` x139
  after the round-7 re-home, 24,255, `ConstructCondition` population > 120); six units
  `UNIT_HZ_WORLDSHIP_<STAR>` (`iMaxGlobalInstances 1`, `PrereqOrBuildings` the yard; techs x139, x139,
  COSMIC_PERSPECTIVE x140, ACNP_PROPULSION x143, ANTIMATTER_ROCKETS x144, ASTROENGINEERING x145; 16,000-66,000
  hammers);
  mission `MISSION_HZ_DEPART` / outcome `OUTCOME_HZ_WORLDSHIP_DEPART` with embedded Python `HzAxDepart<Star>`.
* **What exists after a departure** (notes_AX 72-109 + the live block): the unit is consumed (Action default
  `bKill`); the yard city loses N citizens (20-40, never below 100), its food store is capped at half the new
  threshold, it gets a 20 x speed% happiness timer and the culture burst (10,000-20,000); one building
  `BUILDING_HZ_DEPARTURE_<STAR>` (iCost -1, `bNeverCapture` = destroyed if the city is taken, empire-wide +1 happy
  +2 % research) is put in the yard city by `changeHasBuilding`; every other civ gets a message. The engine's
  `CvGame` unit-created count (never decremented) blocks a second ship of that name. **No flag, no script data** is
  written (the pack's rule: nothing in `CyGame` script data, ENGINE_FACTS_R6 E). The eight letters are
  `iWeight -1` triggers; each, once fired, is marked fired for that player (`isTriggerFired`).
* **Counting departures for a finale:** robust per team = `CyTeam.getBuildingCount(hall)` over the six halls (lost
  if the hall city falls); world-wide history = `CyGame.getUnitCreatedCount(ship)` (bound; counts ships built, not
  departed) - a ship that still exists has not departed. For a pure-XML victory "own all six Departure Halls" =
  six `VictoryThreshold` entries of 1 (one per hall). "Any N of six" needs Python (marker building). No AI ever
  builds or departs a worldship (notes_AX 250), so such a finale is human-only.

### 5d. Everything that requires the capstone (`capstone.txt`; reachability by `capdead.py`, a static fixpoint that ignores the obsolete-prerequisite waiver)

* Civic: CIVIC_ASCENDANCY. Units: UNIT_SHAPESHIFTING_WORK_CREW, UNIT_HYPERINTELLIGENT_WORK_CREW, UNIT_ENERGY_ENTITY.
  Projects: none. Techs: none.
* 32 buildings. **Unbuildable on Sol:** BUILDING_ASCENSION_GATE (Scientific victory), BUILDING_DEEP_THOUGHT,
  BUILDING_UNIVERSAL_ECONOMY, BUILDING_DEEP_SPACE_ASCENDED_PLANET (each needs an interstellar / multiversal
  building). **Reachable (28):** DYSON_SWARM_COORDINATOR, TIME_SHIP, FLATLAND, MITHRIL_IMPORTER, MITHRIL_FOUNDRY,
  HISTORICAL_RECREATION, TACHYONIC_ANTITELEPHONE, EDUCATION_MINDLESS, EDUCATION_OMNISCIENCE, the six
  HUMAN_MOD_* (ARCHAILECT, ATEMPORAL, HIGH_DIMENSIONAL, METAPHYSICAL, NON_SPATIAL, PURE_ENERGY),
  EFFECT_COSMIC_EXPANSION_POWER_PLANT, EFFECT_UNIVERSAL_ECONOMY, FB8_ASCENSION_GALLERY, CISLUNAR_METAMORPHIC_STATION,
  CISLUNAR_QUANTUM_THRUSTERS, DEEP_SPACE_EXOTIC_ARCHITECTURE, DEEP_SPACE_QUANTUM_THRUSTERS,
  DEEP_SPACE_TEMPERATURE_REGULATOR, GIGAVERSE_PORTAL, PETAVERSE_PORTAL, MARTIAN_MONUMENT, and three METAVERSE_*
  centres (several of these are effect / bonus buildings, not player choices).

---

## 6. Python hooks for finales (READ)

**Events** (`PY\CvEventManager.py` handler map 47-120, fired from the DLL through `CvEventReporter`):

| event | fired from | args | note |
|---|---|---|---|
| `BeginGameTurn` | `CvGame::doTurn` start (`CvGame.cpp` 5711) | (iGameTurn,) | once per game turn |
| `EndGameTurn` | `CvGame::doTurn` (5806), **before `testVictory` (5871) of the same doTurn** | (iGameTurn,) | a marker granted here wins at the end of this same turn |
| `BeginPlayerTurn` / `EndPlayerTurn` | `CvPlayer.cpp` 3731 / 3871 | (iGameTurn, iPlayer) | per player |
| `cityDoTurn` | `CvCity.cpp` 1475 | (CyCity, iPlayer) | per city per turn - the expensive one in a 161-city empire |
| `buildingBuilt` | city production (`CvCity.cpp` 15798), unit build (`CvUnit.cpp` 10072) | (CyCity, iBuilding) | GUESS: not fired for `changeHasBuilding` grants |
| `projectBuilt` | `CvCity.cpp` 15836 | (CyCity, iProject) | live user: Eden Project terraforming |
| `techAcquired` | `CvTeam.cpp` 5172 / 5299 | (iTech, iTeam, iPlayer, bAnnounce) | |
| `victory` / `GameEnd` | `setWinner` / `setGameState` | (iTeam, iVictory) / (iTurn,) | |

**How to hook in, two proven patterns:**
1. **The pack's own pattern (preferred, multiplayer-safe, no core event file touched):** an `iWeight -1` event
   trigger (tested every turn for every player outside the random lottery, `CvPlayer::doEvents`) with
   `<PythonCanDo>` pointing to a thin wrapper in `PY\EntryPoints\CvRandomEventInterface.py` that lazily imports a
   pack module (`HzAtlas.storyTurn`, `HzTapestry.*`; ENGINE_FACTS_R6 C11). The choice popup IS the event: 1-3
   `EventInfo` choices, each may run `<PythonCallback>`. The human gets the normal event popup; the AI answers
   itself. This is how the pack shows "a popup with choices" (Great Survey, Old Books, Prospectors). RUN: rounds 6-7
   bench (`ATLAS_TESTS.md`, `TAPESTRY_TESTS.md`).
2. **BUG event registration:** a `MOD\Assets\Config\<Name>.xml` with `<mod id=".." module=".."><event
   type="EndGameTurn" function="onEndGameTurn"/></mod>` and a `<load mod="<Name>"/>` line in `Config\init.xml`
   (live example `Config\CaptureSlaves.xml`, init.xml line 103). Needs a core-file patch (init.xml; the bench hook
   already patches that file, backup `init.xml.pre-horizons2.bak`).
3. Raw `CyPopupInfo` with `BUTTONPOPUP_PYTHON` + the `CvEventManager.Events` table (ids >= 1000, 132-191) exists
   but is not network-synchronised by itself and is not used by the pack - avoid.

**Data storage** (ENGINE_FACTS_R6 E): never `CyGame.setScriptData` (BUG's `BugData` owns it and rewrites it on each
save); use `SdToolKit.sdSetGlobal("Horizons", key, value)`. The pack so far stores nothing: every answer is
recomputed from game state (buildings owned, trigger-fired flags, `getBuildingOriginalTime`) - keep that rule;
counts for a finale should come from buildings / projects the engine already saves.

**Cost of one per-turn whole-empire check:** RUN reference: a trigger that scans the whole map in the DLL costs
0.72 ms per call on 21,600 plots, a `bPickCity` + `BuildingsRequired` trigger 0.005 ms (memory
`atlas-bench-findings`). A Python loop is much slower: GUESS 20-100 ms for a full Python plot scan of a Standard Sol
map (23,104 plots, 2-3 bound calls each) - acceptable once per game turn, not per player or per city. Cheap checks:
`CyTeam.getBuildingCount(i)`, `getProjectCount`, `CyPlayer.getTotalPopulation`, `CyGame.getTotalPopulation`
(all O(1), bound). Useful bindings verified: `CyGame.setWinner / isVictoryValid / getVoteOutcome / isVotePassed /
getSecretaryGeneral / isDiploVote / changeDiploVote / getUnitCreatedCount / getBuildingCreatedCount /
getProjectCreatedCount / makeSpecialBuildingValid`, `CyTeam.getBuildingCount / getProjectCount / changeProjectCount /
getVictoryCountdown / canLaunch`, `CyCity.changeHasBuilding`, `CyPlot.getTerrainType / setTerrainType / getOwner`,
`CyMap.numPlots / plotByIndex`.

---

## 7. Engine changes (only where XML / Python cannot do it)

| # | change | why | size / risk |
|---|---|---|---|
| E1 | `CvInitCore::read`: after reading `m_abVictories`, if `m_iNumVictories < GC.getNumVictoryInfos()` grow the array and set the new entries to `true` (the new-game default). Better: write the victory Types next to the array and remap by Type (bigger, changes the save format). | old saves (the user's 2024 save) see every later victory as disabled (1e) | ~10 lines in one function, no save-format change; risk low (only loads with fewer victories than the XML; same on every MP machine). Also turns ON a victory the player might have wanted off - acceptable |
| E2 | (optional) a Python veto per VictoryInfo, e.g. a new tag `PythonCheck` called from `testVictory` | a pure Python condition without a marker building | ~30 lines + a new info tag; not needed - the marker-building route covers it |
| E3 | (optional) a `bVictory` VoteInfo naming its victory (new tag `VictoryType`; `testVictory` 7326-7337 would match it) | a distinct Assembly victory next to VICTORY_DIPLOMATIC | ~15 lines + tag; medium risk (vote screens, AI) |
| E4 | (optional) per-victory `starshipLaunched` | project-threshold victories other than the spaceship | ~20 lines + save format change (array per team x victory); not recommended |

Everything else asked for (new victories, building / culture / population / land conditions, Python-decided wins,
vote sources, project chains) needs no engine change.

---

## 8. Author checklist and templates (for the parts judged SAFE)

### 8a. A new victory carried by buildings (pattern of VICTORY_DYSON_SWARM)

File `MOD\Assets\Modules\Horizons\Horizons_<B>_CIV4VictoryInfo.xml` (root element names are matched literally; a
wrong root loads nothing, silently - ENGINE_FACTS_R7_TECH (a)):

```xml
<?xml version='1.0' encoding='UTF-8'?>
<Civ4VictoryInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">
	<VictoryInfos>
		<VictoryInfo>
			<Type>VICTORY_HZ_EXAMPLE</Type>
			<Description>TXT_KEY_VICTORY_HZ_EXAMPLE</Description>
			<Civilopedia>TXT_KEY_VICTORY_HZ_EXAMPLE_PEDIA</Civilopedia>
			<!-- optional, ANDed with the buildings: <CityCulture>CULTURELEVEL_LEGENDARY</CityCulture>
			     <iNumCultureCities>5</iNumCultureCities>  /  <iPopulationPercentLead>10</iPopulationPercentLead> -->
		</VictoryInfo>
	</VictoryInfos>
</Civ4VictoryInfo>
```

On each carrier building (in its own module building file):

```xml
			<VictoryPrereq>VICTORY_HZ_EXAMPLE</VictoryPrereq>   <!-- hides / blocks it when the victory is off -->
			<VictoryThresholds>
				<VictoryThreshold>
					<VictoryType>VICTORY_HZ_EXAMPLE</VictoryType>
					<iThreshold>1</iThreshold>            <!-- team must OWN at least this many -->
				</VictoryThreshold>
			</VictoryThresholds>
```

Easy to get wrong:
* At least ONE building threshold (or another condition) - a VictoryInfo with no condition wins at turn 11.
* `iVictoryDelayTurns` stays 0 (a delay needs a spaceship launch); no `VictoryThresholds` on projects; no `bDiploVote`
  unless the victory really is a vote; no `bTotalVictory`; no `VictoryMovie` unless a real movie art define exists.
* Text keys for Description (+ Civilopedia) in `XML\GameText\Modules\Horizons\...` (schema-validated file).
* Several victory files: their names fix the index order - never add a file that sorts before an existing one
  after a save exists (1e). Append-only, like techs.
* Thresholds on a building that is captured / destroyed simply stop counting; make carriers `iConquestProb 0` or
  `bNeverCapture 1` as the design wants (the Coordinator has `iConquestProb 0`).
* Buildings in a module that already exist (core / P2K) need a merge entry to get a threshold - merge entries drop
  4 building tags unless restated (memory `c2c-merge-entry-losses`, `HZ\tools\R7_TOOLS.md`); verify that
  `VictoryThresholds` survives a merge (`CvBuildingInfo::copyNonDefaults` 4238-4244 copies them; READ) - safer to
  put thresholds on NEW buildings only.

### 8b. A Python-decided victory (marker building)

```xml
		<BuildingInfo>
			<Type>BUILDING_HZ_EXAMPLE_TRIUMPH</Type>          <!-- marker, never built by hand -->
			<Description>TXT_KEY_BUILDING_HZ_EXAMPLE_TRIUMPH</Description>
			<Help>TXT_KEY_BUILDING_HZ_EXAMPLE_TRIUMPH_HELP</Help>   <!-- state the real rule here: the victory screen shows only this name -->
			<iCost>-1</iCost>                                  <!-- canConstruct refuses it (CvPlayer.cpp 6810) -->
			<bNeverCapture>1</bNeverCapture>
			<bNukeImmune>1</bNukeImmune>
			<MapCategoryTypes>                                 <!-- every Sol category, as BUILDING_HZ_SPIRIT_* (batch AA) -->
				<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_CISLUNAR</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_LUNAR</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_MARTIAN</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_VENUSIAN</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_JOVIAN</MapCategoryType>
				<MapCategoryType>MAPCATEGORY_TITANIC</MapCategoryType>
			</MapCategoryTypes>
			<VictoryThresholds>
				<VictoryThreshold>
					<VictoryType>VICTORY_HZ_EXAMPLE</VictoryType>
					<iThreshold>1</iThreshold>
				</VictoryThreshold>
			</VictoryThresholds>
		</BuildingInfo>
```

Python (2.4, called once per game turn from an `iWeight -1` trigger's `PythonCanDo` wrapper or an `EndGameTurn`
handler; returns False so no popup):

```python
GC = CyGlobalContext()                                  # sketch; conditionMet / logFirstError are the module's own

def checkExampleFinale():
	try:
		GAME = GC.getGame()
		iV = GC.getInfoTypeForString("VICTORY_HZ_EXAMPLE")
		iM = GC.getInfoTypeForString("BUILDING_HZ_EXAMPLE_TRIUMPH")
		if iV < 0 or iM < 0 or not GAME.isVictoryValid(iV):
			return
		for iPlayer in range(GC.getMAX_PC_PLAYERS()):
			pPlayer = GC.getPlayer(iPlayer)
			if not pPlayer.isAlive() or pPlayer.isMinorCiv():
				continue
			if GC.getTeam(pPlayer.getTeam()).getBuildingCount(iM) > 0:
				continue
			if conditionMet(iPlayer):                      # the finale's own rule
				pCity = pPlayer.getCapitalCity()
				if pCity is not None:   # NOTE (r8-python): CyCity has no isNone() in this build; getCity() etc. return None
					pCity.changeHasBuilding(iM, True)
	except:
		logFirstError()
```

Rules: stateless (recompute from the game every turn), no `setScriptData`, every exception caught (pack style of
`HzAtlas` / `HzTapestry`). Do not call `setWinner` unless the marker route is impossible.

### 8c. A fourth vote source (copy of the live UN wiring)

`Horizons_<B>_CIV4VoteSourceInfos.xml` (root `Civ4VoteSourceInfos` / `VoteSourceInfos` / `VoteSourceInfo`):

```xml
		<VoteSourceInfo>
			<Type>DIPLOVOTE_HZ_SOL_ASSEMBLY</Type>
			<Description>TXT_KEY_BUILDING_HZ_SOL_ASSEMBLY</Description>
			<PopupText>TXT_KEY_POPUP_CHOOSE_ELECTION</PopupText>
			<SecretaryGeneralText>TXT_KEY_HZ_SOL_ASSEMBLY_SPEAKER</SecretaryGeneralText>
			<iVoteInterval>5</iVoteInterval>
			<FreeSpecialist>NONE</FreeSpecialist>
			<Civic>NONE</Civic>                 <!-- or a Stellar civic: only its adopters can be candidates -->
			<ReligionYields/>
			<ReligionCommerces/>
		</VoteSourceInfo>
```

The building: `<DiploVoteType>DIPLOVOTE_HZ_SOL_ASSEMBLY</DiploVoteType>` + `<bForceTeamVoteEligible>1` (+ no
`VictoryPrereq`, or the new victory). `Horizons_<B>_CIV4VoteInfo.xml` (root `Civ4VoteInfo` / `VoteInfos` /
`VoteInfo`): at least one `bSecretaryGeneral` vote (otherwise the building owner is permanent secretary) and the
resolutions, each with

```xml
			<iPopulationThreshold>51</iPopulationThreshold>
			<iMinVoters>3</iMinVoters>
			<bFreeTrade>1</bFreeTrade>                  <!-- one engine effect flag, see 3b -->
			<DiploVotes>
				<DiploVote>
					<DiploVoteType>DIPLOVOTE_HZ_SOL_ASSEMBLY</DiploVoteType>
					<bValid>1</bValid>
				</DiploVote>
			</DiploVotes>
```

Text keys: Description of every vote, the popup / secretary texts.

### 8d. A megaproject chain

```xml
		<ProjectInfo>
			<Type>PROJECT_HZ_EXAMPLE_STAGE_2</Type>
			<Description>TXT_KEY_PROJECT_HZ_EXAMPLE_STAGE_2</Description>
			<Civilopedia>TXT_KEY_PROJECT_HZ_EXAMPLE_STAGE_2_PEDIA</Civilopedia>
			<MapCategoryTypes><MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType></MapCategoryTypes>
			<TechPrereq>TECH_ASTROENGINEERING</TechPrereq>
			<iMaxTeamInstances>1</iMaxTeamInstances>   <!-- or iMaxGlobalInstances 1 for a world-unique stage -->
			<iCost>120000</iCost>
			<PrereqProjects>
				<PrereqProject>
					<ProjectType>PROJECT_HZ_EXAMPLE_STAGE_1</ProjectType>
					<iNeeded>1</iNeeded>
				</PrereqProject>
			</PrereqProjects>
			<iGlobalHappiness>2</iGlobalHappiness>
			<CommerceModifiers><iCommerce>0</iCommerce><iCommerce>10</iCommerce></CommerceModifiers>
			<MovieDefineTag>ART_DEF_MOVIE_HZ_EXAMPLE_STAGE_2</MovieDefineTag>
			<Button>Art/Interface/Buttons/Horizons/hz_example_stage_2.dds</Button>
		</ProjectInfo>
```

Easy to get wrong: `AnyonePrereqProject` (not "AnyoneProjectPrereq"); `MapCategoryTypes` decides which cities may
build it (projects are Earth-only unless stated); no `bSpaceship`, no `VictoryPrereq` / thresholds; effects are
applied only when the count rises.

---

## 9. Tests needed in the game

| id | test | look at |
|---|---|---|
| V0 | load the user's 2024 save (copy), Python console: `CyGame().isVictoryValid(gc.getInfoTypeForString("VICTORY_DYSON_SWARM"))`, and all 11 indices | expected False for index 10 (proves 1e); then the same after DLL fix E1 |
| V1 | a module `Horizons_*_CIV4VictoryInfo.xml` with one test victory + marker building; new game | `GC.getNumVictoryInfos()` 12, `getInfoTypeForString` > -1, listed in custom-game setup and Hall of Fame dropdown |
| V2 | autoplay game, Python grants the marker in turn T | `getVictory()` / `getWinner()` set at the end of T, game state EXTENDED (autoplay), replay message `TXT_KEY_GAME_WON` |
| V3 | victory screen (eyes) with the new victory valid | its name, the "1 x marker" row, own vs rival counts |
| V4 | same with Mastery (VICTORY_TOTAL) ticked | nobody wins by the new victory (expected from 7485-7503) |
| V5 | real human game (not autoplay): marker victory, then `setWinner` variant | end sequence popups (won popup, replay, info, Hall of Fame), "one more turn" |
| V6 | Dyson Swarm end to end in a new game (cheat the prerequisites) | the Coordinator wins on the turn it completes |
| A1 | AI autoplay, an AI given every prerequisite of the Coordinator | does any AI ever queue it (expected no) |
| D1 | module VoteSource + VoteInfo + building | `CyGame().isDiploVote(i)` true after the building; elections every interval |
| D2 | own Apostolic Palace, then research TECH_MASS_MEDIA | `isDiploVote(DIPLOVOTE_POPE)` turns false? |
| D3 | secretary-type "speaker" vote in the new source | `getVoteOutcome(vote)` / `getSecretaryGeneral(source)` = winner team after the election |
| D4 | game option United Nations on | no victory resolution is ever offered (expected) |
| P1 | two-stage project chain | stage 2 refused before stage 1; effects applied; `onProjectBuilt` grant works |
| C1 | per-turn Python check, 161-city save (copy) | time per call (target < 50 ms), no PythonErr.log entries |

---

## 10. Mastery games and the destinies (follow-up, 2026-11-14)

Premise (from r8-engine): the player's 2024 save holds 10 victories, all ON, VICTORY_TOTAL (Mastery) included. So
`testVictory` clears every ordinary winner (1b; `SRC\CvGame.cpp` 7485-7503) - no destiny can end that game.

### 10a. What a Mastery game does with a met victory (READ)

Per turn, for each team and EVERY valid victory, `testVictory(V, team)` still runs in full BEFORE the Mastery
clear (7448-7483). When a team meets V:
1. `CvTeam::m_aiVictoryCountdown[V]` is set to 0 (delay-0 victories, 7457-7461) and **stays 0** - the clear only
   empties the local winner list; nothing resets the countdown (`resetVictoryProgress` runs only on a failed launch
   roll, and building victories roll against 100 %). This is a real, saved per-team record "V's conditions were
   met": saved by Type (`REMAPPED_CLASS_TYPE_VICTORIES`, `CvTeam.cpp` 6583), bound as `CyTeam.getVictoryCountdown(iV)`
   (`CyTeamInterface.cpp` 176). `>= 0` = met (or, for the Space Race, launched).
2. The project block of `testVictory` sets `CvGame::starshipLaunched[team] = true` (7413-7426) for ANY victory that
   passes, not only the spaceship. This flag is the only met-victory input of the Mastery score:
   `CvTeam::getTotalVictoryScore` (7308-7464) = wonder share + population share + land share + culture share + 30
   per city at the cultural-victory level + power-history share + top holy-city religion % + **100 if
   `getStarshipLaunched`** ("Starship points! Big money."). One flag, worth 100 once - not per victory.
3. Side effect: `CvPlayer::canConstruct` refuses every building whose `VictoryPrereq` is V once the team's countdown
   for V is >= 0 (`CvPlayer.cpp` 6834-6842); same for projects (`canCreate` 6963-6979).
4. Nothing else: no message, no popup, no replay line (the only related text, `TXT_KEY_VICTORY_RESET`, is sent only
   on a failed launch and is suppressed when a Total victory is valid, `CvTeam.cpp` 5003-5015). `calculateScore`
   (`PY\CvGameUtils.py` 88-) gets `bVictory` true only for the actual winner (`CvReplayInfo.cpp` 109,
   `CvGameTextMgr.cpp` 32608) - no "victory points" exist in C2C / BUG Python (grep).

**What the player sees:** nothing at the moment of completion. On the victory screen the Mastery tab
(`CvVictoryScreen.py` 313-547) is drawn INSTEAD of the per-victory list and `return`s before it, so a met destiny's
row ("1 x Coordinator") is never shown in a Mastery game; the only visible change is the Mastery row "Spaceship:
Launched / 100" (482-503, `teamLaunchedShip` 1510-1516 reads the same flag) - if it was not already set. GUESS: in the
player's 161-city game it is already set (VICTORY_CULTURAL needs just 10 Monumental cities), so a destiny adds 0
Mastery points; test M1.

### 10b. Would a round-8 building-threshold victory count automatically?

* As a record: **yes** - its countdown goes to 0 and stays (10a.1), with no code. Python can read it.
* In the Mastery score: only through the shared +100 flag (probably already spent). Extra points per destiny are
  **impossible without the DLL**: the score is computed in `CvTeam::getTotalVictoryScore` and read as such by the
  screen (525, 545), Mercy rule and the final Mastery pick; there is no Python hook. A DLL change would be ~8 lines
  (+N per non-total victory with `getVictoryCountdown >= 0`), but it shifts Mastery and Mercy balance and AI
  comparisons - not recommended for this round.
* On the screen: **no** - needs a Python edit of `PY\Screens\CvVictoryScreen.py`, Mastery block, just before
  "# Score Totals" (line 522): about 10 lines, e.g. one row per round-8 victory (`GC.getVictoryInfo(i).getDescription()`
  + "fulfilled" when `CyTeam.getVictoryCountdown(i) >= 0`, rival column the same for `CyTeamBest`). A core Python
  patch (fenced block, backup), same style as the round-6/7 screen patches.

### 10c. Is Mastery disturbed by four more victories? (READ)

* No count of victory types anywhere: `getTotalVictoryScore` never loops victories; the Mastery code in
  `testVictory` only looks for the `bTotalVictory` entry; game start turns every victory ON when Mastery is ON
  (287-299), new ones included. Appending victories is neutral.
* World-wonder dilution: the wonder component divides by the number of ALL building types with
  `iMaxGlobalInstances 1` (7325-7331, includes unbuildable ones) - every new world wonder lowers every team's wonder
  share by the same factor (hundreds of wonders exist; a few more is a few percent, rank-neutral). Keep marker
  buildings WITHOUT `iMaxGlobalInstances` (the Departure Halls' rule) so they stay out of that count.
* Side findings, not caused by round 8: (1) with Mastery valid the loop at 7487-7503 `break`s before
  `iVictoryTypeMastery = iI`, so the final Mastery winner is declared with victory index 0 = VICTORY_SCORE (no
  Mastery movie, "Score victory" text) - cosmetic DLL bug, one-line fix (assign before the break). (2)
  `getStarshipLaunched(int)` treats its argument as a PLAYER id while `getTotalVictoryScore` passes a TEAM id - right
  only while team id == player id (normal games without permanent teams).
* Caution for the content: `VictoryPrereq` locks a building once its victory is met (10a.3). In a Mastery game that
  happens right after completion - so put `VictoryPrereq` only on the final carrier (or nowhere), never on chain
  buildings the player should keep building afterwards.

### 10d. Recommendation: the finale that still lands under Mastery

* **Chronicle event on completion, pure XML (SAFE, round-5/6 pattern):** per destiny one trigger, `iWeight -1`, not
  recurring, `iPercentGamesActive 100`, `bPickCity 1` + `BuildingsRequired` = the destiny's carrier (or marker)
  building + `iNumBuildings 1` (ENGINE_FACTS_R6 D16). The carrier completes during the city turn and
  `CvPlayer::doEvents` runs later in the same `CvPlayer::doTurn` (`CvPlayer.cpp` 3811 cities, 3846 events), so the
  popup comes on the completion turn. It needs no Python and is independent of Mastery; in a non-Mastery game it
  fires on the winning turn as well (GUESS on popup order next to the victory sequence; test M2). Paced or not is a
  design choice (`hzAtlasStoryTurn` would delay it - do not pace a finale).
* **Lasting reward** in the event's choices: a permanent building (`Building` + `iBuildingChange 1`, empire-wide
  effects on it), happiness, culture, a golden age; avoid `iTechPercent` (capstone int32 trap, memory
  `c2c-event-authoring-gotchas`) and keep one always-applicable choice (a `-1` trigger is marked fired only when a
  choice applies).
* **Make it visible:** the 10-line Mastery-tab patch (10b) listing the destinies as fulfilled. (A replay line cannot
  come from XML; GUESS: Python `CyGame.addReplayMessage` may be bound - not checked.)
* **Do not** rely on Mastery points for the reward, and do not use `setWinner` in a Mastery game (it would end the
  game the player chose to play to the end).
* Requires fix E1 in the player's save, otherwise the four destinies are OFF there and their carriers unbuildable
  (1e; INSTALL_CHECKLIST_R8 item 6).

| id | test | look at |
|---|---|---|
| M1 | 2024 save (copy): `CyGame().getStarshipLaunched(0)`, `GC.getTeam(0).getVictoryCountdown(i)` for all i | which victories the player has already "met"; is the +100 already counted |
| M2 | Mastery game, grant a destiny carrier | countdown 0 next turn, game continues, chronicle popup the same turn, no other message, carrier `VictoryPrereq` lock |

---

## Appendix - every enabled technology of the Transhuman (TH) and Stellar (ST) eras

Generated by `research/r8-res-endgame/inv.py` + `tech_md.py` from the live core + module tech files (merged by Type).
B / U / C / P = buildings / units / civics / projects whose prerequisite (PrereqTech or TechTypes) is this tech -
buildings include entries that can never be built on the Sol map. R7 = a round-7 `TECH_HZ_` tech.

| era | x | y | tech (TECH_ dropped) | iCost | OR prereqs | AND prereqs | B | U | C | P | R7 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TH | 122 | 9 | TRANSHUMAN_LIFESTYLE | 61,449 | CLOAKING,PERSONAL_ROBOTS,LUNAR_TRADE,SUPERCHARGED_CRYSTALLOGRAPHY,DESIGNER_MICROBIOLOGY,HYPOTHETICAL_BIOCHEMISTRY | CYBERSOCIAL_INTEGRATION,CYBERNETICS | 7 | 0 | 0 | 0 |  |
| TH | 123 | 1 | DEEP_SPACE_COLONIES | 63,426 | TRANSHUMAN_LIFESTYLE | HZ_SPIN_GRAVITY,LUNAR_TRADE | 14 | 1 | 0 | 0 |  |
| TH | 123 | 3 | ARTIFICIAL_PHOTOSYNTHESIS | 63,426 | TRANSHUMAN_LIFESTYLE | SUPERCHARGED_CRYSTALLOGRAPHY,DESIGNER_MICROBIOLOGY,HYPOTHETICAL_BIOCHEMISTRY | 12 | 0 | 0 | 0 |  |
| TH | 123 | 5 | HZ_PULSAR_NAVIGATION | 63,426 | TRANSHUMAN_LIFESTYLE |  | 1 | 0 | 0 | 0 | R7 |
| TH | 123 | 7 | UNIFICATION_PHYSICS | 63,426 | TRANSHUMAN_LIFESTYLE | LEVITATION,CLOAKING | 6 | 0 | 0 | 0 |  |
| TH | 123 | 9 | BINARY_LEGISLATION | 63,426 | TRANSHUMAN_LIFESTYLE | BATTLEFIELD_SPORTS,PERSONAL_ROBOTS | 8 | 0 | 1 | 0 |  |
| TH | 123 | 11 | SYNTHETIC_SYNESTHESIA | 63,426 | TRANSHUMAN_LIFESTYLE | DESIGNER_MICROBIOLOGY,HYPOTHETICAL_BIOCHEMISTRY | 4 | 0 | 0 | 0 |  |
| TH | 123 | 13 | NEURON_ENGINEERING | 63,426 | TRANSHUMAN_LIFESTYLE | SUPERCHARGED_CRYSTALLOGRAPHY,DESIGNER_MICROBIOLOGY,HYPOTHETICAL_BIOCHEMISTRY | 6 | 1 | 0 | 0 |  |
| TH | 123 | 15 | PLANETARY_TRADE | 63,426 | TRANSHUMAN_LIFESTYLE | PLANETARY_COLONIZATION,LUNAR_TRADE | 14 | 3 | 0 | 0 |  |
| TH | 123 | 17 | SPECIES_UPLIFTING | 63,426 | TRANSHUMAN_LIFESTYLE |  | 4 | 1 | 0 | 0 |  |
| TH | 123 | 19 | HZ_OCEAN_WORLDS | 63,426 | TRANSHUMAN_LIFESTYLE |  | 3 | 0 | 0 | 0 | R7 |
| TH | 124 | 1 | KUIPER_BELT_EXPLORATION | 65,511 | DEEP_SPACE_COLONIES | ARTIFICIAL_PHOTOSYNTHESIS,UNIFICATION_PHYSICS,HZ_PULSAR_NAVIGATION | 16 | 2 | 0 | 0 |  |
| TH | 124 | 3 | HYPERMAGNETICS | 65,511 | UNIFICATION_PHYSICS | NEURON_ENGINEERING | 12 | 0 | 0 | 0 |  |
| TH | 124 | 5 | SIMULATED_REALITY | 65,511 | UNIFICATION_PHYSICS | ARTIFICIAL_PHOTOSYNTHESIS,BINARY_LEGISLATION,SYNTHETIC_SYNESTHESIA,NEURON_ENGINEERING | 8 | 0 | 1 | 0 |  |
| TH | 124 | 7 | FROST_BEAMS | 65,511 | UNIFICATION_PHYSICS |  | 5 | 0 | 0 | 0 |  |
| TH | 124 | 9 | BINARY_SUBCONSCIOUSNESS | 65,511 | BINARY_LEGISLATION | UNIFICATION_PHYSICS,SYNTHETIC_SYNESTHESIA,NEURON_ENGINEERING | 3 | 1 | 0 | 0 |  |
| TH | 124 | 11 | UTOPIA_DESTINY | 65,511 | BINARY_LEGISLATION | ARTIFICIAL_PHOTOSYNTHESIS,UNIFICATION_PHYSICS,NEURON_ENGINEERING,SPECIES_UPLIFTING | 6 | 0 | 2 | 0 |  |
| TH | 124 | 13 | NOVO_PALEONTOLOGY | 65,511 | NEURON_ENGINEERING | ARTIFICIAL_PHOTOSYNTHESIS,SPECIES_UPLIFTING,HZ_DE_EXTINCTION | 7 | 0 | 0 | 0 |  |
| TH | 124 | 17 | HOMO_SUPERIOR | 65,511 | SPECIES_UPLIFTING | NEURON_ENGINEERING | 3 | 3 | 1 | 0 |  |
| TH | 124 | 19 | QUADRUPLE_HELIX | 65,511 | SPECIES_UPLIFTING | DESIGNER_MICROBIOLOGY,HYPOTHETICAL_BIOCHEMISTRY | 6 | 0 | 0 | 0 |  |
| TH | 125 | 1 | WEIGHTLESS_FLIGHT | 67,710 | HYPERMAGNETICS | PLANETARY_TRADE | 9 | 1 | 0 | 0 |  |
| TH | 125 | 3 | MEGASTRUCTURE_ENGINEERING | 67,710 | HYPERMAGNETICS | SIMULATED_REALITY | 17 | 1 | 0 | 0 |  |
| TH | 125 | 5 | SYNERGETICS | 67,710 | HYPERMAGNETICS | SIMULATED_REALITY | 6 | 0 | 1 | 0 |  |
| TH | 125 | 7 | CYBERPUNK | 67,710 | SIMULATED_REALITY |  | 0 | 0 | 0 | 0 |  |
| TH | 125 | 9 | SMART_DUST | 67,710 | BINARY_SUBCONSCIOUSNESS |  | 7 | 1 | 0 | 0 |  |
| TH | 125 | 11 | SOCIAL_CALCULUS | 67,710 | BINARY_SUBCONSCIOUSNESS | SIMULATED_REALITY,UTOPIA_DESTINY | 4 | 0 | 0 | 0 |  |
| TH | 125 | 13 | CRYSTALPUNK | 67,710 | UTOPIA_DESTINY | HYPERMAGNETICS | 0 | 0 | 0 | 0 |  |
| TH | 125 | 15 | ARTIFICIAL_EVOLUTION | 67,710 | NOVO_PALEONTOLOGY | UTOPIA_DESTINY,QUADRUPLE_HELIX | 4 | 0 | 0 | 0 |  |
| TH | 125 | 17 | CRYONICS | 67,710 | HOMO_SUPERIOR | HYPERMAGNETICS,FROST_BEAMS | 6 | 0 | 0 | 0 |  |
| TH | 125 | 19 | BINARY_SEMIOTICS | 67,710 | HOMO_SUPERIOR | SIMULATED_REALITY | 5 | 0 | 0 | 0 |  |
| TH | 126 | 1 | ASTROGATION_CONSTELLATION | 70,029 | WEIGHTLESS_FLIGHT | KUIPER_BELT_EXPLORATION,MEGASTRUCTURE_ENGINEERING,SYNERGETICS,SOCIAL_CALCULUS | 7 | 3 | 0 | 0 |  |
| TH | 126 | 3 | ANTI_GRAVITY_FIELDS | 70,029 | WEIGHTLESS_FLIGHT | SYNERGETICS | 5 | 1 | 0 | 0 |  |
| TH | 126 | 5 | MIND_UPLOADING | 70,029 | SYNERGETICS | SOCIAL_CALCULUS,ARTIFICIAL_EVOLUTION | 3 | 1 | 1 | 0 |  |
| TH | 126 | 7 | OPTRONICS | 70,029 | SYNERGETICS | SMART_DUST | 5 | 0 | 0 | 0 |  |
| TH | 126 | 9 | EVOLVED_CONSTRUCTION | 70,029 | SMART_DUST | MEGASTRUCTURE_ENGINEERING,ARTIFICIAL_EVOLUTION | 8 | 0 | 0 | 0 |  |
| TH | 126 | 11 | HZ_PROGRAMMABLE_MATTER | 70,029 | SMART_DUST |  | 1 | 0 | 0 | 0 | R7 |
| TH | 126 | 15 | BOTANICAL_ALCHEMY | 70,029 | ARTIFICIAL_EVOLUTION | SYNERGETICS | 7 | 0 | 0 | 0 |  |
| TH | 126 | 17 | NUTRACEUTICAL_ANIMALS | 70,029 | ARTIFICIAL_EVOLUTION | CRYONICS | 5 | 0 | 0 | 0 |  |
| TH | 126 | 19 | WHOLE_BRAIN_EMULATION | 70,029 | ARTIFICIAL_EVOLUTION | SOCIAL_CALCULUS,BINARY_SEMIOTICS | 6 | 0 | 0 | 0 |  |
| TH | 127 | 1 | ORBITAL_MEGASTRUCTURES | 72,474 | ASTROGATION_CONSTELLATION | ANTI_GRAVITY_FIELDS,EVOLVED_CONSTRUCTION | 8 | 1 | 0 | 0 |  |
| TH | 127 | 3 | SHIELDING | 72,474 | ANTI_GRAVITY_FIELDS | OPTRONICS,EVOLVED_CONSTRUCTION | 7 | 1 | 0 | 0 |  |
| TH | 127 | 5 | TECHNOLOGICAL_SINGULARITY | 72,474 | MIND_UPLOADING | OPTRONICS,EVOLVED_CONSTRUCTION,WHOLE_BRAIN_EMULATION | 5 | 0 | 0 | 0 |  |
| TH | 127 | 7 | ORGANIC_CITIES | 72,474 | EVOLVED_CONSTRUCTION | BOTANICAL_ALCHEMY,NUTRACEUTICAL_ANIMALS | 7 | 0 | 0 | 0 |  |
| TH | 127 | 9 | ABYSS_COLONIZATION | 72,474 | EVOLVED_CONSTRUCTION | OPTRONICS,BOTANICAL_ALCHEMY,HZ_OCEAN_WORLDS | 19 | 1 | 0 | 0 |  |
| TH | 127 | 11 | NANOMINING | 72,474 | BOTANICAL_ALCHEMY | SMART_DUST | 12 | 0 | 0 | 0 |  |
| TH | 127 | 15 | ARTIFICIAL_LIFE | 72,474 | WHOLE_BRAIN_EMULATION | BOTANICAL_ALCHEMY,NUTRACEUTICAL_ANIMALS | 12 | 0 | 0 | 0 |  |
| TH | 127 | 17 | COMPREHENSIVE_CYBERNETICS | 72,474 | WHOLE_BRAIN_EMULATION | MIND_UPLOADING,EVOLVED_CONSTRUCTION | 5 | 1 | 0 | 0 |  |
| TH | 128 | 1 | FRICTIONLESS_FLIGHT | 75,052 | SHIELDING | ASTROGATION_CONSTELLATION | 6 | 0 | 0 | 0 |  |
| TH | 128 | 3 | ANIMAMATERIALS | 75,052 | TECHNOLOGICAL_SINGULARITY | NANOMINING,ARTIFICIAL_LIFE | 10 | 1 | 0 | 0 |  |
| TH | 128 | 5 | TRANSHUMANISM | 75,052 | TECHNOLOGICAL_SINGULARITY | ARTIFICIAL_LIFE,COMPREHENSIVE_CYBERNETICS | 6 | 1 | 0 | 0 |  |
| TH | 128 | 7 | KNOWLEDGE_MERCANTILISM | 75,052 | TECHNOLOGICAL_SINGULARITY | COMPREHENSIVE_CYBERNETICS | 8 | 0 | 1 | 0 |  |
| TH | 128 | 9 | APOCALYPTIC_PATHOGENS | 75,052 | NANOMINING | DYSTOPIA_PATHOGENS,ARTIFICIAL_LIFE,COMPREHENSIVE_CYBERNETICS | 6 | 0 | 0 | 0 |  |
| TH | 128 | 11 | GAIA_ECOLOGY | 75,052 | NANOMINING | ORGANIC_CITIES,ABYSS_COLONIZATION,ARTIFICIAL_LIFE | 8 | 0 | 0 | 0 |  |
| TH | 128 | 13 | ARTIFICIAL_NUCLEOSYNTHESIS | 75,052 | NANOMINING | TECHNOLOGICAL_SINGULARITY,ABYSS_COLONIZATION | 9 | 0 | 0 | 0 |  |
| TH | 128 | 15 | SPECULATIVE_PHYSIOLOGY | 75,052 | ARTIFICIAL_LIFE | ORGANIC_CITIES,COMPREHENSIVE_CYBERNETICS | 7 | 0 | 0 | 0 |  |
| TH | 128 | 17 | MYTHOLOGICAL_BESTIARY | 75,052 | ARTIFICIAL_LIFE | ORGANIC_CITIES,ABYSS_COLONIZATION,COMPREHENSIVE_CYBERNETICS | 9 | 0 | 0 | 0 |  |
| TH | 128 | 19 | SAPIENTROIDS | 75,052 | COMPREHENSIVE_CYBERNETICS | TECHNOLOGICAL_SINGULARITY,ARTIFICIAL_LIFE | 2 | 1 | 1 | 0 |  |
| TH | 129 | 1 | HZ_COMET_HARVESTING | 77,770 | FRICTIONLESS_FLIGHT |  | 2 | 0 | 0 | 0 | R7 |
| TH | 129 | 3 | ADVANCED_SHIELDING | 77,770 | ANIMAMATERIALS | SHIELDING,ARTIFICIAL_NUCLEOSYNTHESIS | 5 | 1 | 0 | 0 |  |
| TH | 129 | 5 | ADVANCED_WARMACHINES | 77,770 | ANIMAMATERIALS | SAPIENTROIDS | 6 | 5 | 0 | 0 |  |
| TH | 129 | 7 | PHOTONIC_SATELLITES | 77,770 | ANIMAMATERIALS | ORBITAL_MEGASTRUCTURES | 10 | 0 | 0 | 0 |  |
| TH | 129 | 9 | TERRA_COMPUTER | 77,770 | KNOWLEDGE_MERCANTILISM | GAIA_ECOLOGY,ARTIFICIAL_NUCLEOSYNTHESIS,SAPIENTROIDS | 5 | 1 | 0 | 0 |  |
| TH | 129 | 15 | HZ_CLOSED_ECOSYSTEMS | 77,770 | GAIA_ECOLOGY |  | 4 | 0 | 0 | 0 | R7 |
| TH | 129 | 17 | BINARY_PSYCHOKINESIS | 77,770 | SAPIENTROIDS | ANTI_GRAVITY_FIELDS,ANIMAMATERIALS,TRANSHUMANISM | 3 | 1 | 0 | 0 |  |
| TH | 129 | 19 | HUMAN_TRANSMUTATION | 77,770 | SAPIENTROIDS | SPECULATIVE_PHYSIOLOGY,MYTHOLOGICAL_BESTIARY | 4 | 1 | 1 | 0 |  |
| TH | 130 | 3 | HZ_BEAMED_PROPULSION | 80,635 | PHOTONIC_SATELLITES |  | 3 | 0 | 0 | 0 | R7 |
| TH | 130 | 7 | NANOMORPHICS | 80,635 | TERRA_COMPUTER | BINARY_PSYCHOKINESIS,HZ_PROGRAMMABLE_MATTER | 6 | 0 | 0 | 1 (SS_DOCKING_BAY) |  |
| TH | 130 | 13 | THERMAL_NEGATION | 80,635 | GAIA_ECOLOGY | ADVANCED_SHIELDING | 12 | 0 | 0 | 0 |  |
| TH | 131 | 1 | ASTEROID_EXTRACTION | 83,654 | HZ_COMET_HARVESTING | ORBITAL_MEGASTRUCTURES,NANOMINING | 18 | 1 | 0 | 0 |  |
| TH | 131 | 5 | PLANETARY_DEFENSES | 83,654 | ADVANCED_WARMACHINES | FRICTIONLESS_FLIGHT,PHOTONIC_SATELLITES | 9 | 1 | 0 | 1 (HZ_SPACEGUARD_SURVEY) |  |
| TH | 131 | 7 | NANOSHIELDING | 83,654 | NANOMORPHICS | ADVANCED_SHIELDING | 4 | 0 | 0 | 1 (SS_CASING) |  |
| TH | 131 | 9 | SENTIENT_EARTH | 83,654 | TERRA_COMPUTER | BINARY_PSYCHOKINESIS,HUMAN_TRANSMUTATION | 2 | 1 | 1 | 0 |  |
| TH | 131 | 13 | WEATHER_CONTROL | 83,654 | THERMAL_NEGATION | TERRA_COMPUTER | 8 | 0 | 0 | 1 (EDEN_PROJECT) |  |
| TH | 131 | 15 | SUBTERRANEAN_EXPLORATION | 83,654 | THERMAL_NEGATION |  | 9 | 0 | 0 | 0 |  |
| TH | 132 | 7 | NANO_DISASSEMBLY | 86,834 | NANOSHIELDING | SENTIENT_EARTH | 6 | 1 | 0 | 0 |  |
| TH | 132 | 9 | MOLECULAR_SCANNING | 86,834 | SENTIENT_EARTH | PHOTONIC_SATELLITES,NANOMORPHICS | 6 | 1 | 0 | 1 (SS_COCKPIT) |  |
| TH | 133 | 3 | SOLAR_ORDNANCE | 90,183 | PLANETARY_DEFENSES | NANOSHIELDING,HZ_BEAMED_PROPULSION | 7 | 0 | 0 | 1 (SS_THRUSTERS) |  |
| TH | 133 | 5 | LUNAR_MEGASTRUCTURES | 90,183 | PLANETARY_DEFENSES |  | 8 | 0 | 0 | 0 |  |
| TH | 133 | 7 | HZ_SELF_REPLICATING_MACHINES | 90,183 | NANO_DISASSEMBLY |  | 2 | 0 | 0 | 0 | R7 |
| TH | 134 | 3 | NUCLEAR_PULSE_PROPULSION | 93,709 | SOLAR_ORDNANCE | ASTEROID_EXTRACTION | 10 | 0 | 0 | 1 (SS_ENGINE) |  |
| TH | 134 | 5 | PLANETARY_MEGASTRUCTURES | 93,709 | LUNAR_MEGASTRUCTURES | HZ_SELF_REPLICATING_MACHINES | 7 | 0 | 0 | 0 |  |
| TH | 134 | 7 | NANOTROIDS | 93,709 | HZ_SELF_REPLICATING_MACHINES | WEATHER_CONTROL | 6 | 2 | 0 | 1 (SS_STASIS_CHAMBER) |  |
| TH | 134 | 13 | EXTRATERRESTRIAL_AGRICULTURE | 93,709 | MOLECULAR_SCANNING | APOCALYPTIC_PATHOGENS,WEATHER_CONTROL,HZ_CLOSED_ECOSYSTEMS | 9 | 0 | 0 | 1 (SS_LIFE_SUPPORT) |  |
| ST | 135 | 9 | GALACTIC_LIFESTYLE | 122,420 | NUCLEAR_PULSE_PROPULSION,NANOTROIDS | PLANETARY_MEGASTRUCTURES,EXTRATERRESTRIAL_AGRICULTURE | 9 | 0 | 0 | 0 |  |
| ST | 136 | 1 | ANTIMATTER_PRODUCTION | 126,324 | GALACTIC_LIFESTYLE | NUCLEAR_PULSE_PROPULSION | 5 | 0 | 0 | 0 |  |
| ST | 136 | 3 | HZ_LAUNCH_LOOPS | 126,324 | GALACTIC_LIFESTYLE |  | 3 | 0 | 0 | 0 | R7 |
| ST | 136 | 5 | COLONY_ARCOLOGY | 126,324 | GALACTIC_LIFESTYLE |  | 10 | 1 | 1 | 0 |  |
| ST | 136 | 11 | PARATERRAFORMING | 126,324 | GALACTIC_LIFESTYLE | NANOTROIDS | 13 | 0 | 0 | 0 |  |
| ST | 136 | 15 | ASTROECOLOGY | 126,324 | GALACTIC_LIFESTYLE | SUBTERRANEAN_EXPLORATION | 8 | 0 | 0 | 0 |  |
| ST | 136 | 17 | GEOSCULPTING | 126,324 | GALACTIC_LIFESTYLE | SUBTERRANEAN_EXPLORATION,NANOTROIDS | 7 | 0 | 0 | 0 |  |
| ST | 137 | 3 | HZ_STATITES | 130,429 | HZ_LAUNCH_LOOPS | HZ_BEAMED_PROPULSION | 3 | 0 | 0 | 0 | R7 |
| ST | 137 | 5 | LAUNCH_ARCOLOGY | 130,429 | COLONY_ARCOLOGY | HZ_LAUNCH_LOOPS | 4 | 0 | 0 | 0 |  |
| ST | 137 | 7 | SPACEPUNK | 130,429 | GALACTIC_LIFESTYLE | ANTIMATTER_PRODUCTION | 0 | 0 | 0 | 0 |  |
| ST | 137 | 13 | PLANETARY_TERRAFORMING | 130,429 | ASTROECOLOGY | PARATERRAFORMING,GEOSCULPTING | 9 | 0 | 0 | 0 |  |
| ST | 138 | 3 | ATOMIC_SCALE_ENGINEERING | 134,744 | LAUNCH_ARCOLOGY | ANTIMATTER_PRODUCTION,PLANETARY_TERRAFORMING | 13 | 0 | 0 | 0 |  |
| ST | 138 | 9 | FUSION_SPACECRAFT | 134,744 | LAUNCH_ARCOLOGY |  | 13 | 3 | 0 | 0 |  |
| ST | 138 | 13 | HZ_PLANETARY_SUNSHADES | 134,744 | PLANETARY_TERRAFORMING |  | 2 | 0 | 0 | 0 | R7 |
| ST | 138 | 15 | CLOSED_ECONOMIES | 134,744 | PLANETARY_TERRAFORMING | LAUNCH_ARCOLOGY | 7 | 0 | 1 | 0 |  |
| ST | 139 | 5 | COLONY_GOVERNANCE | 139,278 | FUSION_SPACECRAFT | CLOSED_ECONOMIES | 9 | 1 | 1 | 0 |  |
| ST | 139 | 7 | CULTURAL_EVOLUTION | 139,278 | FUSION_SPACECRAFT | PLANETARY_TERRAFORMING | 13 | 0 | 1 | 0 |  |
| ST | 139 | 9 | HZ_GENERATION_SHIPS | 139,278 | FUSION_SPACECRAFT |  | 4 | 2 | 0 | 0 | R7 |
| ST | 139 | 11 | LUNAR_TERRAFORMING | 139,278 | CLOSED_ECONOMIES | HZ_PLANETARY_SUNSHADES | 14 | 0 | 0 | 0 |  |
| ST | 139 | 13 | PRECISION_SOCIAL_ENGINEERING | 139,278 | CLOSED_ECONOMIES | ATOMIC_SCALE_ENGINEERING | 10 | 0 | 1 | 0 |  |
| ST | 140 | 1 | NANOMORPHIC_TROIDS | 144,040 | ATOMIC_SCALE_ENGINEERING |  | 5 | 1 | 1 | 0 |  |
| ST | 140 | 3 | ATOMIZATION_FIELD | 144,040 | ATOMIC_SCALE_ENGINEERING |  | 5 | 0 | 1 | 0 |  |
| ST | 140 | 11 | COSMIC_PERSPECTIVE | 144,040 | LUNAR_TERRAFORMING | CULTURAL_EVOLUTION | 18 | 1 | 1 | 0 |  |
| ST | 141 | 3 | MOLECULAR_ASSEMBLY | 149,039 | ATOMIZATION_FIELD | NANOMORPHIC_TROIDS | 8 | 0 | 2 | 0 |  |
| ST | 141 | 5 | TELEPORTATION | 149,039 | ATOMIZATION_FIELD |  | 4 | 0 | 1 | 0 |  |
| ST | 141 | 7 | WEAPONIZED_DISINTEGRATION | 149,039 | ATOMIZATION_FIELD |  | 7 | 0 | 0 | 0 |  |
| ST | 141 | 13 | DATA_ARCHIVAL | 149,039 | PRECISION_SOCIAL_ENGINEERING | COSMIC_PERSPECTIVE | 7 | 0 | 2 | 0 |  |
| ST | 141 | 15 | HZ_GRAVITATIONAL_LENSING | 149,039 | COSMIC_PERSPECTIVE |  | 2 | 0 | 0 | 0 | R7 |
| ST | 142 | 11 | PLANET_CRACKING | 154,284 | COSMIC_PERSPECTIVE | NANOMORPHIC_TROIDS,WEAPONIZED_DISINTEGRATION | 15 | 0 | 0 | 0 |  |
| ST | 142 | 13 | PLANET_SCOUTING | 154,284 | COSMIC_PERSPECTIVE | TELEPORTATION,HZ_GENERATION_SHIPS,HZ_GRAVITATIONAL_LENSING | 12 | 1 | 0 | 0 |  |
| ST | 142 | 15 | ADAPTIVE_RADIATION | 154,284 | DATA_ARCHIVAL |  | 7 | 0 | 1 | 0 |  |
| ST | 143 | 1 | GERONTOCRACY | 159,944 | WEAPONIZED_DISINTEGRATION | ADAPTIVE_RADIATION | 5 | 0 | 1 | 0 |  |
| ST | 143 | 3 | ADAPTIVE_ARCHITECTURE | 159,944 | WEAPONIZED_DISINTEGRATION | MOLECULAR_ASSEMBLY,PLANET_CRACKING,PLANET_SCOUTING | 10 | 0 | 0 | 0 |  |
| ST | 143 | 9 | ACNP_PROPULSION | 159,944 | DATA_ARCHIVAL | ADAPTIVE_RADIATION | 6 | 3 | 0 | 0 |  |
| ST | 143 | 13 | GRAVITY_CONTROL | 159,944 | PLANET_CRACKING | TELEPORTATION | 9 | 0 | 0 | 0 |  |
| ST | 143 | 15 | POSTHUMANISM | 159,944 | ADAPTIVE_RADIATION |  | 16 | 0 | 1 | 0 |  |
| ST | 144 | 1 | STAR_LIFTING | 166,029 | ADAPTIVE_ARCHITECTURE | HZ_STATITES | 8 | 0 | 1 | 0 |  |
| ST | 144 | 3 | ANTIMATTER_ROCKETS | 166,029 | PLANET_CRACKING | ACNP_PROPULSION | 7 | 2 | 0 | 0 |  |
| ST | 144 | 5 | PLANET_SCANNING | 166,029 | PLANET_CRACKING | PLANET_SCOUTING | 8 | 0 | 1 | 0 |  |
| ST | 144 | 7 | ECOSYNTHESIS | 166,029 | ACNP_PROPULSION | GERONTOCRACY,POSTHUMANISM | 9 | 2 | 1 | 0 |  |
| ST | 144 | 9 | PLANET_ENGINEERING | 166,029 | GRAVITY_CONTROL | ADAPTIVE_ARCHITECTURE | 10 | 0 | 0 | 0 |  |
| ST | 144 | 13 | WEAPONIZED_GRAVITY_FIELDS | 166,029 | GRAVITY_CONTROL |  | 5 | 0 | 0 | 0 |  |
| ST | 144 | 15 | ASTROANTHROPOLOGY | 166,029 | POSTHUMANISM |  | 6 | 0 | 1 | 0 |  |
| ST | 145 | 1 | WEAPONIZED_ANTIMATTER | 172,549 | ANTIMATTER_ROCKETS |  | 4 | 1 | 1 | 0 |  |
| ST | 145 | 5 | JOVIAN_TERRAFORMING | 172,549 | ECOSYNTHESIS | GRAVITY_CONTROL | 9 | 0 | 0 | 0 |  |
| ST | 145 | 7 | ARTIFICIAL_PLANETS | 172,549 | PLANET_ENGINEERING | STAR_LIFTING,PLANET_SCANNING | 11 | 0 | 1 | 0 |  |
| ST | 145 | 9 | ORBITAL_ENGINEERING | 172,549 | PLANET_ENGINEERING | ANTIMATTER_ROCKETS | 10 | 0 | 1 | 0 |  |
| ST | 145 | 11 | SINGULARITY_STABILIZATION | 172,549 | PLANET_ENGINEERING | ANTIMATTER_ROCKETS,WEAPONIZED_GRAVITY_FIELDS | 16 | 0 | 1 | 0 |  |
| ST | 145 | 15 | ASTROENGINEERING | 172,549 | PLANET_ENGINEERING | STAR_LIFTING | 9 | 2 | 1 | 0 |  |
| ST | 146 | 1 | PICOTECHNOLOGY | 179,514 | WEAPONIZED_ANTIMATTER | ARTIFICIAL_PLANETS | 13 | 0 | 0 | 0 |  |
| ST | 146 | 3 | ARTIFICIAL_STARS | 179,514 | ARTIFICIAL_PLANETS | ASTROENGINEERING | 28 | 2 | 1 | 0 |  |
| ST | 146 | 9 | MEGASTRONG_ALLOYS | 179,514 | SINGULARITY_STABILIZATION | WEAPONIZED_ANTIMATTER | 10 | 0 | 0 | 0 |  |
| ST | 146 | 17 | STELLAR_COMPUTING | 179,514 | ASTROENGINEERING | JOVIAN_TERRAFORMING | 16 | 0 | 2 | 0 |  |
| ST | 147 | 3 | STELLAR_ENGINE | 186,934 | ARTIFICIAL_STARS | ORBITAL_ENGINEERING,PICOTECHNOLOGY | 11 | 1 | 1 | 0 |  |
| ST | 147 | 9 | PHASING | 186,934 | SINGULARITY_STABILIZATION |  | 13 | 1 | 1 | 0 |  |
| ST | 149 | 9 | KARDASHEV_ASCENSION | 6,000,000 | STELLAR_ENGINE | STAR_LIFTING,STELLAR_COMPUTING,ASTROENGINEERING | 32 | 3 | 1 | 0 |  |
