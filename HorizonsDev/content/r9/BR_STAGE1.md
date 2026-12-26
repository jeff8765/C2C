# BR "Lodes" - Stage 1: map resources of open space (research and proposal)

Author: batch BR, 2026-11-15. Nothing outside `HZ\staging\BR\_work\` and this file was written; the game was not
started. `SRC` = `HZ\engine\c2c\Sources`, `MOD` = mod root, `PY` = `MOD\Assets\Python`. Marks: **READ** = seen in
source / live XML / Python; **RUN** = seen in a real game log or earlier real run (file named); **UNVERIFIED** = needs
the running game. Scratch scripts (all read-only, re-runnable): `staging\BR\_work\space_scan.py` (-> `space_scan_out.txt`:
every live bonus on non-Earth terrain, space features, space improvements with yields / techs / builds, the units that
carry those builds), `font_free.py` (-> `font_free_out.txt`: empty cells of the live font textures), `copies.py`
(engine count formula for the proposed densities), `namecheck.py` + `cands*.txt` (-> `namecheck_out.txt`).

---

## 0. The answers in short

1. **New maps: yes, the engine places a resource on all five terrains by itself** - every space plot is `PLOT_LAND`,
   flat, inside one big land area and "potentially city work"; the C2C_Sol script has no bonus override and places
   the space features BEFORE `addBonuses`. Live proof: P2K's Metallic Asteroid and Organic Volatiles are placed on
   real Sol maps (Duel 8 each, Standard 17 each - RUN, `content\r7\bonus_probe\mapstats.tsv`). Rules for us:
   `bFlatlands 1`, `BONUSCLASS_MISC`, order 9, no latitude tags, `MapCategoryTypes` as a second lock.
2. **Running game: a round-9 copy of round 7's Prospectors with its own trigger** (round 7's is global and
   non-recurring, and its "two thirds missing" gate counts every `BONUS_HZ_` map resource). Its plot rules carry over
   unchanged; spec in section 2.
3. **Live today:** no resource can stand on orbit, cislunar space or featureless open space; Metallic Asteroid and
   Organic Volatiles can stand on open-space plots that carry `FEATURE_ASTEROIDS` / `FEATURE_OORT_CLOUD` (the
   coordinator's "none on open space" is true only for featureless plots). 13 non-military space improvements
   (10 on plain open / cislunar terrain), built by Solarsail / Magsail / Nanoworker (+ round 8's Swarm Rigger and
   Belt Prospector for a few live builds); routes by two OTHER units.
4. **Glyphs: 0 free cells in the bonus block (0-249)** of both live textures (round 7 took the last 17). 60 empty
   cells exist in symbol rows 13, 14 and 16, reachable by a NEGATIVE `FontButtonIndex` (-100 ... -1): row 13 is
   wholly empty (25 cells). Without that: share a glyph (all P2K space resources share 45). There is no "no glyph":
   the index is required, a missing art define crashes the game at start.
5. **Models:** the DLL draws a plot's bonus through the plot builder whenever the bonus is visible - no terrain test
   (READ). Space models float (no ground; body at z 40-60, 40-90 units across, optional faint decal at z >= 2.5).
   How they look on space terrain together with the improvement and an asteroid feature is UNVERIFIED (no picture of
   any space resource exists).
6. **Vicinity:** `RawVicinityBonus` = the resource on an OWNED plot inside the city's current radius (or the city
   plot) - no tech, improvement, route or connection. That is the tag for our 14 buildings. `VicinityBonus` needs the
   resource connected, which in space needs a trajectory route on the resource plot (section 7).
7. **Trade:** like any resource, but no space terrain is "network terrain": the resource plot itself needs a route
   (orbital trajectory: Cislunar Worker, Adv. Env. Systems; solar trajectory: Solar Worker, Astrogation
   Constellation) joined by routes to a city, plus our improvement with `bBonusTrade`.

---

## 1. Placement on a new map (Q1)

**Engine path** (READ): `CvMapGenerator::addGameElements` (CvMapGenerator.cpp 177-196) = rivers, lakes, **features,
bonuses**, goodies, `afterGeneration`. `addBonuses` (563-593): a script may override it; C2C_Sol does not (grep of
`PrivateMaps\C2C_Sol.py`: no `addBonuses`, `addBonusType`, `canPlaceBonusAt`; ENGINE_FACTS_R7_BONUS 1.7 agrees).
For order 0..15, every map resource in index order -> `addUniqueBonusType` (`bArea`) or `addNonUniqueBonusType`;
count `calculateNumBonusesToAdd` (1003-1037); plots `placeBonusWithCluster` (712-758) -> `canPlaceBonusAt` (40-131)
-> `CvPlot::canHaveBonus` (CvPlot.cpp 2772-2855).

What `canHaveBonus` asks of a space plot, item by item:

| test | space plot | for us |
|---|---|---|
| no bonus yet, `isPotentialCityWork` (`updatePotentialCityWork` 6184-6204: any non-water plot in the 37-plot cross) | all space is land (`PLOT_LAND`, ENGINE_FACTS_R8_WORLD Q1; Sol script 680-715) -> always true | nothing |
| feature not `bNoBonus` | only the two space natural wonders (Arrokoth, Halley) are `bNoBonus`; asteroids, ring, small moon, sednoid, Oort cloud are not (`space_scan_out.txt`) | our resources may also land on feature plots (see models) |
| `isTerrain` OR (`isFeature` AND `isFeatureTerrain`) | | `TerrainBooleans` = the space terrains |
| relief: hills -> `bHills`, peak-like -> `bPeaks`, else `isFlatlands()` (= `PLOT_LAND`, 6531) -> `bFlatlands` | every space plot is flat land | **`bFlatlands 1` is required** (P2K's space resources set it) |
| `iMinAreaSize` | `CvMap::calculateAreas` (CvMap.cpp 1620) + `areaValid` (CvGameCoreUtils.cpp 3602-3608) split areas by water only: all of space (orbit ring, cislunar, inner, outer, TNO, every body) is ONE land area, cut off from Earth's land by the ocean rim | irrelevant; spacing ranges work across all of space |
| latitude | C2C_Sol scales latitude so that Earth's edge is 14 (`getTopLatitude` 637-641, ENGINE_FACTS_R7_BONUS 1.4); space rows lie beyond, up to about 24 on Standard; on the player's WB map rows run to 63 | **no `iMinLatitude` / `iMaxLatitude`** (defaults 0 / 90 pass everywhere) |
| `isMapCategory(plot, bonus)` (CvGameCoreUtils.h 385-404) | ORBIT and CISLUNAR_SPACE carry `MAPCATEGORY_CISLUNAR`; inner / outer / TNO space `MAPCATEGORY_SOLAR_SYSTEM` (P2K terrain XML) | list the zone's category as a second lock (round 7 did the same with EARTH) |

Spacing (`canPlaceBonusAt` 40-131): class range then own range, both "same area". The live space resources:
Metallic Asteroid is `BONUSCLASS_PRODUCTION` (range 2 + (ws+1)/2 = 4 plots on Standard) with `bArea 1`; Organic
Volatiles and the rest MISC. **A space resource in PRODUCTION / STRATEGIC / CROP / LUXURY would be kept away from
every metallic asteroid** (round 7's trap T1, small here because those copies sit on asteroid plots only); in
`BONUSCLASS_MISC` (range 0) nothing crowds anything. Order 9 and a module file put ours after P2K's three space
resources and round 7's 17 (index order inside order 9), so **no live resource loses a copy** - ours only take free plots.

Counts (formula of 1003-1037; `copies.py`): `floor((100 + R + E*1000/(T*(ws+7)))/100)`, R = four rolls 0-24, never
below 1. Eligible plots E per zone (Standard Earth option, seed 1, `HZ\mapfix\v2\proofs\summary_tables.txt` tables 2
and 5 - real Sol maps generated in python24.dll): ORBIT 420 / 200 (Standard / Duel), CISLUNAR 4299 / 1571, INNER 7450
/ 2844 (of them near-Earth band 927, belt 1500), OUTER 3245 / 1104, TNO 649 / 206; the player's WB map 216 / 776 / 835
/ 1622 / 828 (ENGINE_FACTS_R8_WORLD `snofru_large02.tsv`). The densities in section 8 give 2-5 copies on Standard,
1-3 on Duel, 1-5 on the player's map.

The Sol script itself places **no** resource (READ: its only bonus code is `poleLatitude` 600-641, which reads the
bonus XML for the latitude scale, and `afterGeneration` -> `MGU.placeC2CBonuses` + `fixEarthClimate`, which touch
animals and Earth's water only - ENGINE_FACTS_R7_BONUS 1.7). It places the space FEATURES in `addFeatures`
(`addSpaceFeatures` 1007-1049: fixed shares of asteroids, ring, small moons, sednoids, Oort cloud) - so a later
"list" in the script is not needed: the DLL already sees our XML. The tools agent would only touch the script if
the coordinator wanted resources tied to a GEOMETRIC place the terrain cannot express (e.g. "only on cislunar plots
next to the orbit ring", "only in the belt band"): the script knows those bands (`geo.kindPlots[K_NEA / K_BELT /
K_OUTER / K_TNO / K_OORT]`), the XML does not. I do not recommend it (a core map-script change for a nicety).

What carries over from round 7 / 8 unchanged: recipe of ENGINE_FACTS_R7_BONUS (a) (module file not schema-checked,
art define schema-checked and required - T4, `BONUSCLASS_MISC` order 9, `bNormalize 0`, `iPlacementOrder` 0..15 - T7,
a valid class - T6); the simulator `content\r7\bonus_probe\sim_bonus.py` runs the REAL C2C_Sol script in the stub and
already reproduces the space resources (`sim_std12_base.tsv`: Metallic Asteroid 17, eligible 535.5 = asteroid
surface + KBO + asteroid / Oort feature plots), so Stage 2 can measure our copies - but it writes `sim_<tag>.tsv`
into round 7's folder, so I would run a copy from `staging\BR\_work` (inputs read from r7). Different for space: no
latitude, no relief, no water (so `SEAFOOD`, coast flags, `iMinLandPercent` do not apply), one area for everything.
Earth map scripts have no space terrain (ENGINE_FACTS_R8_WORLD Q1): the resources exist only on Sol maps and the
player's map.

Also by itself in play: `CvPlot::doBonusDiscovery` (CvPlot.cpp 687-799) rolls every turn on every owned, worked (or
improved) plot without a resource, for map resources whose reveal tech the owner has and `canHaveBonus` allows:
odds 1 in `40000 * speed% / 100 * 10 * (copies+1) / (25 * (ws+4))`. Worked space plots of the player's megacities
will therefore slowly "discover" our resources - the same trickle round 7 described. Nothing to do; it is a reason
to keep the base counts low.

## 2. The player's running game (Q2)

**How round 7 does it** (READ, `PY\Contrib\HzTapestry.py` section 8, 735-1295; trigger
`EVENTTRIGGER_HZ_PROSPECTORS` in `Modules\Horizons\Horizons_TX_CIV4EventTriggerInfos.xml`: `bGlobal 1`,
`bRecurring 0`, `iWeight -1`, `PythonCanDo hzTapestryCanProspect`):
* the set = every entry of the engine's map-resource list whose Type begins with `BONUS_HZ_` (`_newMapBonuses` 757-769);
* asked once per game, to a human, outside WorldBuilder, while at least two thirds of the set have no copy and one of
  them has ground (`_canProspect` 1113-1138);
* `_doProspect` (1229-1286): one scan (`_scanPass` 804-864: terrain pre-filter, then `pPlot.canHaveBonus`; city plots
  left out; candidates split into plots without an improvement and improved plots), then per resource in engine order
  the engine's own count (`_target` 882-898 = calculateNumBonusesToAdd, minus copies already there), spacing exactly as
  `canPlaceBonusAt` (class range, own range, same area - `_ranges`, `_classOk`, `_block`), clusters as the engine, the
  game's synchronised random numbers, unimproved plots first, improved ones only when those run out (the improvement
  stays); a report message per resource. Not repeated: `bArea`, a script's own `canPlaceBonusAt`.

**What that means for round 9** (READ; the consequences are inference):
* The round-7 trigger cannot serve: if it has fired in the player's game it never fires again; if not, its gate now
  counts 31 resources. Round 9 needs **its own trigger** (e.g. `EVENTTRIGGER_HZ_LODES_SURVEY`, same flags) whose set
  is the explicit list of the 14 BR Types (not the prefix).
* Side effect to accept and document: because round 7's set is "every `BONUS_HZ_` map resource", a game in which the
  round-7 question is still pending will place the BR resources too when that question is answered (same rules,
  correct copies). The round-9 question then finds nothing missing and never comes. Harmless; no change to round 7.
* Everything in the plot rules works in space unchanged: `canHaveBonus` is the whole terrain test, so the scan
  pre-filter by terrain (`_bonusTerrains`) just gets the five space terrains; city plots out; spacing over the one
  space area; no latitude retry is needed (our resources have no limits). Time: round 8 measured a 17-resource
  `canHaveBonus` count over the 21,600 plots at 0.31 s (RUN, ENGINE_FACTS_R8_WORLD Q8).
* Expected copies on the player's map (Large, ws 4): see the table in section 8 (1-5 each, about 30 in all).
* Space-specific choices for the spec (recommendation in section 10, Q-B): keep the engine's uniform placement (most
  copies then lie in unowned space and become useful as habitats spread), or prefer plots inside some city's radius.
  Placing on an improved plot means automated / AI workers will replace that improvement with ours at once (the ×5
  rule, section 3.4) - acceptable because our improvement is at parity (section 8), but a reason to keep "unimproved
  first".
* Stage 2 writes `prospectors_BR.md`: list, trigger text and gate, the reuse of HzTapestry's functions with a list
  parameter (a refactor for whoever owns the round's Python), the report lines, tests (section 9).

## 3. What sits on space terrain today (Q3)

From `space_scan_out.txt` (live XML incl. module merges, comments dropped):

### 3.1 Resources
| bonus | class / order | where | reveal | tile |
|---|---|---|---|---|
| Metallic Asteroid (P2K) | PRODUCTION, 9, `bArea 1`, `bNormalize 1`, tiles 32 | terrain ASTEROID_SURFACE, KUIPER_BELT_OBJECT; or features ASTEROIDS / OORT_CLOUD on INNER / OUTER / TNO / TRANSTELLAR space | Asteroid Belt Probes (x117) | 0/3/0 |
| Organic Volatiles (P2K) | MISC, 9 | same | Asteroid Belt Probes | 3/0/0 |
| Extraterrestrial Microbes (P2K) | PRODUCTION, 9 | Europa, Enceladus, Titan, seven Martian terrains | Jovian Exploration (x120) | 1/1/1 |
(+ Helium-3, CO2 ice, ores on the Moon, Martian blueberries on Mars; Abandoned Civilization / Megastructure, Xenofauna /
flora on interstellar terrain, unreachable; Exotic Lifeforms and Quantonium on disabled techs.) Real counts: Sol Duel
8 / 8 / 3, Standard 17 / 17 / 5 (RUN, `mapstats.tsv`); the player's WB map 15 / 11 / 5 - of which 1 + 1 stand on
open TNO space with a feature (`snofru_large02.tsv`). **None on ORBIT or CISLUNAR_SPACE; none on a featureless
open-space plot.** All three share glyph 45; their models are Earth borrowings (copper mine, thermal vent, animal
skeleton).

### 3.2 Features on space terrain
ASTEROIDS (inner / outer / TNO), PLANETARY_RING (outer), SMALL_MOON (outer), SEDNOID (TNO), OORT_CLOUD (TNO) - no
yields, none `bNoImprovement` / `bNoBonus`; Standard map: asteroids 46 near-Earth + 240 belt + 32 outer + 26 TNO, ring
82, small moons 12, sednoids 10, Oort 144 (`summary_tables.txt` table 6). Natural wonders Arrokoth (TNO) and Halley
(outer / TNO) are `bNoImprovement`, `bNoBonus`.

### 3.3 Improvements (non-military, live; yields = base, then the tech rungs)
| improvement | valid on | tech (iGridX) | base | built by |
|---|---|---|---|---|
| Space Station LV1 / LV2 / LV3 | ORBIT | Space Stations x101 / Space Tourism x112 / Asteroid Mining x118 | 1/1/1, 2/2/2, 3/3/3 (+rungs to 7/20/17) | Space Shuttle, Heavy Rocket (LV3 build `iTime` 12000: never built by the AI directly) |
| Space Solar Array | CISLUNAR | Solar Propulsion x109 | 0/5/5 -> 21/31/31 | Solarsail, Magsail, Nano, Swarm Rigger |
| Cislunar Expansion Module | CISLUNAR | Orbital Megastructures x142 | 1/1/6 | Magsail, Nano |
| Solar Concentrator | INNER / OUTER / TNO | Solar Ordnance x148 | 0/10/5 | Solarsail, Magsail, Nano, Swarm Rigger |
| Solar Trading Post | INNER / OUTER / TNO | Magnetic Sails x128 | 0/0/8 | Magsail, Nano |
| Satellite Station -> Arcology Moon | INNER / OUTER / TNO | Colony Arcology x151 / Planet Engineering x159 | 1/1/8, 4/11/10 | Magsail, Nano |
| Habitat Outpost -> Cluster -> Flotilla (OT) | CISLUNAR, INNER, OUTER, TNO | Orbital Flight x133 / Orb. Megastructures x142 / Colony Arcology x151 | 1/0/3 ... 26/4/24 | Solarsail, Magsail, Nano (merge) |
| Statite Mirror Swarm (OT) | INNER | Photonic Satellites x144 | 0/11/4 -> 0/34/20 | same + Swarm Rigger |
| Asteroid Mine | feature ASTEROIDS | Asteroid Mining x118 | 3/3/0; trades the 3 resources of 3.1 | Solarsail, Magsail, Nano, Belt Prospector |
| Paraterraformed Asteroid | features ASTEROIDS / OORT / RING / SEDNOID | Paraterraforming x151 | 10/3/3 | Magsail, Nano, Belt Prospector |
| Jovian Lunar Base -> Arcology | feature SMALL_MOON | Kuiper Belt Exploration x139 / Lunar Megastructures x148 | 0/3/3, 2/5/7 | Magsail, Nano |
| (graphical) Place Asteroid | cislunar + open space | Asteroid Belt Probes x117 | puts FEATURE_ASTEROIDS | Captured Asteroid / Comet units |
| military: Cislunar Base, Solar System Base, Listening Node | | | (skipped by the AI's best-build search) | |

So the coordinator's count is right for plain terrain: 10 on featureless cislunar / open space (array, expansion
module, concentrator, trading post, satellite station, arcology moon, 3 habitats, mirror swarm) + 3 stations on orbit.
The OT notes' tables (`staging\OT\notes_OT.md` "Yield tables", columns = today's cost_col) give the full ladders.

### 3.4 Workers and what the AI does with a resource plot
* **Improvement workers** (`space_scan_out.txt`): `UNIT_SOLARSAIL_WORKER` (Solar Propulsion x109, at most 1 per player),
  `UNIT_MAGSAIL_WORKER` (Magnetic Sails x128), `UNIT_NANOWORKER` (Nanotroids x149) - all `bCanMoveImpassable` and
  `bCanMoveAllTerrain` (so they can stand on the impassable ORBIT ring), all already merged by OT (and WI, NS) - a
  third merge on the same units is the proven path (CvUnitInfo `copyNonDefaults` unites `Builds`, OT notes D).
  Round 8's `UNIT_HZ_SWARM_RIGGER` (DS) and `UNIT_HZ_BELT_PROSPECTOR` (MS) carry a few live space builds; they are
  pack units of round 8 and stay untouched (they would simply skip our plots: `AI_bestCityBuild` skips a plot whose
  best build the unit cannot do). `UNIT_COSMIC_WORKER` (Phasing) is unbuildable (OT notes D6).
* **Route workers are other units**: `UNIT_CISLUNAR_WORKER` (orbital trajectory; CISLUNAR category, cannot enter
  impassable terrain) and `UNIT_SOLAR_WORKER` (solar trajectory; `bCanMoveImpassable`). The improvement workers build no
  route.
* **AI value of a resource plot** (READ, `CvCityAI::AI_findBestImprovementForPlot` 10111-10237,
  `CvValueService::CalculateCityPlotValue` CvValueService.cpp 18-26): value = 10 F + 8 P + 6 C, and **on a plot with a
  visible resource an improvement that trades it counts ×5, any other ÷5** - for the candidate AND for what stands.
  Consequences: (a) on our resource plot the AI / automation always builds ours and never replaces it; (b) whatever
  stands on the plot when a resource appears (array, habitat, station) is replaced by ours, whatever the yields;
  (c) on every other plot ours does not exist if it is valid only through `bBonusMakesValid` - **so it can never
  tear down a habitat or array elsewhere**. Quirk (READ, `CvPlot::getVisibleBonusState` 11820-11851): "visible" means
  visible to the ACTIVE (human) team, also when an AI city decides; for an AI city whose plot the human cannot see
  as a resource, the ×5 / ÷5 is absent and plain values decide - so parity of yields (section 8) also prevents
  flip-flops there (effect UNVERIFIED).
* `ai_paths.py` (OT) is therefore not needed for resource-only improvements; what Stage 2 must check instead is
  that ours is not a LOSS against the best live improvement of that terrain at every column (b), see section 8.

## 4. Font cells (Q4)

* Font id arithmetic (READ, `CvGameTextMgr::assignFontIds`, CvGameTextMgr.cpp 34794-34913): properties at `base +
  FontButtonIndex`, invisibles at `base - 23 + index`, **bonuses at `base + 125 + FontButtonIndex`**, the 33 extra
  symbols (`MAX_NUM_SYMBOLS`, CvEnums.h 1039-1079) from `base + 125 - 33` rounded down to a multiple of 25. In the
  texture: `base` = symbol row 12, bonus index 0 = row 17 (ENGINE_FACTS_R7_BONUS 3.2, confirmed by round 7's game
  pictures; its absolute character base was corrected, the cells were right).
* Live textures today (`font_free.py`, both `GameFont.tga` 528x640 and `GameFont_75.tga` 428x520, alpha <= 24 = empty
  in both): **bonus rows 17-26 (indices 0-249): 0 empty cells.** Empty elsewhere: rows 0-2 (56 cells - before the
  religion block, not addressable sensibly), **row 13: all 25 cells, row 14: columns 7-24 (18), row 16: columns 8-24
  (17)**. Row 15 + row 16 columns 0-7 hold exactly the 33 extra symbols (matches the arithmetic); rows 5-6 and 9-10 hold
  white placeholder squares (religion / corporation slots rounds 7-8 left).
* A bonus can address rows 13-16 with a negative index: row 13 = `FontButtonIndex` -100 ... -76, row 14 columns 7-24
  = -68 ... -51, row 16 columns 8-24 = -17 ... -1. Precedent for a negative index: the core art file's own comment
  "Use -364 when a bonus doesn't have a unique font icon" (CIV4ArtDefines_Bonus.xml line 2; = row 2 column 11, the
  "no" sign). These cells are also property ids 25-124 (no property uses more than 16). Whether the exe draws a
  negative-index glyph correctly in every list is UNVERIFIED; the pack's font tool (`tools\core_units.py`
  `font_plan`) today reports every negative index except -364 as a problem, so this needs a tools change.
* No glyph is not an option: `FontButtonIndex` is required by the art-define schema and a bonus without an art define
  crashes the game at start (T4). Choices: own glyphs in row 13 (recommended), or share a live glyph (all 17 Horizons
  goods share 104, P2K's space resources share 45; an index pointing at an empty cell should show a blank -
  inference), or a taller texture (untested).

## 5. Models (Q5)

* Bonus art define (schema, ENGINE_FACTS_R7_BONUS 3.1): `Type, fScale, fInterfaceScale, NIF, KFM, [SHADERNIF],
  Button, FontButtonIndex`; a static NIF with an empty KFM is established (32 live map resources). Improvement art
  define: `Type, bExtraAnimations, fScale, fInterfaceScale, NIF, KFM, [SHADERNIF], Button`.
* Drawing: `CvPlot::updatePlotBuilder` / `shouldUsePlotBuilder` (CvPlot.cpp 11746-11865) creates the exe's plot
  builder whenever the plot has a visible bonus or improvement; there is no terrain condition in the DLL (READ). The
  drawing is the exe's: UNVERIFIED on space terrain. No game picture of ANY space resource exists (grep of the bench
  files); the live ones use Earth models (copper mine with its KFM for Metallic Asteroid).
* Rules for our models (`art3d\README.md` "Space landmarks" and "no slabs"; memory: plot = 180 units, plates show as
  slabs): no ground, no plate; object resources (comets, asteroids, centaur, scattered-disc body, minimoon, Trojans)
  as a floating body centred z 40-60, 40-90 units across, like Halley / Arrokoth; "place" resources (geostationary
  arc, Lagrange point, corridor, graveyard orbit, focus, heliopause) as light markers - a few small satellites, a
  `'blend'` halo loop, a ribbon, a focal line with a faint ring, a translucent sheet - plus optionally a faint disc
  decal at z >= 2.5 (alpha 0.3-0.5) so the eye finds the plot on black ground.
* Three things share a plot centre: the resource model, our improvement model (drawn from its art define; resource
  plots get no L-system pieces in space) and, on about 10 percent of open-space plots, the asteroid / ring / Oort
  feature model (asteroids float at z 31-70). Our resources may land on such feature plots (section 1). Proposal for
  the painters: resource bodies small and offset or low (z 15-40), improvement models built around them; decide only
  from game frames.

## 6. "In the city's vicinity" for a floating city (Q6)

READ, `CvCity.cpp`: construction test 2861-2880 (`getPrereqRawVicinityBonus` / `getPrereqVicinityBonus`), OR lists
2973-3011, continuous `checkBuildings` 20480-20550 (a building is DISABLED the turn its requirement fails).
* `RawVicinityBonus` / `PrereqRawVicinityBonuses`: `hasRawVicinityBonus` (20921-20988; one-pass cache
  `cacheAllRawVicinityBonuses` 20993-21059, the Horizons patch): the CITY plot carries it, or any plot of
  `plotCity(x, y, i)` for `i < getNumCityPlots()` (the city's current radius: 21 plots, 37 with the O'Neill-cylinder
  radius) with that bonus whose **owner is the city's owner** - not "worked", not "this city's working plot", no
  reveal tech (the plot's real bonus is read), no improvement, no route; or an active building of the city provides
  it. Works in space exactly as on Earth: a habitat owns the plots its culture covers.
* `VicinityBonus` / `PrereqVicinityBonuses`: `hasVicinityBonus` (20839-20911): the city must HAVE the bonus (trade
  network) and the plot must pass `isHasValidBonus` (CvPlot.cpp 5132-5149: an improvement that provides it, bonus
  network = a route in space, inside the team's city radius, reveal tech) and `isConnectedTo(city)`.
* Recommendation: every BR building takes `RawVicinityBonus` (as round 7 did until its hookup was proven) - it works
  from the turn the resource is in an owned radius. A city losing the plot's ownership loses the building's effect.

## 7. Trade (Q7)

READ, CvPlot.cpp: `isBonusExtracted` 1626-1652 (team has `TechCityTrade`; city on the plot or an improvement with
`bBonusTrade`; `isBonusNetwork`), `isBonusNetwork` 5465-5470 (route on the plot, or river, or network terrain),
`isNetworkTerrain` 5450-5462 (`isTerrainTrade` from techs: the 20 `TerrainTrade` entries of `CIV4TechInfos.xml` are all
Earth water; **none for a space terrain**, none in modules), `isTradeNetworkConnected` 5501-5568 (route-route, or a
city next to network terrain), `isTradeNetworkImpassable` 5425 (ORBIT is impassable: only with a route).
* A space resource is connected only with **a route on its own plot**, routes on to a city (a city plot always carries
  the owner's best route, `updateCityRoute` 7568-7587), `TechCityTrade`, and our trading improvement.
* Space routes (ENGINE_FACTS_R8_WORLD Q4, P2K XML): orbital trajectory (Adv. Env. Systems x124, `UNIT_CISLUNAR_WORKER`,
  CISLUNAR only, cannot enter the impassable ORBIT ring) and solar trajectory (Astrogation Constellation x141,
  `UNIT_SOLAR_WORKER`, cislunar + deep space, can enter ORBIT). So: cislunar resources can be connected from x124, the
  orbit ring and all deep-space resources only from x141. Round 3's finding (trade routes pay only between cities
  joined by trajectory routes) is the same mechanism.
* Whether AI workers build those connecting routes in space is UNVERIFIED (separate unit types). Therefore: our
  buildings must not depend on connection (RawVicinity, section 6), and the resources' own empire-wide health /
  happiness stays small.

---

## 8. Proposal

### 8.1 Seeds checked

| seed | verdict |
|---|---|
| Geostationary Arc, Lagrange Point, Trojan Swarm, Heliopause | kept |
| Captured Near-Earth Asteroid | **replaced by "Minimoon"** - "captured asteroid" is a live unit (`UNIT_CAPTURED_ASTEROID`, places asteroid features); minimoons are the real temporarily captured objects (2006 RH120, 2020 CD3, 2024 PT5) |
| Derelict Field | **renamed "Graveyard Orbit"** - the real disposal orbit above GEO where dead satellites are parked; salvage buildings exist three times (Nanoswarm Salvage Yard, Molecular Salvage Bay, Debris Capture Yard), so its building takes the heritage angle |
| Metallic Asteroid | **replaced by "Extinct Comet"** - exact name clash with the live P2K resource `BONUS_METALLIC_ASTEROID` |
| Carbonaceous Asteroid | kept (no clash; on featureless inner space, where Organic Volatiles cannot stand) |
| Interplanetary Transport Network crossing | kept as **"Low-Energy Corridor"** - "Interplanetary Transport Network" is a live World Wonder (Astrogation Constellation) |
| Centaur | kept as **"Centaur Planetoid"** (plain "Centaur" sits next to the live "Way of the Centaur" names) |
| Short-Period Comet | kept as **"Jupiter-Family Comet"** (the precise class; 67P/Churyumov-Gerasimenko) |
| Scattered-Disc Ice Dwarf | kept as **"Scattered-Disc Object"** (Eris) |
| Sun's Gravitational Focus | kept as **"Gravitational Focus"**; its building must not be a telescope: the live WW "Solar Gravitational Lens Telescope" (AO) exists |
| Interstellar Visitor | **dropped**: a visitor crosses in a few years (1I 2017, 2I 2019, 3I 2025); a permanent tile would misstate it |
| (new) Earth Trojan | added: the real Sun-Earth L4 asteroids (2010 TK7, 2020 XL5) - an inner-system resource of its own |
| (considered) Ring Ice | not taken: the live `BUILDING_SATURN_RING_ICE_MINE` already keys on the ring feature |

All display names below: no EXACT clash in the live game text (rounds 1-8 installed), `names_existing_r8.tsv` and all
staged GameText (`namecheck_out.txt`; `names_existing_r9.tsv` does not exist yet - Stage 2 reruns `names_r9.py`).

### 8.2 The 14 resources

All: `BONUSCLASS_MISC`, `iPlacementOrder 9`, `iConstAppearance 100`, rands 25 x 4, `bFlatlands 1`, no latitude, no
`bArea`, `bNormalize 0`, `MapCategoryTypes` = zone category, `TechCityTrade` = reveal tech, food from the resource 0
or 1. T = `iTilesPer`; copies = engine formula (Standard / Duel / the player's map, `copies.py`). Tile = the bonus's
own `YieldChanges`. Columns: live iGridX (cost_col).

| # | Type / name | terrain(s) | reveal (column) | T, copies | tile | own effect | improvement |
|---|---|---|---|---|---|---|---|
| 1 | `BONUS_HZ_GEOSTATIONARY_ARC` Geostationary Arc | ORBIT | Orbital Solar Power x128 (104) - Glaser's power satellite sits in GEO | 280; 2-3 / 2 / 1-2 | 0/1/3 | - | Geostationary Platform |
| 2 | `BONUS_HZ_LAGRANGE_POINT` Lagrange Point | CISLUNAR | Mass Driver x125 (101) - O'Neill's L5 catcher | 1400; 4-5 / 2-3 / 1-2 | 0/2/2 | - | Lagrange Depot |
| 3 | `BONUS_HZ_MINIMOON` Minimoon | CISLUNAR | In-Situ Resources x125 (101) | 1400; 4-5 / 2-3 / 1-2 | 0/3/0 | - | Capture Rig |
| 4 | `BONUS_HZ_GRAVEYARD_ORBIT` Graveyard Orbit | ORBIT, CISLUNAR | Orbital Debris Remediation x146 (119) | 2100; 3-4 / 2-3 / 1-2 | 0/2/1 | - | Salvage Tender |
| 5 | `BONUS_HZ_LOW_ENERGY_CORRIDOR` Low-Energy Corridor | INNER, OUTER | Astrogation Constellation x141 (114) | 3500; 4-5 / 2-3 / 1-2 | 0/0/3 | - | Corridor Beacon |
| 6 | `BONUS_HZ_EXTINCT_COMET` Extinct Comet | INNER | Comet Harvesting x144 (117) | 2500; 3-4 / 2-3 / 1-2 | 1/1/0 | +1 health | Volatile Extraction Rig |
| 7 | `BONUS_HZ_CARBONACEOUS_ASTEROID` Carbonaceous Asteroid | INNER | Asteroid Extraction x146 (119) | 2500; 3-4 / 2-3 / 1-2 | 1/2/0 | +1 health | Volatile Extraction Rig |
| 8 | `BONUS_HZ_EARTH_TROJAN` Earth Trojan | INNER | Nanomining x142 (115) | 7400; 2 / 1-2 / 1-2 | 0/2/1 | - | Trojan Mining Station |
| 9 | `BONUS_HZ_TROJAN_SWARM` Trojan Swarm | OUTER | Self-Replicating Machines x148 (121) | 1100; 3-4 / 2-3 / 2-3 | 0/3/1 | - | Trojan Mining Station |
| 10 | `BONUS_HZ_CENTAUR_PLANETOID` Centaur Planetoid | OUTER | Kuiper Belt Exploration x139 (112) | 1100; 3-4 / 2-3 / 2-3 | 1/1/1 | +1 health | Volatile Extraction Rig |
| 11 | `BONUS_HZ_JUPITER_FAMILY_COMET` Jupiter-Family Comet | OUTER | Fusion Spacecraft x153 (126) | 1100; 3-4 / 2-3 / 2-3 | 1/1/1 | +1 health | Volatile Extraction Rig |
| 12 | `BONUS_HZ_SCATTERED_DISC_OBJECT` Scattered-Disc Object | TNO | Planet Scouting x157 (130) | 220; 3-4 / 2-3 / 4-5 | 1/2/0 | - | Ice Dwarf Station |
| 13 | `BONUS_HZ_GRAVITATIONAL_FOCUS` Gravitational Focus | TNO | Gravitational Lensing x156 (129) | 650; 1-2 / 1-2 / 2-3 | 0/0/4 | +1 happiness | Focal Station |
| 14 | `BONUS_HZ_HELIOPAUSE` Heliopause | TNO | Interstellar Precursors x147 (120) | 260; 3-4 / 2-3 / 3-4 | 0/0/3 | +1 happiness | Heliopause Station |

Eras: Nanotech 3, Transhuman 8, Stellar 3; near-Earth 4, inner 4 (+ corridor), outer 3 (+ corridor), beyond Neptune 3.
`iUniqueRange` 3 for the broad ones, 6 for the rare ones (1, 8, 13) - Stage 2 tunes T and ranges with a copy of the
simulator.

### 8.3 The 10 improvements (`IMPROVEMENT_HZ_*`, one build each, merged onto Solarsail / Magsail / Nano workers)

Valid ONLY through `BonusTypeStructs` (`bBonusMakesValid 1`, `bBonusTrade 1`) - no `TerrainMakesValids`, no map
categories, no `bOutsideBorders` (an unowned plot cannot be extracted anyway: `isBonusExtracted` needs the owner's
team), no upgrade chain (TechYieldChanges rungs instead), build `iTime` < 10000, gold cost in the live 200-900 range,
build tech = improvement tech = the earliest reveal tech of its resources.

| improvement | resources | tech |
|---|---|---|
| Geostationary Platform | 1 | x128 |
| Lagrange Depot | 2 | x125 |
| Capture Rig | 3 | x125 |
| Salvage Tender | 4 | x146 |
| Corridor Beacon | 5 | x141 |
| Volatile Extraction Rig | 6, 7, 10, 11 | x139 |
| Trojan Mining Station | 8, 9 | x142 |
| Ice Dwarf Station | 12 | x157 |
| Focal Station | 13 | x156 |
| Heliopause Station | 14 | x147 |

Ten, not twelve: a separate rig for every comet would be a renamed copy. **Yield rule** (my proposal): at every
column from the improvement's tech to Kardashev Ascension, improvement + resource tile is worth (10 F + 8 P + 6 C)
at least the best live improvement of that terrain (orbit: Space Station LV3; cislunar: Space Solar Array; inner:
Mirror Swarm / Arcology Moon; outer / TNO: Concentrator / Arcology Moon - OT's tables) and at most 25 percent above,
reached by a base plus rungs on the same techs as the live ladders; improvement food 0-2. This keeps (b) of 3.4 from
ever being a loss and removes any AI-side flip. `verify_br.py` will compute it.

### 8.4 The 14 buildings (one per resource; `RawVicinityBonus`; no `ExtraFreeBonuses` - making resources is BI's)

Technology = the reveal tech, cost = `rule_REG` at its cost_col; ordinary building shape of section 5. Category:
near-Earth resources `MAPCATEGORY_CISLUNAR` alone; corridor both; the rest `MAPCATEGORY_SOLAR_SYSTEM` alone.

| resource | Type idea / name | one-line effect (inside section 5) |
|---|---|---|
| Geostationary Arc | `BUILDING_HZ_GEOSTATIONARY_SLOT_EXCHANGE` Geostationary Slot Exchange | +25 gold, +10 research |
| Lagrange Point | `BUILDING_HZ_LIBRATION_POINT_EXCHANGE` Libration Point Exchange | +8 production, +15 gold |
| Minimoon | `BUILDING_HZ_MINIMOON_ORE_WORKS` Minimoon Ore Works | +10 production, 1 engineer slot |
| Graveyard Orbit | `BUILDING_HZ_DERELICT_HERITAGE_SURVEY` Derelict Heritage Survey | +20 culture, +10 research, +2 happiness (Vanguard 1, the oldest object still in orbit) |
| Low-Energy Corridor | `BUILDING_HZ_TRANSFER_WINDOW_OFFICE` Transfer Window Office | +35 gold, trade-route modifier +3 percent (Strategy names the trajectory-route condition) |
| Extinct Comet | `BUILDING_HZ_COMET_WATER_WORKS` Comet Water Works | +6 food, +2 health |
| Carbonaceous Asteroid | `BUILDING_HZ_CARBON_FEEDSTOCK_WORKS` Carbon Feedstock Works | +15 production |
| Earth Trojan | `BUILDING_HZ_TROJAN_WAYSTATION` Trojan Waystation | +20 research, +10 gold, 1 scientist slot |
| Trojan Swarm | `BUILDING_HZ_TROJAN_ASSAY_OFFICE` Trojan Assay Office | +30 gold, +10 research (not production: the live Deep Space Jovian Trojan Mine has that) |
| Centaur Planetoid | `BUILDING_HZ_CENTAUR_ICE_DEPOT` Centaur Ice Depot | +5 food, +5 production, +2 health |
| Jupiter-Family Comet | `BUILDING_HZ_COMET_PROPELLANT_YARD` Comet Propellant Yard | +15 production, space production +3 percent |
| Scattered-Disc Object | `BUILDING_HZ_CRYOVOLATILE_WORKS` Cryovolatile Works | +20 production, +2 health |
| Gravitational Focus | `BUILDING_HZ_FOCAL_RELAY_EXCHANGE` Focal Relay Exchange | +45 research, +15 espionage (Maccone's case for lens-relayed communication, not a telescope) |
| Heliopause | `BUILDING_HZ_HELIOPAUSE_WATCH` Heliopause Watch | +30 research, +10 culture, +2 happiness |

Food over the batch: 11 (cap 10 per building). The resources' empire-wide effects: 4 x +1 health, 2 x +1 happiness.

### 8.5 Sources to verify in Stage 2 (rule 9)
Clarke 1945 (Wireless World, GEO relays); Glaser 1968 (Science, power satellite); O'Neill 1974 (Physics Today, L5);
minimoons 2006 RH120 / 2020 CD3 / 2024 PT5; graveyard orbit (IADC disposal guideline) and Vanguard 1 (1958); Lo and
Ross, Interplanetary Transport Network (Lo 2002; Ross, American Scientist 2006); extinct comets; Hayabusa2 (Ryugu,
2020) and OSIRIS-REx (Bennu, 2023); Earth Trojans 2010 TK7 (WISE) and 2020 XL5; Lucy (launched 2021); Chiron (Kowal
1977); Rosetta at 67P (2014); Eris (2005); Eshleman 1979 (Science) and Maccone's FOCAL; Voyager 1 (2012) and Voyager 2
(2018) at the heliopause; the Interstellar Probe study (Johns Hopkins APL). Each will be fetched before its text is
written.

## 9. Must be seen in the game later (round 8's tests own it now)

| id | test | pass |
|---|---|---|
| BR-G1 | load with the batch | no XML error; 14 bonuses are map bonuses; `xml.log` clean; art defines resolve |
| BR-G2 | glyphs in row 13 (negative index) in both font sizes: city resource bar, pedia list, a help line | the 14 signs show; no live sign moved |
| BR-G3 | new Sol maps, Duel and Standard, 3 seeds | copies in the simulated range; none on a body or on Earth; P2K space resources unchanged |
| BR-G4 | pictures: each resource alone, with its improvement, on an asteroid-feature plot, default zoom and close | no slab, nothing hidden inside the asteroid model, readable on black |
| BR-G5 | improvement + trajectory route | `hasBonus` in the city; AI / automated worker builds ours on a resource plot, nothing of ours elsewhere; an array on a resource plot is replaced (expected) |
| BR-G6 | a building | buildable only with the resource on an owned radius plot; disabled after `setBonusType(-1)` |
| BR-G7 | the player's save | the round-9 question comes once (or not, if round 7's is still pending - then round 7's places ours too); copies as specified; turn time unchanged |

## 10. Open questions (each with my recommendation)

* **Q-A Glyphs.** Own glyphs in row 13 (indices -100 ... -87, 14 cells; needs the tools agent to let `font_plan`
  accept -100 ... -76, and test BR-G2), or share live glyphs (no core-file change). *Recommend: row 13, with sharing
  as the automatic fallback if BR-G2 fails.*
* **Q-B Player's game placement.** Engine-uniform (about 30 copies over all space, most in unowned space), or prefer
  plots inside an existing city radius? *Recommend: engine-uniform, unimproved plots first, exactly round 7's rules
  with the BR list and a new trigger - fair to the AI and identical to a new map.*
* **Q-C Seed changes** of 8.1 (Minimoon, Graveyard Orbit, Extinct Comet, Low-Energy Corridor, Earth Trojan; no Ring
  Ice, no Interstellar Visitor). *Recommend: accept.*
* **Q-D Improvement yields.** Parity rule of 8.3 (never a loss against the live best tile, at most +25 percent).
  *Recommend: accept; the alternative "modest yields" would let the ×5 rule make AI workers wreck good arrays.*
* **Q-E Orbit ring.** Two resources (Geostationary Arc, Graveyard Orbit) stand on the impassable ORBIT ring: buildable
  by our three workers (they move through impassable terrain), connectable only by solar trajectory (x141).
  *Recommend: accept; the buildings use RawVicinity.*
* **Q-F Improvement food.** Guide 6.8 caps the RESOURCE's food at 1; I propose improvement food 0-2.
  *Recommend: accept (live space improvements go to 26).*
* **Q-G Round 8's pack workers** (Swarm Rigger, Belt Prospector) stay without our builds (decision 1 allows merges on
  the three space workers only). *Recommend: accept; note for a later round.*
* **Q-H Simulator.** Run a copy of `sim_bonus.py` from `staging\BR\_work` (inputs read from round 7's folder, output
  in mine; 12 Standard + 12 Duel maps, single core, about 2 minutes). *Recommend: yes, in Stage 2.*
