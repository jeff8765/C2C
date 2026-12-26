# Batch YE - eight espionage missions (round 8 "Crescendo")

Author `r8-ys`, 2026-11-14. Guide section 9.2; facts `content\r8\ENGINE_FACTS_R8_SOCIETY.md` sections 5 and 9.5.
`DLL` = `HZ\engine\c2c\Sources`. Every engine statement below was read in the file / function named.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_YE_CIV4EspionageMissionInfo.xml` | 8 `EspionageMissionInfo` entries; root `Civ4EspionageMissionInfo` (singular "Info", as the core file; `CvXMLLoadUtilitySet.cpp` 1048); the module name cut at its last `_civ4` gives `civ4espionagemissioninfo.xml` (`CvXMLLoadUtilitySetMod.cpp` 296-318) |
| `XML\GameText\Modules\Horizons\Horizons_YE_CIV4GameText.xml` | 8 names `TXT_KEY_ESPIONAGE_HZ_<NAME>` - the only text the game shows for a mission (see "What the player sees") |
| `_work\gen_ye.py` | the ONE table (+ `--table` prints the table below); writes XML, GameText, art |
| `_work\verify_ye.py` | checker of the rules below |
| `art_YE.tsv` | header only: a mission has no button of its own - the spy popup draws the interface art `ESPIONAGE_BUTTON` for every mission (`CvDLLButtonPopup.cpp` 1775, 1783), the Espionage Advisor lists text only (`CvEspionageAdvisor.py` 433) |

## What was made

| Type | name | technology | option | effects | priced by |
|---|---|---|---|---|---|
| `ESPIONAGEMISSION_HZ_SOW_DISSENSION` | Sow Dissension | `TECH_HZ_SPYCRAFT` (Cla) | - | 4 turns of espionage unhappiness + 1 turn of disorder; iCost 700; difficulty +30 | unhappiness branch |
| `ESPIONAGEMISSION_HZ_READ_DISPATCHES` | Read Their Dispatches | `TECH_HZ_CRYPTANALYSIS` (Med) | - | counterespionage 20 turns at 150 percent; iCost 150; difficulty -100 | counterespionage branch |
| `ESPIONAGEMISSION_HZ_AGENTS_PROVOCATEURS` | Hire Agents Provocateurs | `TECH_HZ_MODERN_POLICING` (Ind) | - | 3 turns of unhappiness + 2 turns of disorder; iCost 1200; difficulty +45 | unhappiness branch |
| `ESPIONAGEMISSION_HZ_RAID_DESIGN_BUREAU` | Raid the Design Bureau | `TECH_HZ_SECRET_SERVICES` (Ind) | - | steal a chosen technology + wipe the city's production in hand; two-phase; iCost 250 + 175 percent of the technology; difficulty +50 | steal-technology branch |
| `ESPIONAGEMISSION_HZ_BLACK_PROPAGANDA` | Broadcast Black Propaganda | `TECH_HZ_SIGNALS_INTELLIGENCE` (Ato) | Advanced Espionage | 6 turns of unhappiness + war weariness 100 (target must be at war); iCost 2000; difficulty +60 | unhappiness branch |
| `ESPIONAGEMISSION_HZ_CYBERATTACK` | Launch a Cyberattack | `TECH_CYBERWARFARE` (live, Inf) | Advanced Espionage | wipe production + power cut for 6 turns (target city must have power); iCost 1000 + 500 percent of the production in hand; difficulty +70 | destroy-production branch |
| `ESPIONAGEMISSION_HZ_BLIND_SATELLITES` | Blind Their Satellites | `TECH_HZ_SPACE_DOMAIN_AWARENESS` (Inf) | - | counterespionage 10 turns at 300 percent; iCost 500; difficulty -100 | counterespionage branch |
| `ESPIONAGEMISSION_HZ_QUANTUM_SAFE` | Harden Our Ciphers | `TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY` (Nan) | - | counterespionage 40 turns at 250 percent; iCost 900; difficulty -100 | counterespionage branch |

All seven Shadow technologies carry one mission (Types from `TECH_DRAFT_R8.tsv`, thread CH - final per the brief; the
plan file has no round-8 rows yet); the eighth sits on the live `TECH_CYBERWARFARE`. Costs are in the live `iCost`
range 30..45000 (live: 30 Can See Demographics .. 45000 Bribe City). Live comparisons: Support City Revolt 650 (1 turn
of disorder), Foment Unhappiness 120 (8), Perform Counterespionage 100 (10 turns, 200 percent), Stage Anti-War Rally
3000 (war weariness 150 + 1 turn of disorder), Disable Power Grid 750, Sabotage Production 0 + 600 percent of
progress, Steal Technology 0 + 150 percent of the technology. Turn counts scale with game speed in the engine.

## How a mission works - and the safety rule this batch follows (READ)

* **Effects** (`CvPlayer::doEspionageMission` 16450-16914): independent `if`s - every non-zero effect field of a
  mission happens.
* **Price** (`CvPlayer::getEspionageMissionBaseCost` 15931-16315): ONE `else if` chain - only the first non-zero field
  in the order steal treasury, steal technology, switch civic, switch religion, destroy unit, destroy project,
  destroy production, bribe unit, destroy building, buy city, insert culture, destroy improvement, poison water,
  unhappiness, revolt, counterespionage, anarchy, sabotage research, remove religion / corporation prices the
  mission; and each branch also carries the only GUARD against repeating it (unhappiness: not while the city is
  still unhappy from espionage, 16193; revolt: not while the city is in disorder, 16204; counterespionage: not while
  one runs against that team, 16211; sabotage research: only while the target researches something, 16226-16228).
  Then `getEspionageMissionCostModifier` (16318-16447) scales by city size, distance, points, embassy etc.
* So a recombined mission is only safe if its pricing branch also bounds every other effect it carries. Four
  combinations I first drafted fail that test and were dropped (the self-test in `verify_ye.py`'s rules catches each):
  1. counterespionage under the unhappiness branch - the team-wide modifier is ADDED per use
     (`CvTeam::changeCounterespionageModAgainstTeam` 6319-6324; reset only when the turns run out, 1058-1066) and
     the unhappiness guard is per city, so one spy per city would stack it without limit;
  2. unhappiness under the steal-treasury branch - priced by the gold taken, so against an empty treasury it would
     be a cheap, stackable unhappiness bomb;
  3. disorder under the destroy-production branch - no guard, disorder turns would stack;
  4. **sabotage research outside its own branch - a crash risk**: the effect calls
     `setResearchProgress(getCurrentResearch(), ...)` and `GC.getTechInfo(getCurrentResearch())` (16647-16655)
     without the `NO_TECH` check its own branch makes (16226) - a target that researches nothing would index -1.
* What remains safe and is used: stacking counters (unhappiness, disorder, war weariness) only under the
  unhappiness branch with disorder SHORTER than the unhappiness (so the unhappiness guard outlasts it), or behind the
  power guard of `bDisablePower` (`canDoEspionageMission` 15886-15901 needs `CvCity::isPower`, which is false while
  the power is cut, CvCity.cpp 10120-10123); destroy production only under its own branch or under steal
  technology (at 175 percent of a technology it is never cheap); counterespionage only under its own branch.
* Two-phase: the target popup takes the FIRST of building / unit / project / technology / civic / religion /
  remove fields (`CvDLLButtonPopup.cpp` 1825-1951); Raid the Design Bureau has only the technology field, its
  production effect needs no choice.
* The effects shown to the player: the cost hover of the spy popup (`WIDGET_HELP_ESPIONAGE_COST`,
  `CvGameTextMgr::setEspionageCostHelp` 33680-33900) lists EVERY effect of the mission with its own live line, so a
  combined mission explains itself (e.g. "unhappiness in X for 4 turns" + "X will revolt for 1 turn").

## What the player sees

Only the name (`Description`): `CvEspionageMissionInfo` reads Civilopedia / Help through `CvInfoBase` but no DLL code,
popup, advisor or Pedia page shows them (grep of `Sources` and `Assets\Python`: `getHelp` / `getCivilopedia` are never
called for missions; `Forgetful.py` is a debug list). So no Pedia texts were written; the history behind each name is
below for the round's guide pages (KY) if they want it.

## Advanced Espionage

Live effects used only behind `GAMEOPTION_ADVANCED_ESPIONAGE` (nuke, power, revolution, anarchy, war weariness, buy
city, sabotage research, remove religion / corporation) keep that gate here: Black Propaganda and Cyberattack carry
`PrereqGameOption` (checked in `canDoEspionageMission` 15874). The other six use base effects only and work in every
game. Whether the player's game has the option is the facts file's open test T2.

## Passive missions - none, on purpose

`CvEspionageAdvisor.py` 117-127 stores ONE mission index per passive kind (investigate, demographics, research,
visibility) - a later passive mission of the same kind replaces the live one in the advisor's tables. All eight
missions are active (`bIsPassive` 0).

## The AI (READ, `CvPlayerAI.cpp`)

`AI_bestPlotEspionage` 15549-15897 looks at a mission only if it has a trigger field; `AI_espionageVal` 15901-16319
sums the value of each effect.
* Sow Dissension, Agents Provocateurs: triggered by the disorder field, only at war (15773-15791); valued for the
  unhappiness (16164-16179; disorder itself has no AI value).
* Raid the Design Bureau: triggered by steal technology (15872-15891); the technology counts only if the price is
  below 4/3 of what the AI still has to research (16183) - at 175 percent it rarely is, so the AI uses it for the
  production it destroys (15977-16005, counted only when the AI is "malicious" towards the target, 15920).
* Black Propaganda: triggered by war weariness (15630); valued for war weariness + unhappiness - the AI will prefer it
  to the live Anti-War Rally (which it values for war weariness only).
* Cyberattack: triggered by the power cut (15630); valued for power + production - preferred to Disable Power Grid.
* Read Their Dispatches, Blind Their Satellites, Harden Our Ciphers: the AI's counterespionage value does not depend
  on turns or modifier (16068-16088), so it ties with the live mission and the live one (lower index) wins - the AI
  keeps using Perform Counterespionage; these three are for human players. (Said plainly: AI-unused content.)

## Old saves

Missions are not saved by index in any class remap (facts file 5.2, GUESS); module entries are appended after the 29
core ones, so no live index moves. A spy has no mission state across turns in the code read.

## Validation

* `python HZ\tools\hz_validate.py HZ\staging\YE`: **ERRORS 0, WARNINGS 9** - all nine are the tool not knowing the
  EspionageMissionInfo kind ("file name does not match any known kind" - wrong, see Files - and eight "text key is
  not referenced by any staged info file"). It also does not check the TECH_HZ_* prerequisites (round-8 plan
  technologies; `verify_ye.py` checks them against the draft).
* `python HZ\staging\YE\_work\verify_ye.py`: **0 errors, 0 warnings** (12 INFO lines list each magnitude that differs
  from the live value - deliberate, that is the recombination). It checks: root; 8 entries; Types new and prefixed;
  every tag used by a live mission and the tag order equal to one of the live entries' orders (33-tag base shape, or
  the 38-tag advanced shape); names present, ASCII, no clash with `names_existing_r8.tsv`; not passive; targets a
  city; iCost in the live range, magnitudes at most 4x the live maximum; TechPrereq a CH technology of the draft or
  an enabled live one; advanced-only effects behind Advanced Espionage; the safety rule above (pricing branch per
  `gen_ye.COST_ORDER`, counterespionage / sabotage research / destroy production / insert culture only under their
  allowed branches, stacking counters only under a guarded branch or the power guard, disorder shorter than
  unhappiness, at most one scaling effect, at most one target-choice field and `bIsTwoPhases` exactly then); an AI
  trigger present (warning). A scratch self-test fed it the four rejected designs plus a passive and a missing
  two-phase flag: every one raised an error.

## Open / for the coordinator

* Game test T7 of the facts file: the eight names in the spy popup and the Espionage Advisor's city list, the cost
  hover listing both effects, one Cyberattack against a powered city.
* If the coordinator wants missions the AI also uses defensively, a counterespionage variant would need a different
  AI value - not possible in XML. Coordinator, 2026-11-14: the three defensive missions may stay human-only.
* Review `r8-rev-society` (`content\r8\review\REVIEW_YE.md`): ACCEPTED, no fixes. Note kept here: unhappiness turns
  scale with the spy's `getExtraEnemyHeal`, disorder turns with `getExtraNeutralHeal` (`doEspionageMission`
  16582, 16594). Agents Provocateurs (3 against 2) and Sow Dissension (4 against 1) stay guarded only while no spy
  promotion gives more neutral than enemy heal. None does today; recheck if a round adds spy heal promotions.

## Sources (background of the names; nothing of it is shown in the game)

* Arthashastra - a state network of secret agents (tech draft row TECH_HZ_SPYCRAFT); Book 2, chapter 8 lists forty
  ways officials embezzle revenue - IDSA issue brief "Corruption in Administration: Evaluating the Kautilyan
  Antecedents", https://idsa.in/publisher/issuebrief/corruption-in-administration-evaluating-the-kautilyan-antecedents
  (the forty ways were the background of a dropped design).
* Babington Plot, 1586: Thomas Phelippes deciphered the letters for Francis Walsingham; Mary, Queen of Scots executed
  8 February 1587 - https://en.wikipedia.org/wiki/Babington_Plot.
* Agent provocateur: French term "inciting agent"; scaled up in France by Eugene Francois Vidocq in the early 19th
  century; Yevno Azef among the Okhrana's provocateurs - https://en.wikipedia.org/wiki/Agent_provocateur.
* Special Operations Executive formed 22 July 1940 (sabotage, aid to resistance movements) -
  https://en.wikipedia.org/wiki/Special_Operations_Executive (background of the dropped "Arm the Resistance").
* Gustav Siegfried Eins: British black propaganda station of the Political Warfare Executive, conceived by Sefton
  Delmer, first broadcast 23 May 1941, last in late October 1943; posed as an illegal station inside Germany -
  https://en.wikipedia.org/wiki/Gustav_Siegfried_Eins.
* Ukrainian power grid attack, 23 December 2015, about 230,000 people without power for 1 to 6 hours, "the first
  publicly acknowledged successful cyberattack on a power grid" -
  https://en.wikipedia.org/wiki/2015_Ukraine_power_grid_hack.
* "Harvest now, decrypt later" and the move to post-quantum cryptography -
  https://en.wikipedia.org/wiki/Harvest_now,_decrypt_later; NIST approved FIPS 203, 204 and 205 on 13 August 2024 -
  https://www.nist.gov/news-events/news/2024/08/announcing-approval-three-federal-information-processing-standards-fips.
