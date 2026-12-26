# AI audit of Horizons: what the computer players can and cannot use

Audit only. Nothing in the game was changed, and no game was run. Every fix below is a proposal.

Engine audited: the live `rebuilt19b`, whose source is `C:\Users\jeffr\HorizonsStore\engine\c2cbuild19b\Sources`. Copies of the files read are in `_work\src\live_*`. The base is the tag v44.BETA.8419 plus the performance patches (`HorizonsDev\engine\c2c\Sources`, copies in `_work\src\base_*`). Line numbers without a file name are live `CvCityAI.cpp`. "City" means live `CvCity.cpp` and "PAI" means live `CvPlayerAI.cpp`.

Deliverables:
- `ai_tag_coverage.tsv`: 226 building tags plus 5 mechanism rows. Written by `_work\classify_tags.py`.
- `mechanics_inventory.tsv`: 51 mechanics.
- This report.

Every number here comes from a script in `_work\`; the list is at the end.

## 1. Headline numbers

| | number | source |
|---|---|---|
| Building tags in use with an effect (art and text skipped) | 226: 107 SCORED, 22 PARTIAL, 31 IGNORED, 66 CONDITIONAL (gates and conditional values) | `ai_tag_coverage.tsv` (`_work\summarize.py`) |
| Tags that can make a building score in the dominant production call (line 1649) | **11 of 226**: yield changes and modifiers (production part, tech-scaled ones included), free specialist, power | column `in_1649` |
| Tags that count in that call only as a tie-break, once the production value is above 0 | 119 | same |
| Choosable buildings with a production-yield effect: Horizons | 23.4% | `_work\visibility_summary.tsv` |
| Same: FutureBuildings | 23.2% | same |
| Same: core | 20.8% | same |
| Same: Horizons World Wonders | 17.7% | same |
| Same: Horizons national/limited wonders | 9.9% | same |
| Median flat production per 1,000 `iCost`, regular buildings: core | 7.65 | `_work\prod_per_cost.tsv` |
| Same: FutureBuildings | 3.70 | same |
| Same: Horizons | **2.03** | same |
| Same: Horizons World Wonders | 1.19 | same |
| Horizons buildings that are markers or event-only (`iCost` ≤ 0 or `bAutoBuild`), so never in the AI's build choice | 274 of 3,099 | `visibility_summary.tsv` |
| Mechanics inventoried (rounds 1-16) | 51 | `mechanics_inventory.tsv` |
| Inventory by AI status | AI-USES 12, AI-NEUTRAL 5, AI-SCRIPTED-STANDIN 6, AI-PARTIAL 19, AI-BLIND 9 | same |
| HIGH-impact mechanics the AI cannot use or uses only partly | 12 (6 AI-BLIND, 6 AI-PARTIAL) | same |

The main finding is about value per hammer, not visibility. Horizons buildings have production-yield effects about as often as core buildings (23% against 21%). Their production per hammer, however, is about a quarter of core's (2.03 against 7.65 per 1,000 `iCost`). The production call ranks buildings by value × 100 / (turns + 3) (line 4399), so they lose.

This matches the bench's own measure (`content\r14\BENCH_R14.md` T10f). In the deciding call, value per 1,000 hammers was core 156, pack 32 and round 14 26. AI uptake was 0.8% for round 14 against 4.3% for installed buildings.

Two caveats:
- The balance agent owns the prices.
- The cost modifiers (`iCostComplexityModifier` and the others, on most Horizons buildings) are not in this per-hammer figure.

## 2. How a computer city chooses a building (live engine)

**The order of calls.** `AI_chooseProduction` tries one focused call after another and takes the first success.
- The r16 rivals' early settler and escort come first (1525-1645).
- Then **`AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2)` at 1649**, "really easy production trumps everything".
- Then happiness (1659, 1738), gold in financial trouble (1808), health (2001), research, production and food (2045), culture (2059), food (2174, 2396) and production (2188).
- World wonders come at 2365 (only with three or fewer cities), 2596 and the opportunistic call at 3378.
- The economy flags are used at 2628, 2683, 3447 and 3457. Projects come at 2434 and 3578. The general call (flags 0, which means CONSIDER_ANY) is at 3587, almost at the end.
- In anarchy nothing is chosen.

**The value cache.**
- Calls go through `AI_buildingValueThreshold` (4674), which fills a cache by `CalculateAllBuildingValues` (12972-14463), after the filter `buildingMayHaveAnyValue` (12645-12952).
- Each effect is added to one focus bucket, which is the threshold set, and usually also to a no-threshold ANY bucket.
- `GetValue` (4553-4618) then works out the score:
  - pass1 = the sum of the flagged buckets, set to 0 if it is below the call's threshold;
  - pass2 = the ANY bucket, added only when pass1 > 0, or when the call is the general one.
  - The result is pass1 × 2 + pass2.

**Consequences:**
- A building with no **production** value scores 0 in call 1649, whatever else it does. Bench T10/T12 found that 97% of value lines and every observed choice came from that call.
- A building with even +1 production (value 8, against threshold 2) brings in its whole ANY value: commerce, happiness, health, properties, great people and so on. A small production yield is therefore the ticket to the dominant call.
- `iAIWeight` goes to ANY only (14456-14460). It never opens a focus call by itself.
- Leader **flavour is not part of the building choice.** It is added only in `AI_buildingValue` (4643-4672), not in `AI_buildingValueThreshold`. 2,792 Horizons buildings carry `Flavors`.

**Limited wonders:**
- They are considered only in calls with flags 0, WONDEROK or WORLDWONDER (4221-4234).
- In a WORLDWONDER call, pass1 is a flat +10, and only in a city of production rank ≤ 3 (13258-13261). Every other city scores 0.
- National wonders get 0 in WORLDWONDER calls, because index 14 holds world wonders only.
- Their yields and commerce are negated outside the top 3 + limit ranks (15752, 15774, 15839).
- The random wonder bonus applies only in the top production ranks (4363-4377).

**What changed in the functions under audit since the base** (`_work\src\diff_CvCityAI.cpp.txt`, 26 hunks; `_work\difflive.py`):

| patch | live lines | what |
|---|---|---|
| r16 R1-R4 rivals (`content\r13\engine\apply_patches16rivals.py`) | 782-800, 1525-1645 | early settler and escort for AI seats with 1-3 cities, before line 1649 |
| r15 P1 (`content\r12\engine\apply_patches15perf.py`) | 4306-4307, 13120-13121 | `hzGetDependents`: same "enables" result, faster |
| Horizons performance patch 2026-11 | 13124 | `find()` instead of a scan |
| r15 P7 (`apply_patches15perf.py`) | 15786-15793 | production boost capped at 100, computed in 64 bits (the old boost overflowed at about 280×) |
| r18 A1/A2 (`engine\apply_patches18global.py`, `content\r14\ENGINE_R18.md`) | 14474-14499 | `GlobalBuildingExtraCommerces` and the owner's per-building commerce are now valued |
| rebuilt8 Strata AI, r15 A1 map works | 7345-10996, 12016-12062 | worker and improvement AI, not building choice |
| rebuilt19b (G1 V1 L1 G2) | none in CvCityAI | map and sun-room fixes only (`engine\dll\rebuilt19b\RECIPE.txt`) |

## 3. HIGH-impact mechanics the AI cannot use (or uses only partly)

From `mechanics_inventory.tsv`, impact HIGH:

| mechanic | status | why |
|---|---|---|
| Swarm Keystone and Dyson Swarm victory (round 16) | AI-BLIND | The Keystone goes only to the leading **human** builder, and AIs are capped at 15% of the places. An AI cannot win the Dyson victory on a map with a Sun (ROUND16_GUIDE.md 236-241, 288). |
| Mass Quarries, Collector Cohorts (round 16) | AI-BLIND | The AI does not quarry, so it never holds mass and never trains a Cohort (ROUND16_GUIDE.md 322-323; `review_SW.md` 45). Only the Python gold purchase stands in. |
| Space megacities and all space-city buildings (rounds 3, 9, 15, 16) | AI-BLIND | The AI never trains space settlers or other action units (worldwright findings; `ENGINE_SWARM.md` 128). Space-only buildings are never in reach. |
| Garden destiny: Greening of Mars, living worlds | AI-BLIND | The AI never terraforms and never settles Mars. |
| Property-control building branch | AI-BLIND | The cache cannot score PROPERTY (bit 18) or INVESTIGATION (bit 19), because the `GetValue` loop stops at bit 17 (4567, constant 18 at line 60). The calls at 15154 and 15575 get 0. |
| Building property effects (1,704 Horizons buildings) | AI-PARTIAL | Education and tourism score about 1 for any source size (`_work\property_ai_value.tsv`). Values go to EXPERIENCE plus ANY (13570-13577). The civic AI has no property term (PAI 13170-14300). |
| Ordinary pack buildings | AI-PARTIAL | Low value per hammer in the production-only first call (section 1). |
| World and national wonders | AI-PARTIAL | Limited-wonder path (section 2). Bench: 0 of 48 round-14 wonders built and no capstone. |
| Thread capstones and Ages of Glory | AI-PARTIAL | Limited, gated on N buildings in the empire, and no AI plan to reach N. |
| Destinies: built stations and finales | AI-PARTIAL | National and world wonders (as above). |
| Round 14 as a whole | AI-PARTIAL | Bench T6: 0.8% against 4.3% uptake. |
| Rivals that stay at one city (round 13) | AI-USES, but 4 seats still stuck | Every finding above matters only for AIs that grow (ROUND13_GUIDE.md 73-76). |

## 4. Building-tag blind spots that matter most

Ranked by Horizons + FutureBuildings use (`_work\summarize.py`). "Tie-break" means the effect counts in call 1649 only once the building already has production value.

For grouped rows, the counts are summed tag uses, not distinct buildings.

| # | tag | Horizons / FB / core | treatment | lines |
|---|---|---|---|---|
| 1 | `PropertyManipulators` | 1,704 / 66 / 1,901 | PARTIAL: CONSTANT sources only (all building sources are CONSTANT). Education and tourism are about 1; crime, disease and flammability are scored. Value goes to EXPERIENCE plus ANY, never a focus pass1 in the economy flags. | 14870-14991, 13570-13577 |
| 2 | `iGreatPeopleRateChange` and `GreatPeopleUnitType` | 1,019 / 9 / 488 | PARTIAL: ANY only; unit type is a flat +1 | 14068-14073 |
| 3 | `SpecialistCounts` | 604 / 30 / 509 | PARTIAL: SPECIALIST bucket, which is not in the economy flags (996-1031) | 13811-13863 |
| 4 | `iMaintenanceModifier` and its family (global, area, distance, cities count) | 116+8 / 26 / 128 | IGNORED: passes the MAINTENANCE filter, but no value is ever added to the MAINTENANCE bucket | 12907-12919, 13785-13809 |
| 5 | `Properties` (static) | 90 / 0 / 373 | PARTIAL, as row 1 | 14907-14923 |
| 6 | Military, domain, unit-combat and unit production modifiers | 131 / 7 / 159 | PARTIAL: they pass the PRODUCTION filter, but their value is ANY only, so they cannot win call 1649 | 14030-14063, 14112-14134 |
| 7 | `BonusYieldChanges` | 26 / 0 / 40 | PARTIAL: only the commerce part is valued; food and production are never read | 14557; 6311-6388 has no read |
| 8 | Building and global building production modifiers | 35 / 0 / 157 | PARTIAL and **overvalued**: the integer division `100 / (100 + mod)` turns any positive modifier into "free" | 14205-14240 |
| 9 | `GlobalYieldModifiers`, `AreaYieldModifiers` | 12 / 0 / 4 | PARTIAL with a **bug**: the city loop uses the yield index as a player index | 15704-15718 |
| 10 | `iInvestigation` | 11 / 2 / 16 | PARTIAL: the dead INVESTIGATION call (section 3) | 13564-13568, 15575 |
| 11 | `NewCityFree`, `iGreatGeneralRateModifier`, `iGoldenAgeModifier`, `bGoldenAge`, `PowerYieldModifiers`, `LocalSpecialist*`, `PropertiesAllCities`, `iWorkableRadius` | 2-12 each | IGNORED | none |

These tags carry no benefit to value but are often misread as "AI hints". `Flavors` (2,792 Horizons buildings), `iHurryCostModifier` (2,701; only a filter pass when below 0, line 12734), `bNukeImmune` (1,055) and `bNeverCapture` (453) have no value in building choice. `iAIWeight` is ANY only.

Gates:
- `ReplacementBuildings` (430): a building is skipped while any of its replacements can be built (13182-13190).
- `PrereqAmountBuildings` (166): a gate only.
- `bPrereqPower` (290): a gate only.
- `ConstructCondition` (164): a gate. Its enabling effect is counted (13132).

## 5. What already works

- **Production, food and commerce yields** are valued in their buckets with sensible weights. This includes flat, per-population, percent, river, terrain and plot yields (6311-6388), and the full commerce stack (14465-14791).
- **Happiness and health** are valued through the engine's own "what this building would add" functions (City 8965-9119, 9140-9263). They win the emergency calls (1659, 1738, 2001).
- **`GlobalBuildingExtraCommerces`** (327 Horizons buildings) is valued since rebuilt18 (14474-14499). Before that, the AI read none of it.
- **"Enables" and replacement logic.**
  - A prerequisite building gets half the value of what it unlocks (4290-4333). This works through `PrereqInCityBuildings`, `PrereqOrBuildings` and `ConstructCondition`.
  - The value of replaced buildings is subtracted (4270-4285).
  - Free buildings and free area buildings are valued (4252-4258, 4336-4350).
  - Free bonuses are valued by `AI_bonusVal` × cities (13963-13975).
- **Event-driven content works for AIs as for humans.**
  - World races, sagas (choices by value), Spirit of the Age, Great Filters (the AI accepts), and round 15 colony stages and bursts.
  - Destiny markers are granted to any team that meets the condition.
- **Python stand-ins already in place:**
  - round 15 rival launches (`HzVoyagesData.py` constants);
  - round 16 rival field purchases (`HzSunwardData.py` 69-75);
  - the fixed beam dial (`AI_SPLIT` (5,3,0,0)).
- **Engine-native systems:** religions, corporations, the Sol Assembly vote source, new civilizations and leaders, units (by role), promotions, the round-10 improvement layers (rebuilt8 worker AI), and the rivals R1-R4 patch (27 new AI cities against 6).

## 6. Ranked fix list

Cost: S = up to about 50 engine lines, or a constant or XML value; M = a few hundred lines, or a bench cycle; L = a new AI system.

**Engine valuation (rebuilt20 candidates; one build, each item behind a `Horizons rNN` comment as before):**

1. **Production-first cascade (M).** Let call 1649 see non-production value. Two options:
   - Give it the economy flags with the threshold scaled.
   - Or add a fixed share of the ANY bucket to pass1 (`GetValue` 4588).

   Highest payoff: it lifts every commerce, happiness, health and property building, core included. It also changes core AI behaviour, so bench it against rebuilt19b.
2. **PROPERTY and INVESTIGATION buckets (S).** Accumulate the property value into its own index and the investigation value into another, and extend the `GetValue` loop (4567; `NUM_REAL_BUILDINGFOCUS_FLAGS` at line 60). Or route those two flags to `AI_buildingValueThresholdOriginal` (6213-6224 already handles them). This revives the dead property-control branch (15154) and the criminal branch (15575).
3. **Property value scale (S).** In `getPropertySourceValue` (14934-14991), measure a source against the property's operating range or its target level, not the full range. Education's ±2,000,000 makes every source worth 1. Alternatively, raise `iAIWeight` of EDUCATION, TOURISM and HZ_PREPAREDNESS in the property infos; that part is content, cost S.
4. **Maintenance modifiers (S).** Add `-modifier × current city/empire maintenance` to `BUILDINGFOCUSINDEX_GOLDANDMAINTENANCE` in the cache (next to 13785-13809). The MAINTENANCE flag is already in the economy flags.
5. **Limited wonders (M):**
   - In WORLDWONDER and WONDEROK calls, use the wonder's own ANY value as pass1 in the top production cities, instead of a flat +10 (13258-13261).
   - Give national wonders a pass in the economy calls (2683 already sets WONDEROK; the national wonder then needs economy value, which most have: 192 of 223 Horizons limited buildings are ECON).
6. **`GlobalYieldModifiers` player-index bug (S):** `GET_PLAYER((PlayerTypes)iI)` → `GET_PLAYER(getOwner())` at 15706.
7. **Production-modifier overvaluation (S):** fix the integer division at 14214-14235, for example `iCost × iModifier / (100 + iModifier)`.
8. **Read `PowerYieldModifiers`, `BonusYieldChanges` (food and production) and `LocalSpecialist*` (S-M),** next to 6356-6386.
9. **Capstone progress (M):** extend the "enables" logic (4290-4333) to `PrereqAmountBuildings`, so that a thread building is worth part of the capstone it brings closer.
10. **Flavour in the cache path (M):** add leader flavour × building flavour as a small pass2 term. The comment at 14459 says it was left out for being non-linear; a capped linear term is enough.
11. **Civic property value (M):** use `getPropertySourceValue` in `AI_civicValue` (PAI 13170-14300).

**Python stand-ins (the round 15/16 pattern, on the AI's own turn):**

12. **Round 16 mass for AIs (S):** an AI that has known Swarm Orchestration for `AI_LAG` turns gets mass at a fixed rate, or keeps only the gold purchase. Then decide the Keystone rule (next item).
13. **Keystone rule (S, a design decision for the player):** either the leading builder of any kind receives it, or the guide says plainly that the Dyson victory is human-only. Today the AI's 15% cap makes the second reading the real one.
14. **Seed ships and liners for AIs (M):** run the transfer effect directly for an AI with an orbital city and a large Earth city, as the round 15 launches do.
15. **AI space settlement (L):** its own round (already deferred in ROUND12_GUIDE.md 32-33). Without it, every space-city line of the pack (rounds 3, 9, 15 and 16, and the space parts of the round 7, 8, 11 and 14 threads) is out of the AIs' reach. This audit did not count those buildings.

**Content (XML only; no engine change):**

16. Give ordinary pack buildings a small production yield where it fits the subject (+1 is enough to enter call 1649). Or price them to core value per hammer for their tech (with the balance agent).
17. Raise `iAIWeight` on the EDUCATION, TOURISM and HZ_PREPAREDNESS property infos.
18. Do not rely on `iAIWeight` or `Flavors` on buildings to steer the AI: they do not act in the focus calls.
19. Avoid effects the AI cannot see on buildings meant to compete: maintenance modifiers, `PowerYieldModifiers`, `LocalSpecialist*`, `NewCityFree`, food or production in `BonusYieldChanges`. Express the same idea with a scored tag where possible.

## 7. Mechanics inventory (summary of `mechanics_inventory.tsv`)

51 mechanics from rounds 1-16. The evidence column cites the round paper and the engine or Python line.

| status | count | examples |
|---|---|---|
| AI-USES | 12 | Concord and the Sol Assembly, sagas, races, religions and corporations, round-9 charters, civilizations, rivals R1-R4 |
| AI-NEUTRAL | 5 | the Thaw, the Long Seasons, the Great Survey, megafauna, the sun-room map |
| AI-SCRIPTED-STANDIN | 6 | Voyage launches and colony stages, Great Filters, round-16 field purchases, the beam dial |
| AI-PARTIAL | 19 | ordinary buildings, wonders, capstones, Ages of Glory, destinies, properties, civics, units, map works, projects |
| AI-BLIND | 9 | Keystone and Dyson victory, quarries, Cohorts, space megacities, Greening of Mars, property-control branch, outcome missions (seed ships, troupes), canals |

The cheapest HIGH items are engine fixes 2, 3 and 4 and the Keystone decision (13), each of cost S. The highest single payoff is fix 1, together with content fix 16, because it touches every building in the pack.

## 8. What a later bench run should measure

All of these can be read from `BBAI.log` value lines and from city build histories. Run rebuilt19b and any rebuilt20 candidate on the same seed.

1. **Build census by origin and era:** the share of new buildable (city, building) pairs started by AIs, for core, FB, Horizons by round, world wonders and national wonders. This repeats T6, so the result is comparable to 0.8% against 4.3%.
2. **Choice source:** a histogram of the `AI_chooseProduction` branch that made each choice (log line per branch). The expectation today is that line 1649 dominates.
3. **Value lines per flag set:** the share of production-only calls, and how often a call that scores limited wonders occurs (T12 saw none).
4. **"selects a property control building" lines:** the expectation today is 0 (fix 2). Also count crime and disease levels in AI cities.
5. **Maintenance:** AI gold per turn and building upkeep against city count, with and without fix 4.
6. **Wonders:** AI-built world wonders per era and the cities that built them (production rank), plus national wonders and capstones per AI.
7. **Round 15 and 16 stand-ins in a real game** (techs not gifted):
   - the turn of the first AI launch;
   - AI fields per 10 turns;
   - AI shares at stage 5;
   - whether any AI reaches the Coordinator.
8. **AI expansion:** cities per AI at turns 100, 200 and 300 (the four stuck seats).
9. **Turn time:** fix 1 widens the first call's candidate set. Building-value work is known to cost time: round 11's +1 s per turn was traced to the uncached "enabling bonus" rescan (worldwright findings).

## Reproduction (`_work\`)

| script | output |
|---|---|
| `count_tags.py` | `tag_usage.tsv`, `buildings_tags.tsv`, `schema_tags.txt`: tag use by origin (226 building files, 9,107 rows) |
| `tag_getters.py` | `tag_getters.tsv`: tag → member → getter → lines in live CvCityAI, CvCity and CvPlayerAI |
| `classify_tags.py` | `..\ai_tag_coverage.tsv`: hand classification plus counts |
| `prod_visibility.py` | `building_visibility.tsv`, `visibility_summary.tsv`, `visibility_by_batch.tsv`: best bucket per building |
| `prod_per_cost.py` | `prod_per_cost.tsv`: production per 1,000 `iCost` |
| `count_props.py` | `property_usage.tsv`, `property_ai_value.tsv`: property sources and the AI's integer value of ±5, 20 and 100 sources |
| `difflive.py` | `src\diff_*.txt`: base against live diffs |
| `summarize.py` | the counts in sections 1, 4 and 7 |

Run each with `python -I <script>` from `_work\`. All of them read the game files and the source copies only.

Correction (2026-12-13, found while writing rebuilt20): `TechYieldChanges`, `TechYieldModifiers` and `TechCommerceModifiers` ARE read. `CvTeam::getBuildingYieldTechChange` / `getBuildingYieldTechModifier` / `getBuildingCommerceTechModifier` (CvTeam.cpp 5687-5743) take them from the building's own tags, for the techs the team knows, and CvCityAI reads those helpers (City 10884-10896, line 6369, line 14569). The first version of this report listed them as blind spots; the TSV and sections 1, 4 and 6 are corrected.

Limits of this audit:
- `prod_visibility.py` classifies by XML tags, not by in-game values. Bonus-gated and tech-scaled effects are marked conditional, not simulated.
- One claim was taken from a memory note and not re-read: the Sol Assembly AI rule, `CvTeamAI.cpp` 909-957.
- The space-settlement finding rests on round 12's game observation and a memory note. This audit did not trace the unit AI for space settlers line by line.

## 9. What became of the fix list (2026-12-13, engine rebuilt20)

The user approved engine work on 2026-12-13. Fixes 2, 3 (education), 4, 5 (national wonders in the WONDEROK calls), 6,
7 and 8 are in the installed engine `rebuilt20`; fix 12-13 (the Keystone open to computer players, the mass and
Coordinator stand-ins) is in round 16's Python. Fix 1 (the production-first cascade) and the wonder roll of fix 5
were built and benched at Monarch and **rejected**: each cost the AIs 40-50 % of their production in the uptake runs
- the production-first first call is what keeps the C2C AI's economy growing. Uptake of our buildings therefore stays
about where it was; pricing (the balance agent's work) remains the lever for it. Details, numbers and the way back:
`HorizonsDev\engine\NOTES_REBUILT20.md`.
