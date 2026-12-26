# Batch KS - Sol terraforming (round 12 "Worldwright", Act I) - author notes (r12-ks, 2026-12-01)

Staged only (`HZ\staging\KS`); nothing under `Assets`, no game run. Generator `_work\gen_ks.py` (`--check`: 0 problems).
Engine line numbers: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14\Sources` (the installed rebuilt14) unless said.

## 0. Second pass (2026-12-01 evening, coordinator's message; DECISIONS_R12 15)

1. **The Coming Martian Spring now sits on `TECH_HZ_SOLAR_GEOENGINEERING` (grid 147, cost column 107): iCost 34,520.**
   A project has one `TechPrereq`; the AND is the tree's: Solar Geoengineering requires Albedo Modification in the
   r12 weave (`TECH_PLAN_R12.tsv`: and-list `TECH_HZ_ALBEDO_MODIFICATION`), so the project needs both. Deviation 1
   below is withdrawn for this project.
2. **Albedo Modification's own unlock: the world project Darkening the Polar Caps** (`PROJECT_HZ_DARK_POLAR_CAPS`,
   grid 118, cost column 85, 13,480, Earth cities, +2 percent research; in the process an M1 accelerator +25 once the thaw
   runs). True to the 1973 papers: Sagan's Icarus note proposed 1-10 billion tonnes of low-albedo material on the
   permanent polar caps over a century, or a dark plant on the polar snow (NASA NTRS abstract, fetched; factcheck), and
   Burns and Harwit published their more-habitable-Mars paper the same year. No ordinary building; a modest study.
   Two new art rows (icon, splash).
3. **Map size.** The map script's size table (`PrivateMaps\C2C_Sol.py` `getGridSize`, lines 64-87) gives Giant = 41
   cells x 4 = **164 x 164** (since 2026-11-17, `mapfix\v2\CHANGES.md` line 37), and the bench measured 164 x 164 on a copy
   of the player's save (BENCH_PROBES_R12 line 180, run r12_m1). **200 x 200 is the Giant of the OLD ladder** (revisions
   2-3 until 2026-11-17, 50 cells; `mapfix\v2\CHANGES.md` line 56, `v3\CHANGES.md` line 61), still quoted in older papers
   (ENGINE_MAP_EARTH 238, ENGINE_MAP_AIPERF 313) and memory notes. For reference, today's script at 200 x 200 would give
   Mars 145 (20 ice), Moon 129, Venus 97 plots. **The process no longer depends on it:** `process_for_KP.tsv` gives each
   stage a TARGET_TURNS (Snail turns for the whole body at base rate: Mars 75 / 150 / 225, Moon 80 / 160 / 240, Venus
   65 / 130 / 195) and a MIN_MILLI (1 plot per 10 / 20 / 30 turns at the least); KP counts the stage's plots N in the
   running game when the stage starts (row N_COUNT, stored under `KS_TERRAFORM_N`) and derives base_milli = max(MIN_MILLI,
   1000 x N // TARGET_TURNS) (row RATE_FROM_PLOTS); speed and accelerators as before. Columns unchanged; new rows only;
   a `change` row at the top of the table says what changed; BASE_MILLI rows stay as the Giant reference.
4. **Undoing a stage by hand** is the player's business (accepted): the three builds now carry a `<Help>` line (shown in
   the action hover, `CvDLLWidgetData.cpp` 3387-3389) - Thaw Ground and Roof a Vale say they replace what grows there.
5. **Validator re-run:** still 47 errors / 69 warnings, none a KS fault - see section 8 (KT's technologies are not
   staged as XML under `staging\KT`; they live in the weave output `content\r12\weave\out\Horizons_TX_CIV4TechInfos.xml`,
   which the validator does not read).

## 1. What was built

| file | content |
|---|---|
| `Modules\Horizons\Horizons_KS_CIV4FeatureInfos.xml` | 7 stage features (table below) |
| `Modules\Horizons\Horizons_KS_CIV4ArtDefines_Feature.xml` | their art defines, stand-in models of the live game |
| `Modules\Horizons\Horizons_KS_CIV4ProjectInfo.xml` | 8 world projects (`iMaxGlobalInstances 1`; Darkening the Polar Caps added in the second pass) |
| `Modules\Horizons\Horizons_KS_CIV4ImprovementInfos.xml` | 3 placeholder improvements (never placed) |
| `Modules\Horizons\Horizons_KS_CIV4BuildInfos.xml` | 3 hand builds (live `FeatureChange` tag) |
| `Modules\Horizons\zDepend_Horizons_KS_CIV4UnitInfos.xml` | merge: the builds onto Martian Worker, Lunar Worker, Telerobotic Rover (FormationType restated) |
| `XML\GameText\Modules\Horizons\Horizons_KS_CIV4GameText.xml` | 47 texts (names, 15 pedias of 60-120 words, 8 strategies, 3 build help lines) |
| `art_KS.tsv` (= `_work\art_KS.tsv`) | 30 picture requests: 7 feature icons (also the build buttons) + 7 feature MODELS, 7 project icons + 7 splashes |
| `_work\table_KS.tsv` | the final table, one row per item |
| `_work\process_for_KP.tsv` | the paced process as data for batch KP (section 4) |
| `_work\factcheck_KS.md` | every fact of the texts against a fetched source |
| `_work\count_bodies.py`, `body_counts.tsv` | the body plot counts, by running the map script's own geometry |
| `_work\live_ks.py`, `chk_*.py` | read-only lookups behind the findings below |

| feature (Type FEATURE_HZ_...) | stage | adds F/P/C | plot then | terrains |
|---|---|---|---|---|
| THAW_FIELDS | Mars 1 | 0/0/1 | 0/0/3 | the 6 non-ice Martian terrains |
| LICHEN_FIELDS | Mars 2 | 1/0/0, iHealthPercent 10 | 1/0/2 = Green Mars | same |
| ROOFED_VALES | Moon 1 | 0/0/1 | 0/0/3 | the 5 lunar terrains |
| LUNAR_HEATH | Moon 2 | 1/0/0, iHealthPercent 10 | 1/0/2 = Green Moon | same |
| COOLING_CRUST | Venus 1 | 0/1/0 | 0/1/2 | the 3 Venus terrains |
| CARBON_SNOWFIELDS | Venus 2 | 0/2/0 | 0/2/2 | same |
| TEMPERATE_BASINS | Venus 3 (end) | 1/2/1, iHealthPercent 10 | 1/2/3 | same |

All: `iAppearance -1`, growth / disappearance at their default 0, `iPopDestroys 1`, movement / defence / sight 0, no
`bNoImprovement`, no `bNoCity`, no `bNoBonus`, no `_PLATY_`. Not valid on the green terrains (section 4, HOUSEKEEP).

| project (PROJECT_HZ_...) | plan | technology (grid col, cost col) | iCost | own effect (AI value) | needs (AnyonePrereqProject) | cities |
|---|---|---|---|---|---|---|
| LIFE_DETECTION_SURVEY | G0, the gate | Planetary Quarantine (122, 87) | 14,760 | +1 happiness | - | Earth, cislunar, Sol, Moon, Mars |
| GRAND_SURVEY_INNER_PLANETS | S0 | Comparative Planetology (117, 85) | 13,480 | +3 percent research | - | Earth |
| DARK_POLAR_CAPS | A0 (second pass) | Albedo Modification (118, 85) | 13,480 | +2 percent research; M1 accelerator +25 | - | Earth |
| COMING_MARTIAN_SPRING | P1 | Solar Geoengineering (147, 107; it requires Albedo Modification) | 34,520 | +1 health | Life Detection Survey | Earth, Mars, Sol |
| ECOPOIESIS_TRIALS | P2 | Soil Genesis (163, 121) | 60,040 | +1 health, +1 world health | Coming Martian Spring | Earth, Mars, Sol |
| LUNAR_WORLDHOUSE | P3 | Paraterraforming (live, 168, 124) | 67,240 | +1 happiness | Life Detection Survey | Earth, Moon, cislunar |
| SKY_FOR_THE_MOON | P4 | Artificial Lunar Atmosphere (170, 126) | 72,840 | +1 happiness, +1 world happiness | Lunar Worldhouse | Earth, Moon, cislunar |
| GREAT_FREEZE_OUT | P5 | Atmospheric Freeze-Out (171, 127) | 75,640 | +1 health, -5 percent maintenance | Life Detection Survey | Earth, Venus, Sol |

Cost = 8 x the house REG cost at the technology's cost column (batch JB's rule; `TECH_PLAN_R12.tsv`, `cost_columns.tsv`,
`cost_levels_r8.tsv`). `AnyonePrereqProject` is enforced by `CvPlayer::canCreate` (`CvPlayer.cpp` 7010-7012).

| build (BUILD_HZ_...) | technology | time / gold | Snail turns (rate 500 / 400) | legal on | units |
|---|---|---|---|---|---|
| THAW_GROUND -> Thaw Fields | Solid-State Greenhouse (162) | 1500 / 30 | 25 | 6 non-ice Martian terrains (placeholder THAW_WORKS) | Martian Worker |
| SOW_LICHEN -> Lichen Fields | Soil Genesis (163) | 2000 / 30 | 34 | plots with Thaw Fields (`bRequiresFeature` + `FeatureMakesValids`) | Martian Worker |
| ROOF_A_VALE -> Roofed Vales | Paraterraforming (168) | 2000 / 30 | 34 / 42 | 5 lunar terrains | Lunar Worker, Telerobotic Rover |

Hot keys Alt+Ctrl+H / L / O (O because KB_V is not an identifier the validator knows; no live build uses it).

## 2. Engine findings (what must not happen, and what I checked)

1. **Features never block or delete the live space improvements.** `CvPlot::canHaveImprovement` (`CvPlot.cpp` 2978-2982)
   refuses an improvement under a feature only when the feature has `bNoImprovement`; ours have none. No live Martian,
   lunar or Venus improvement or layer has `bRequiresFeature` or `FeatureMakesValids` (`chk_impr.py` -> `impr_space.txt`,
   33 improvements: Martian Mine / Farm, Lunar Base / Outpost / Mine / Arcology, colony habitats, hydroponics, solar
   array, rectenna, Venus Surface Mine, Aerial Farm, Aerostat Habitat, Rodwell, Regolith Brickworks and round 8's 9
   green-world improvements). Placing or replacing a feature runs no removal: `setFeatureType` (7085-7234) drops a
   `bRequiresFeature` primary and runs `removeInvalidComplementaries(true)` ONLY when the plot ends with NO feature
   (7208-7220), and that only removes layers that require a feature (8218-8233) - none on Sol bodies. So no stage, and no
   switch, removes an improvement or a round-10 layer.
2. **Round 10's layers block `canHaveFeature`, not the feature.** `CvPlot::canHaveFeature` (5480-5495) refuses any plot
   whose primary improvement or a layer does not list the feature in `FeatureMakesValids` - i.e. every worked plot. The
   process must therefore never ask `canHaveFeature`; `setFeatureType` itself checks nothing. Written into the KP table
   (row CANDIDATE_BASE). A city founded on a stage plot clears the feature (`iPopDestroys 1`, `CvCity.cpp` 325-329);
   `bNoCity` would have forbidden founding there (`CvPlayer.cpp` 6358) and is not set.
3. **The terrain switch re-tests nothing** (`setTerrainType`, 7021-7067), so the process must not switch a plot whose
   improvement is not valid on the green terrain: today `IMPROVEMENT_HZ_RODWELL` (Martian Ice, Permafrost) and
   `IMPROVEMENT_HZ_REGOLITH_BRICKWORKS` (Martian Desert, Dunes); every other live space improvement lists the green
   terrain. Rule SKIP_IMPROVEMENT. A bonus is not removed by a terrain change, but no live bonus lists a green terrain
   (`chk_bonus.py`: 7 bonuses stand on Martian / lunar terrains), so the switch skips bonus plots (SKIP_BONUS). A
   feature does not block a bonus in C2C (`canHaveBonus`: terrain OR feature-terrain), so stages 1-2 need no bonus rule.
4. **Hand builds.** A FeatureChange build is legal where its placeholder is (`canBuild` 3386-3395 ->
   `canHaveImprovement`), refuses only the same feature (3544-3553), never places the placeholder (11335-11341). Lunar
   craters and every natural wonder carry `bNoImprovement`, so no hand build can overwrite them.
   *Limitation:* nothing in XML stops a human from running Thaw Ground on Lichen Fields (or Roof a Vale on Lunar Heath)
   and so setting a plot one stage back; Python is not asked for non-bonus builds (`CvPlot::canBuildFromPython`
   3271-3275, the Horizons perf patch). Harmless (the process re-advances the plot), not preventable without engine work.
5. **The AI and the hand builds under rebuilt15.** The EARTHAI hook values every map work for AI players
   (`apply_patches15earthai.py`: `hzIsMapWork` includes FeatureChange; potential rule = the feature's yield sum must rise).
   Thaw Ground and Roof a Vale (sum 0 -> 1) can therefore be chosen by AI workers where they beat the improvement winner
   after the time divisor (1 + 1500/500); Sow Lichen never (sum 1 -> 1). Harmless (monotone yields). The plan's "AI: not
   chosen" holds for rebuilt14 and nearly holds for rebuilt15.
6. **AI value of the projects.** `CvCityAI::AI_projectValue` (`CvCityAI.cpp` 6312-6396) counts global / world happiness
   and health, commerce modifiers, tech share, victory thresholds and `PrereqProjects` - NOT the maintenance modifiers.
   So the Great Freeze-Out also gets +1 health (deviation 3). Our chains use `AnyonePrereqProject`, which the AI value
   does not see either (the follow-on bonus is only for `PrereqProjects`).
7. **A feature needs an art define.** `setFeatureType` reads `getArtInfo()->getNumVarieties()` (7094-7097) and
   `updateFeatureSymbol` `getArtInfo()->isRiverArt()` (11453); a missing define falls back to "ERROR", which no feature
   define has -> NULL (`CvArtFileMgr.cpp` 34-60). An art-less feature would crash at the first placement.

## 3. The look (decision per feature)

Options: (a) no model - impossible as such (finding 7); an art define whose `ModelFile` names a missing file draws
nothing as far as round 6 saw (a missing .nif is only logged in `resmgr.log`, ENGINE_FACTS_R6 summary), but that is
an untested trick and gives no visible stage, so not chosen. (c) a live feature's art as a stand-in - done TODAY for all
seven. (b) a small scatter of low objects - the REAL models requested for all seven. All entries are
`TILE_ART_TYPE_NONE` (one entity at the plot centre, `updateFeatureSymbol` 11452-11471; the tiling types are drawn by
the exe), like round 6's wonders. No plot-sized carpet: every model brief asks for scattered low objects with soft ends
(SKYLINE section E: a flat plot sheet shows as a slab). Green Mars / Green Moon themselves are the live terrains
(decision 5) - no feature art at all after the switch.

| feature | stand-in today (live model, scale) | requested model |
|---|---|---|
| Thaw Fields | Peat Bog `Bog/Bog.nif` 1.0 | 5-8 dark wet seeps and brine puddles with salt rims, soft decals |
| Lichen Fields | Sea Grass `seagrass/wheat.nif` 0.5 | 20-30 low lichen / crust rosettes on bare red soil |
| Roofed Vales | Biodome `Structures/Buildings/biodome/biodome.nif` 6.0 (a building model; the size at fScale 6 is UNVERIFIED) | 2-3 low glass roof spans on slender masts over a shallow valley, ends sloping to the ground |
| Lunar Heath | Very Tall Grass `sword_grass/wheat.nif` 0.5 | 15-25 moss cushions, sedge tussocks, dwarf shrubs on grey soil |
| Cooling Crust | dark rock form 3 0.5 | low dark basalt slabs with dull-red seams and steam wisps |
| Carbon Snowfields | polar rock form 2 0.5 | 3-5 low dry-ice drifts, a small quarry cut |
| Temperate Basins | Oasis `Oasis/Oasis.nif` 1.0 | a small sunken lake with reeds and terraced fields, the rest bare ochre |

Buttons: `Art/Interface/Buttons/Horizons/hz_feat_<name>.dds` from the icon rows (until painted: `--standins`). The
build buttons reuse their feature's icon. The placeholders reuse the live `ART_DEF_IMPROVEMENT_TERRAFORM_GRASS`
(validator part C: ok). The picture session judges stand-ins and models; `art3d\pack_models.py` would then rewrite the
art-define file's `ModelFile` lines (round 6's way) - the art agent decides the mechanism.

## 4. The paced process (for KP): `_work\process_for_KP.tsv`

Kinds of row: `global` (run point, speed scaling, cap, accumulators, budget, order of work, the "exists" tests, body
plots, ring order, candidate rule, placement, the switch, housekeeping, message, AI), `body` (terrains, green terrain,
Giant counts), `stage` (9 stages: FROM_FEATURE, FROM_TERRAINS, TO, TRIGGER, BASE_MILLI, SEEDS, EXTRA), `accel` (23
accelerators, +25 / +50 percent, cap 2.5), `skip` (8 rules), `estimate` (turns). Every Type in it is live (verified by
`gen_ks.py --check`) or a KS / KT Type.

**Body sizes, counted** (`count_bodies.py` runs `SolGeometry` of `PrivateMaps\C2C_Sol.py` for every grid; the player's
save is 164 x 164 = the Giant grid, BENCH_PROBES_R12 line 180): Mars 97 plots = 16 ice + 81 (Plains 26, Barren 23,
Rocky 11, Permafrost 11, Desert 6, Dunes 4); Moon 89 (Regolith 31, Mare 22, Highland 18, Rille 11, Dome 7; up to 5
craters); Venus 69. The plan's 95-140 / 85-130 / 65-95 were estimates; real stage plots after cities and natural wonders
are about 75 / 80 / 65.

**Rates kept as planned** (second pass: now expressed as TARGET_TURNS per stage and derived from the plots counted in the running game - section 0 item 3; the figures below are the Giant case) (1 plot per Snail turn, 1 per 2, 1 per 3): on Giant, the third stage of a body takes about
225 (Mars), 240 (Moon), 195 (Venus) Snail turns at base rate from its own start, 90-160 with every accelerator - and a
stage can never outrun the one before it, so a body takes a few hundred turns from its first project. Speed scaling:
x 600 / `iSpeedPercent` (live `CIV4GameSpeedInfo.xml`: Snail 600, Normal 100). The per-turn budget (40 feature + 15
terrain changes) only binds at fast speeds (Normal x 6); the worst case at Snail with every stage of three bodies at the
cap is 3 bodies x (1 + 1/2 + 1/3) x 2.5 = about 14 changes per turn (at most 2 of them terrain), inside it.

## 5. The Garden victory and the Super-Greenhouse Works

Round 8's Garden destiny step 3 "The Greening of Mars" is the marker `BUILDING_HZ_GARDEN_GREEN_MARS` with rule `green`,
checked on the map-scan turns (every fifth turn: `HzCrescendoData.py` 17 and 32, `HzCrescendo.py` 56 `HEAVY_PERIOD`).
`_ruleGreen` (`HzCrescendo.py` 344-357) wants the team to know the technology of `BUILD_TERRAFORM_MARS` (Planetary
Terraforming, 169) and to own at least max(`GREEN_MIN` 12, a quarter rounded up of all Martian land plots) plots of
`TERRAIN_GREEN_MARS` (`HzCrescendo.py` 48-49); `_greenCounts` (311-341) counts over the cached Martian plot list of
`_marsPlots` (278-299) and rebuilds it when a cached plot's terrain is no longer in `HzCrescendoData.MARS_TERRAINS`
(125-134, the 7 Martian terrains + Green Mars). KS adds no terrain: the stage features sit on Martian terrains and the
switch ends on `TERRAIN_GREEN_MARS`, which is in that list - the Garden count stays exact and never triggers a rescan. On
the Giant map Mars has 97 land plots (ice included, as the function counts them), so the step needs 25 green plots owned
by the team. Stage M3 (Terraformed Mars or The First Sowing) adds 1 green plot per 3 Snail turns planet-wide, up to 2.5 x
with Hellas, a Biotic Sea and an Ecosystem: the Garden victory gets easier, as decision 11.3 accepted; the knob is
BASE_MILLI of M3. The seed rule turns the plots near the investing cities first, which are usually that team's own.

The Super-Greenhouse Works (`BUILDING_HZ_SUPER_GREENHOUSE_WORKS`, batch PH, live at `TECH_PLANETARY_TERRAFORMING`, grid
169) is re-homed to `TECH_HZ_SUPER_GREENHOUSE_GASES` (KT, grid 159; d = -10, inside round 8's band) by decision 11.4. The
row is already in `content\r12\rehome_r12.tsv` (the coordinator's / tools' table, applied by `tools\rehome_r12.py`, owned
by KT); KS writes no rehome file of its own. Only the technology moves (the tool rewrites `PrereqTech`); the cost 52,530
stays. In the process it is an M1 accelerator (+50), beside the technology itself (+50 for any team that knows it).

## 6. Deviations (from the plan's tables)

1. **Project costs follow KT's columns** (second pass: the Coming Martian Spring moved to Solar Geoengineering, 34,520, by decision 15; the rest stands). KT placed Albedo Modification at 118 (plan 146) and Atmospheric Freeze-Out at
   171 (plan 172): The Coming Martian Spring costs 13,480 (plan 33,160) and The Great Freeze-Out 75,640 (plan 78,440) by
   the same x8 rule the plan used. The Martian thaw can start around column 122 (with the survey), possibly long before
   Mars has cities; harmless (+1 commerce on unowned ground).
2. **Hand builds have no gate project.** A build cannot require a project in XML and Python is not asked
   (finding 4). Thaw Ground and Roof a Vale are open at their technology even if nobody built the Life Detection Survey.
3. **The Great Freeze-Out also gives +1 health**: the plan's only effect (-5 percent maintenance, kept) is invisible to
   `AI_projectValue` (finding 6).
4. **Sources trimmed to what could be verified**: McKay 1982 is "On Terraforming Mars" (Extrapolation), not JBIS; no
   method of Sagan 1973 or Burns and Harwit 1973 is claimed; no two-century figure for Birch (factcheck).
5. **Seeds for M3, L2, L3, V1, V3** (the plan named seeds only for M1, M2, L1): the stage's own accelerator buildings
   plus the `BUILDING_EFFECT_TERRAFORMED_<body>` free building where the stage is the Terraformed wonder's.
6. **Placeholder improvements have their own names** (Thaw Works, Lichen Sowing, Vale Roofing): the live pattern
   reuses the build's text, which the validator refuses as a name clash.
7. **Rille / Mare rule** made exact: a Rille or Mare plot keeps its terrain if it is the LAST one of a lunar city's
   radius (the plan: "leaves one ... in the radius of every lunar city").

## 7. What others must provide

- **KT**: the 8 technology Types used (`TECH_HZ_PLANETARY_QUARANTINE`, `_COMPARATIVE_PLANETOLOGY`, `_ALBEDO_MODIFICATION`,
  `_SOLID_STATE_GREENHOUSE`, `_SUPER_GREENHOUSE_GASES`, `_SOIL_GENESIS`, `_ARTIFICIAL_LUNAR_ATMOSPHERE`,
  `_ATMOSPHERIC_FREEZE_OUT`) staged; the re-home of the Super-Greenhouse Works (rehome_r12.tsv). Their pedias may name
  the KS projects.
- **KP**: `HzWorldwright.py` implementing `process_for_KP.tsv` exactly; the SdToolKit key `KS_TERRAFORM`; Python 2.4.
- **Art**: the 28 rows of `art_KS.tsv`; the picture session judges stand-ins (above all the biodome's size) and models.
- **KX**: guide page / hints on the stages (the Grand Survey "switches on the stage read-out" of the plan is History /
  Ledger work, JK, not XML).

## 8. Validator (`tools\validate_r12.py staging\KS`, `_work\validate_last.txt`): complaints not cleared

- 10 x `REF ... TECH_HZ_* is not defined live or staged`: KT's technologies exist only in the weave output `content12\weave\out\Horizons_TX_CIV4TechInfos.xml` (and `plan	ech_types_KT.tsv`); `staging\KT` holds texts only, and `validate_r12.py` does not read the weave output - **for the tools agent: let R12 REF accept the round-12 weave output** (they are in
  `plan\tech_types_KT.tsv`; `gen_ks.py --check` accepts them).
- 35 errors + 62 warnings of round 6's natural-wonder rules, which `hz_validate.py` applies to every feature ("Type
  must start with FEATURE_PLATY_HZ_", naming rule `..._NW_...`; warnings `bNoCity` / `bNoImprovement` / `bNoBonus` /
  `iSeeThrough` / `iMovement 1-2` / yield 3-6 / tag list): false positives - the brief forbids `_PLATY_`, and these
  features must leave improvements, cities and bonuses alone. (A tools fix: skip the NW rules for a feature Type without
  `_PLATY_`.)
- 7 warnings of part B (C2 complementary pairs of live improvements) are not about KS.
- 2 x "food + production yield must be at least 1" (Thaw Fields, Roofed Vales: 0/0/1): the rule protects features
  present at game start against `normalizeRemoveBadFeatures`; ours have `iAppearance -1` and appear only mid-game.
- Everything else (part B layers, part C art defines, KFM rule): 0 errors.

## 9. UNVERIFIED

- How each stand-in model looks on Martian / lunar / Venus ground, and the biodome's size at fScale 6 (picture session).
- That module feature Types are tolerated in a save after the pack is removed (EARTHAI's open point; not re-read).
- Turn cost of the process (expected small: at most 55 changes per turn, typically 1-3 at Snail) - KP's bench probe P5.
- That the player's save's bodies equal the emulated Giant counts (same script revision 3, same grid; the plot RNG only
  decides which plot gets which terrain).
- The AI's actual use of Thaw Ground / Roof a Vale under rebuilt15 (read from the patch script, not run).
