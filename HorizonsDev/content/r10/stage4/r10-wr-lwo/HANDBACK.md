# Round 10 "Strata" - batches GL, GW, GO (agent r10-wr-lwo) - hand-back

STATUS: DONE 2026-11-16 (staged, validated, NOT installed). Restarted once after a usage-limit stop; nothing had been
written before the stop.

## 1. What is made

20 new complementary improvements (GL 13, GW 5, GO 2), each with its build, art define, builders and texts.

| batch | file (under `HZ\staging\<B>\`) | content |
|---|---|---|
| GL | `Modules\Horizons\Horizons_GL_CIV4ImprovementInfos.xml` | 13 Types: Apiary, Wayside Shrine, Terraces, Qanat, Hedgerows, Shelterbelt, Wayside Inn, Pumpjack, Broadcast Mast, Centre-Pivot Irrigation, Seismic Survey Station, Rectenna Field, Carbon-Capture Array |
| GL | `Modules\Horizons\Horizons_GL_CIV4BuildInfos.xml` | 13 builds (`BUILD_HZ_<key>`) |
| GL | `Modules\Horizons\Horizons_GL_CIV4ArtDefines_Improvement.xml` | 13 art defines (fallback live models, section 3.4) |
| GL | `Modules\Horizons\zDepend_Horizons_GL_CIV4UnitInfos.xml` | 30 unit merge entries (26 farm builders, + the 4 colony workers for the Rectenna) |
| GL | `XML\GameText\Modules\Horizons\Horizons_GL_CIV4GameText.xml` | 39 texts (name, Civilopedia, build name x 13) |
| GW | the same five files `Horizons_GW_*` / `zDepend_Horizons_GW_*` | 5 Types: Navigation Buoy, Artificial Reef, Offshore Wind Farm, Floating Solar, Wave-Energy Converter; 5 builds; 5 unit entries (the 5 Tide-Mill boats); 15 texts |
| GO | the same five files `Horizons_GO_*` / `zDepend_Horizons_GO_*` | 2 Types: Propellant Depot, Laser Relay Station; 2 builds; 3 unit entries (Solarsail, Magsail, Nanoworker); 6 texts |
| all | `art_<B>.tsv` | the models still to make (plan section 7 ids) with the fallback in use, and one button per Type to paint |

Every Type: `bSecondaryLayer 1`, its `LandUseMarks` / `RefusedLandUseMarks` from the table, `iAdvancedStartCost -1`,
tags in the schema order of core1's `C2C_CIV4TerrainSchema.xml`. Every build: `EntityEvent ENTITY_EVENT_BUILD`,
`bKill 0`, no `ObsoleteTech`, `iTime` < 10000; `FeatureStructs` only on Terraces and Centre Pivot (verbatim copy of
the live `BUILD_FARM` block, 34 entries / 32 removing) and the Rectenna Field (copy of `BUILD_SOLAR_PANELS`, 35 / 32).
Unit merge entries: `Type`, `Builds`, `FormationType FORMATION_TYPE_DEFAULT` only - every builder was checked for the
other tags a sparse merge loses (CivilizationNames, ExtraHoverText, iAttack/iDefenseCombatModifier): none has one.

**Regenerate** (from `HZ`; all read-only towards the game):

    python staging\GL\_work\lwo_live.py        (only when the installed game changed: rebuilds _work\live_lwo.json)
    python staging\GL\_work\gen_lwo.py         (writes GL, GW and GO; --check = verify only, write nothing)
    python staging\GL\_work\verify_lwo.py      (the checker, section 4)

`staging\GW\_work\gen_gw.py` and `staging\GO\_work\gen_go.py` only run `gen_lwo.py` (one table, one live index for
the three batches). Sources: numbers = `R10\CONTENT_R10.tsv` rows of GL / GW / GO, parsed (the generator refuses a
row whose built yields + technology lines differ from its "every technology" column, an unknown technology /
terrain / feature / resource / route / property / unit, a mark outside the 16, an edge to a non-complementary Type);
live facts = `_work\live_lwo.json`; texts beyond the table = `_work\lwo_texts.py`; art fallbacks = `ART` in
`gen_lwo.py`. Switch `PAINTED_BUTTONS = True` in `gen_lwo.py` when the 20 `hz_impr_<key>.dds` buttons exist.

## 2. DLL check of the "other effects" (rc1 source tree)

Read in the patched tree of `rebuilt8-rc1` (`scratchpad\c2cbuild8core\Sources`, the copy that built rc1 at 21:36,
log `build8rc1_FinalRelease.log` "exit=0"; = canonical + 7g + core1 + core2 + ai + gfx). Line numbers are of that copy.
Question for each: does it work when the improvement is a COMPLEMENTARY layer?

| effect (tag) | used by | where | works as a layer? |
|---|---|---|---|
| `YieldChanges`, `TechYieldChanges`, `IrrigatedYieldChange`, `RouteYieldChanges`, bonus `YieldChanges` | all | `CvPlot::calculateYield` 9704-9713 adds `calculateImprovementYieldChange(layer)` (9515-9589: base, irrigated if `isIrrigationAvailable()`, the tile's route, tech / civic / player, bonus) for each layer | YES. **Finding F1**: each layer's change is clamped at `-natureYield` (9588 `std::max(-iCurrYield, iYield)`), so the Carbon-Capture Array's -2 production only bites on a tile whose NATURE production is at least 2; it never takes production from the primary's yield. Kept as the table has it (the nearest effect that works is the same tag); the pedia says "never more than the ground itself yields". |
| `bCarriesIrrigation` (Terraces, Qanat, pivot) | L3 L4 L10 | `isPotentialIrrigation` 1904-1914 reads layers 1 and 2; `updateIrrigated` uses it; `changeImprovementInLayer` calls `updateIrrigated()` (7648) | YES (needs the team's irrigation technology, as for the Farm) |
| `bRequiresIrrigation` + `bNoFreshWater` (pivot) | L10 | `canHaveImprovement` 3062-3071: `isIrrigationAvailable()` = own irrigation OR fresh water OR an irrigated neighbour (1937-1942), and `bNoFreshWater` refuses fresh water | YES: with fresh water refused, only an irrigated neighbour or the tile's own irrigation (a carrying primary such as a Farm) makes it legal. Desert rule 3082-3088 (team can farm desert -> nature-yield minimum waived) applies too |
| `PrereqNatureYields` (Apiary) | L1 | 3116-3124 | YES (per Type, layer-independent) |
| `iCulture` / `iCultureRange` | L2 L9 O2 | `doCulture` 12156-12166 runs `doImprovementCulture` for the primary AND each layer; the push on placement 7594-7597 and on acquisition 6578-6580 also per layer | YES |
| `iVisibilityChange` (buoy) | W1 | `CvUnit::visibilityRange` 12000-12020: the BEST layer of the tile | YES, best layer (decision 13 G2); a buoy beside a primary with a better value adds nothing |
| `iDefenseModifier` (hedges) | L5 L6 | `CvPlot::defenseModifier` 4428-4446 + `getLayerDefense`: SUM of the layers, only for a defender in friendly territory (as the live tag) | YES |
| `iHealthPercent` | L5 L6 L13 | `CvCity::updateImprovementHealth` 19715-19750 loops every layer of every owned city plot; called from `changeImprovementInLayer` (7662) | YES |
| `PropertyManipulators` (pollution +/-) | L6 L8 L10 L13 W2 | `CvGameObjectPlot::foreachManipulator` (CvGameObject.cpp 733-737): primary, then each layer | YES |
| `iDiscoverRand` (survey, reef) | L11 W2 | `doBonusDiscovery` 758-830: `getLayerBonusDiscoverRand` (8435-8450) = the best (smallest) odds over the layers; needs the bonus's TechReveal and `canHaveBonus` on the tile | YES. **Finding F2**: discovery rolls on ANY owned improved tile, worked or not (762-765 return early only for a tile with no improvement AND not worked; unworked tiles try fewer bonuses per turn, 790); the plan says "worked". The texts say "can strike" without "worked". |
| `BonusTypeStructs` make-valid + trade + `iDepletionRand` (Pumpjack) | L8 | validity 3047-3056 (a traded make-valid bonus returns true before the invalidators); connection `isBonusExtracted` any layer (core2 step 6); depletion `getDepletingLayerImprovement` 8452 ff. | YES |
| `ImprovementUpgrade` + `iUpgradeTime` (hedges -> belt, survey -> Pumpjack) | L5 L11 | `doTurn` 715-726 -> `doComplementaryUpgrade` 8490 ff.: only on a WORKED tile, own timer per place, target through `canUpgradeImprovementInLayer` (its own rules + land use); time = the SOURCE's `iUpgradeTime` x speed x era (CvGame.cpp 3182-3194) | YES |
| `ImprovementPillage` (belt -> hedges, offshore wind -> Sea Mill) | L6 W3 | core2 step 7, `pillageImprovementInLayer`: a tagged target replaces in place, an untagged one empties the place | YES (both targets are complementary: Hedgerows here, Sea Mill tagged by GX) |
| `iUniqueRange` | L1 L2 L7 L11 O1 O2 W1 | `CvPlot::canBuild` 3404-3425: every layer of every plot in range, compared by `finalImprovementUpgrade` | YES, at BUILD time only (an upgrade never checks it: a survey that becomes a Pumpjack ignores spacing - harmless) |
| `iAirBombDefense` | L8 L9 L12 W3 W4 W5 | air bomb paths (CvUnit.cpp 8345, 25405, 26533): the newest complementary with a value > -1 is the target | YES |
| build `PrereqBonusTypes` (Rectenna) | L12 | `CvPlot::canBuild` 3378-3384: `isAdjacentPlotGroupConnectedBonus` for each; tag read CvInfos.cpp 12350 | YES (build time only, layer-independent) |
| `iPillageGold` | all | `CvGameUtils.doPillageGold` (Assets Python) reads the PRIMARY | NOT YET: the staged Python port `R10\engine\python\strata_py_patch.py` (ENGINE_RC1 section 3) fixes it; without it a pillaged layer pays the primary's gold, or errors on a tile with layers only |
| `Help`, `Strategy` on an improvement | - | read (CvInfos.cpp 178-179) but shown nowhere: `setImprovementHelp` has no line for them, the pedia shows only `getCivilopedia()` (`Assets\Python\Screens\Pedia\PediaImprovement.py` 394) | not written; the use of each Type is the second paragraph of its Civilopedia text |
| `bExtraterresial` (space Types) | O1 O2 | read only (CvImprovementInfo.cpp 750), no game rule uses it | written as the live space improvements and BR do (harmless) |

Nothing the plan asks for fails as a layer; F1 and F2 change only wording.

## 3. Where I left the plan, and why

1. **Builders: 26 / 22 / 6, not 27 / 23 / 7.** The plan's F27, M23 and T7 include `UNIT_STEAMPUNK_WORKER`, whose module
   does not load (`Assets\Modules\Alt_Timelines\MLF_CIV4ModularLoadingControls.xml`: `Steampunk` `bLoad 0`). A merge
   entry for a Type that does not exist would CREATE a unit with nothing but Builds, so it is left out (the
   generator prints a note per Type). If the Steampunk module is ever switched on, rerun `lwo_live.py` + `gen_lwo.py`.
2. **Listening Node builders: not in GO.** Batch GX (r10-wr-xs) writes `BUILD_LISTENING_NODE` for the three space
   workers (`staging\GX\Modules\Horizons\zDepend_Horizons_GX_CIV4UnitInfos.xml`, its hand-back section 1). GO keeps the
   switch `GO_EXTRA_BUILDS` empty; put the build back there only if GX drops it.
3. **Pedia first lines replaced for 11 Types** (`lwo_texts.FACT`), where the table's line claimed more than I can
   stand behind or a real named practice serves better: Hedgerows ("stock-proof in three years" -> laid hedges and the
   Normandy bocage of 1944), Shelterbelt (+ the US Great Plains shelterbelt 1935-1942), Qanat ("without losing a drop"
   -> "loses little"; + Iran's qanats still flowing after two thousand years), Terraces (+ the Philippine Cordilleras
   and the Inca andenes), Centre Pivot (+ Frank Zybach's 1952 patent), Seismic Survey (thumper -> vibrator trucks, a
   1950s oil-industry method), Artificial Reef ("in five years the fish cannot tell" -> "within a few years crusted
   with life"), Offshore Wind (stronger, steadier wind at sea; "blades longer than a football pitch" kept only for the
   largest), Wave Converter (+ Pelamis off Portugal, 2008), Propellant Depot ("leaves the ground with half the mass" ->
   "need not lift all its fuel at once"), Laser Relay (invented "whoever keeps the relays" -> NASA's LCRD, 2021).
   The other 9 first lines are the table's. Every Type has a second paragraph with its game rules (`lwo_texts.USE`).
4. **No Help / Strategy keys**: the game shows neither for improvements (section 2, last rows).
5. **Build names** in the round-9 link form `Build a [LINK=IMPROVEMENT_HZ_X]Name[\LINK]` (as BR, installed, and GS),
   instead of the plan's plain "Build a/an <name>"; no article for Terraces, Hedgerows, Centre-Pivot Irrigation,
   Floating Solar.
6. **Numbers**: none changed. All yields, technologies, costs, times, marks, ranges and effect values are the table's.
7. **Text file name**: `Horizons_GL_CIV4GameText.xml` is also the name of core2's TEST text file
   (`R10\engine\core2\xml\Horizons_GL_CIV4GameText.xml`, the DLL's keys). Decision 24 has the text writer merge those
   keys into `Horizons_GE_CIV4GameText.xml`; until that is done the two must not be installed together (one would
   overwrite the other). My file follows the pack's batch naming and holds only GL keys.

### 3.4 Art: every model and button is a FALLBACK for now

| Type | plan model | fallback NIF (donor art define) | scale | button reused from |
|---|---|---|---|---|
| Apiary | D1 | Camp.nif (HUNTING_CAMP) | 0.5 | PASTURE |
| Wayside Shrine | E3 | LostCiv1/oldtemple.nif (ANCIENT_TEMPLE) | 0.3 | ANCIENT_TEMPLE |
| Terraces | D2 | Farm/an_eu_farm01.nif (FARM) | 1.0 | FARM |
| Qanat | D6 | Windtrap/Windtrap.nif (WINDTRAP) | 0.6 | GROUNDWATER_WELL |
| Hedgerows | D3 | New Forest/new forest.nif (YOUNG_FOREST) | 0.5 | TREEFARM |
| Shelterbelt | D4 | hybridforest/ForestPreserve.nif (TREEFARM) | 0.6 | HYBRID_FOREST |
| Wayside Inn | E4 | Cottage.nif (COTTAGE) | 0.7 | COTTAGE |
| Pumpjack | E5 | OilWell.nif + kfm (HYDROCARBON_WELL) | 0.7 | HYDROCARBON_WELL |
| Broadcast Mast | live (plan) | RadioTower.nif (RADIO_TOWER) | 1.8 | RADIO_TOWER |
| Centre-Pivot Irrigation | D5 | greenhouse.nif (GREENHOUSE) | 0.6 | FARM |
| Seismic Survey Station | E6 | Workshop.nif (WORKSHOP) | 0.6 | WORKSHOP |
| Rectenna Field | A5 | Solar/soltown.nif (SOLAR_PANELS) | 1.0 | SPACE_SOLAR_PANELS |
| Carbon-Capture Array | E7 | condenser.nif (VERTICAL_FARM) | 0.6 | GEOTHERMAL_FACTORY |
| Navigation Buoy | C4 | Lighthouse.nif (LIGHTHOUSE) | 0.3 | LIGHTHOUSE |
| Artificial Reef | live (plan) | `Art/terrain/features/coral/coral.nif` (the Coral Reef feature's) | 0.25 | HZ_KELP_FARM |
| Offshore Wind Farm | live (plan) | windmill_mod.nif + kfm (SEA_MILL) | 1.0 | MODERN_WINDMILL |
| Floating Solar | C5 | Solar/soltown.nif (SOLAR_PANELS) | 0.8 | SOLAR_PANELS |
| Wave-Energy Converter | C6 | Tidal.nif (TIDAL_HARNESS) | 0.6 | TIDAL_HARNESS |
| Propellant Depot | B4 | Starbase.nif + kfm (HZ_LAGRANGE_DEPOT) | 0.2 | HZ_LAGRANGE_DEPOT |
| Laser Relay Station | B5 | radar/Radar.nif (RADAR_TOWER) | 0.45 | LISTENING_NODE |

Plan section 7's "marker stake" beside the reef's coral is not made (no live stake model). To paint: 20 buttons
`hz_impr_<key>` (rows in `art_<B>.tsv`). When a model is delivered, change its row in `ART` (NIF path, scale).

## 4. Validators

* My checker: `python staging\GL\_work\verify_lwo.py` (from `HZ`) -> **`ERRORS: 0  WARNINGS: 19`**. The 19 are all
  P2 (plan section 10 check 2): legal pairs of different families with the same home. Of them the plan's section 2
  already accepts: Apiary + Seismic Survey (CE), Shrine + Watermill (CN), Qanat + Groundwater Well, Qanat + Pivot (CW),
  Broadcast Mast + the three watchtowers and the Radar Tower (NW). **Not in the plan's list** (all uncommon, I
  changed nothing): Wayside Shrine + Archaeological Site / Fossil Dig Site / Hydro Dam (CN); Wayside Inn + the three
  watchtowers / Radar Tower (NW: only a human builds watchtowers); Broadcast Mast + Wayside Inn (NW, a hill with a road);
  Centre Pivot + Groundwater Well (CW, both water links); Carbon Capture + Pumpjack / Seismic Survey (CE; the AI never
  builds Carbon Capture). If the pictures show these overlaps, the cheapest fix is a mark (e.g. the inn refusing the
  lookout family is not possible - lookouts carry no mark - so move the inn's home to CN or the shrine's to CW).
  Checks P1 (edges complementary), P3 (marks among the 16), P4 (features removed only where the table says), X1-X4,
  U1: no finding.
* r10-wr-xs's validator: `python -I content\r10\stage4\r10-wr-xs\validate_r10.py` (from `HZ`; default = GX GS GL GW
  GO) -> **`ERRORS: 0, WARNINGS: 12`**, exit 0; "complementary Types in the model: 45 (23 staged as new); legal
  same-home pairs: 36 (14 accepted in plan section 2)". Its 12 WARNs are C2 pairs: the same as mine above, plus five
  it counts and I do not - Terraces + Space Solar Array / Solar Concentrator / Mirror Swarm (BAND) and Laser Relay +
  Windmill (NE), Broadcast Mast + Listening Node (NW). Those pair a hills-only Earth Type with a Type that stands only
  in open space or on the Moon: they cannot meet unless a space plot can be a hill (its "1-4 kinds of plain plot" is
  its wildcard for hills); I count them impossible. C4 lists my 20 builds as the table says (Terraces, Pivot,
  Rectenna 32 features removed; the rest none).

## 5. Install order and what a game test must look at

**Needs**: the DLL `rebuilt8` (without it the three layer tags are unknown and every Type is a plain primary), and the
three layer tags in `Assets\XML\Schema\C2C_CIV4TerrainSchema.xml` (GX's core patch `staging\GX\_work\apply_core_patch_gx.py`,
= core1's schema lines). **Order**: (1) rebuilt8; (2) GX (schema patch + merge entries: the WIND mark the Shelterbelt
refuses, the SEABED marks the Reef refuses, the SETTLEMENT / SOLAR / AIRSPACE marks the Rectenna refuses, the
Sea Mill -> Offshore Wind Farm edge, which NAMES my GW Type - so GX and GW go in the same install); (3) GS; (4) GL,
GW, GO; plus core1's option entry and the GE texts (the text batch). All in one `integrate.py install` once the tools
know the batches.

**Patch notes for shared tools (not done by me)**:
* `tools\integrate.py` / `art\build_art.py`: a round-10 batch slice with `GL GW GO` (r10-wr-xs asks for the same).
* `R10\engine\gfx\make_layer_lsystem.py` reads only `LAYERS_R10.tsv` and the LIVE `Assets` XML: my 20 Types are in
  neither. It needs the 20 rows (Type, home, family from `CONTENT_R10.tsv`, layer C) and the staged art defines
  (`staging\G?\Modules\Horizons\Horizons_G?_CIV4ArtDefines_Improvement.xml`), and the two homes CW (-4,0) and CE (4,0)
  (decision 24 item 1) - 6 of my Types live there.

**Game test (bench), per Type at least once**, after the load shows no XML error and no `Xml_MissingTypes.log` line:
1. Pedia: 20 entries, each with "Complementary", its land-use lines and the two paragraphs.
2. Builders: a Worker builds the Apiary / Shrine / Terraces / Qanat / hedges; an animal worker (not the plain Worker)
   the Wayside Inn; the Industrial Worker the Pumpjack / Mast / Pivot / Survey; the Modern Worker and a Lunar Worker
   the Rectenna; a Work Boat the buoy and reef; the Modern Work Boat the three late water Types; a Solarsail Worker
   the depot and relay.
3. Irrigation: a Qanat on a hill between a river and a dry plain lets a Farm be built on the plain; Terraces do the
   same on a hill; a Centre Pivot is refused beside a river or lake and allowed at the dry end of the chain.
4. Hedgerows under a Windmill do not become a Shelterbelt (the upgrade waits); elsewhere they do after 25 turns
   worked. Solar is refused on a hedged or terraced tile.
5. A worked Seismic Survey strikes a resource (odds 300 / 600 are high; on Snail many turns); on oil it becomes a
   Pumpjack in 5 turns. A Pumpjack on oil under a Farm connects the oil and the Farm stays.
6. Wayside Inn yield on the road, paved road, railroad and highway (0/0/1 off the road, up to 0/0/7).
7. Culture: a Shrine, Mast or Relay at the border moves it over unowned tiles within its range.
8. Buoy: a ship on it sees one tile farther. Reef: water pollution falls nearby. Floating Solar is refused on a lake
   with Fishing Boats. Sea Mill on a worked shelf tile becomes an Offshore Wind Farm (GX's edge).
9. Rectenna: refused without Beamed Power on a neighbouring network, built with it; refused beside solar.
10. Carbon Capture's -2 production on a tile with no nature production shows as 0 (finding F1).
11. Pillage of a layer pays its own gold only with `strata_py_patch.py` applied.
12. Pictures (E3 method): the fallback models at their homes, read at game zoom; then the AI counts of plan
    section 10 (Terraces, hedges, pivots).

## 5b. Follow-up 2026-11-16: the Rectenna Field model (A5) is in batch GL

* `gen_lwo.py` `MODELS = {'RECTENNA_FIELD': 'hz_impr_rectenna_field'}`: the generator byte-copies the maker's five
  files from `HZ\art3d\out\r10\hz_impr_rectenna_field\` (combined `.nif`, pieces `_sw.nif`, `_s.nif`, `_se.nif`, the
  `.dds`; not the png / preview / report) to `staging\GL\Assets\art\Terrain\Horizons\hz_impr_rectenna_field\` (round
  9's BR layout), then verifies the COPIES with the kit's `nifkit.verify` / `texkit.verify_dds`: all five pass
  (combined 900 tris, pieces 300 each, texture DXT5 256 x 256, 9 mips, found beside every NIF).
* Art define `ART_DEF_IMPROVEMENT_HZ_RECTENNA_FIELD` now names
  `Art/Terrain/Horizons/hz_impr_rectenna_field/hz_impr_rectenna_field.nif`, fScale 1.0, no KFM (the stand-in
  soltown.nif is gone); the button is still the live one. The plot-art file must name the three pieces (maker's
  hand-back `R10\stage4\r10-art-a\HANDBACK.md`, the productions table) - shared tool, not mine.
* `verify_lwo.py` gained X5: a pack model named by an art define must be staged with its three pieces and texture.
* Validators after the change: `verify_lwo.py` ERRORS 0 WARNINGS 19; `validate_r10.py` ERRORS 0, WARNINGS 12, exit 0
  (both unchanged). The tools' gather step must carry `staging\GL\Assets\art` (as for BR).

## 5c. Follow-up: five works models (E3-E7) in batch GL

`MODELS` now also holds Wayside Shrine, Wayside Inn, Pumpjack, Seismic Survey Station, Carbon-Capture Array
(`hz_impr_<key>`, maker's hand-back `R10\stage4\r10-art-e\HANDBACK.md` section 3). Compact models ship ONE nif and
its dds (BAND models also their three pieces: `model_files()`); the kit's stand-in `_button.dds` and the pngs are not
shipped. Art defines: `Art/Terrain/Horizons/hz_impr_<key>/hz_impr_<key>.nif`, fScale 1.0, no KFM (the Pumpjack's
stand-in OilWell.kfm is gone). All 10 copies byte-equal and verified by `nifkit.verify` / `texkit.verify_dds`.
`verify_lwo.py` X5 now also refuses a KFM on a delivered model. Validators: `verify_lwo.py` ERRORS 0 WARNINGS 19;
`validate_r10.py` ERRORS 0, WARNINGS 8, exit 0. Still live stand-ins: the other 14 Types' models and all 20 buttons.

## 5d. Follow-up 2026-11-17 (decision 27): two display names changed, Types unchanged

`gen_lwo.py` `NAME`: IMPROVEMENT_HZ_APIARY -> **Bee Yard** (the beekeepers' word for a hive site), IMPROVEMENT_HZ_
ARTIFICIAL_REEF -> **Fish Haven** (the label sea charts print over an artificial reef); both appear in no live or
staged game text as a name (only in pedia prose). Builds "Build a [LINK]Bee Yard / Fish Haven[\LINK]"; pedia lines
say why (`lwo_texts.FACT`), the Bee Yard's use line says "No other bee yard". The table's `name` column still says
Apiary / Artificial Reef (please change CONTENT_R10.tsv). **Other writers' lines to change** (not edited by me):
`staging\GU\_work\r10_texts.py` 171 "keep apiaries" -> "keep bee yards"; GK regenerates its names from the XML
(`tools\gen_gk.py`; its staged lines 10, 18, 26, 50, 58 still show the old names until it is re-run).
Validators: `verify_lwo.py` ERRORS 0 WARNINGS 19; r10-wr-xs `validate_r10.py` ERRORS 0 WARNINGS 8;
`tools\validate_r10.py` on GX GW GS GL GO GE GU GK: ERRORS 0, WARNINGS 7 (part A 0 / 0, part B 7 same-home pairs).

## 5e. Follow-up 2026-11-17 (decision 37): offshore turbine in GW

`MODELS['OFFSHORE_WIND_FARM'] = 'hz_impr_offshore_turbine'` (art-a hand-back 0.2-0.4): nif + dds copied to
`staging\GW\Assets\art\Terrain\Horizons\hz_impr_offshore_turbine\` and verified (140 tris, DXT1 128); the art define
now names it, fScale 1.0, NO KFM (the live stand-in's turning animation is gone: the new model is static). The same run
re-copied the Rectenna's four NIFs (rebuilt by art-a 0.1, legs to -40; texture unchanged), verified. The Sea Mill's use
of the model is a LIVE Type: GX / `layer_models.tsv`, not staged by me. Validators: `verify_lwo.py` ERRORS 0
WARNINGS 19; `tools\validate_r10.py` on the eight batches ERRORS 0, WARNINGS 7 (part A 0 / 0).

## 5f. Follow-up 2026-11-17: art paths resolved (Propellant Depot report)

New `_work\lwo_art_resolve.py` looks where the game does: staged G* Assets, mod loose, mod FPKs (C2C0-3, C2CPatch0),
BtS / Warlords / base loose `Assets`, base `Art0.FPK`. All 24 NIF / KFM paths of GL / GW / GO resolve. **The Depot's
`Art/Units/FinalFrontier_Starbase/Starbase.nif` and `.kfm` EXIST**: loose in Beyond the Sword's own
`<BtS>\Assets\Art\Units\FinalFrontier_Starbase\` (119,727 / 1,765 bytes, 2022, the Final Frontier art; the live
habitats of round 3 use the same files and draw in the game) - the gfx scan (ENGINE_GFX_BUILD 4, "52 models named:
48 found") checked only FPKs and staging, not BtS's loose folder; so no change to GO. `verify_lwo.py` gained X6 (every
NIF / KFM resolves). Validators: `verify_lwo.py` ERRORS 0 WARNINGS 19; `tools\validate_r10.py` on the eight
batches ERRORS 0, WARNINGS 7.

## 6. What I could not do

* No game run, no install (the brief forbids both).
* The new models and buttons do not exist yet: the batches use live models and buttons (section 3.4).
* The plot-art productions for my Types (shared tool, patch note in section 5).
* Whether a space plot can ever be a hill (decides 4 of r10-wr-xs's 12 warnings) I did not settle.
