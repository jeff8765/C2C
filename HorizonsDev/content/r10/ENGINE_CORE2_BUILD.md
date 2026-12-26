# Round 10 "Strata" - step E2: core patch steps 5-9, build rebuilt8-e2 (agent r10-eng-core1, 2026-11-16)

Nothing under `<mod>\Assets`, `HZ\engine`, `HZ\bench`, `HZ\tools`, `HZ\final`, `HZ\catalog` was written; the game was not
started; no bench run. Line numbers: "canonical" = `HZ\engine\c2c\Sources`; "copy" = `scratchpad\c2cbuild8core\Sources`
after 7g + core1 + core2. READ = read in the source. The E1 paper (`ENGINE_CORE1_BUILD.md`) is the base of this one.

## 0. Result

| item | state |
|---|---|
| patch | `R10\engine\apply_patches8core2.py`: 109 patches in 15 files (96 anchored pairs, 13 region patches), `--check`, `--src=`; applies on top of rebuilt7g + `apply_patches8core1.py` |
| core1 | NOT changed. `dll\rebuilt8-e1\` untouched; its parity run stays valid for steps 1-4 |
| probe | composes in both orders (probe then core1+core2, core1+core2 then probe): every patch applies and the two trees are byte-identical (`diff -rq`) |
| build | BUILT: incremental in `scratchpad\c2cbuild8core` (deps present), 63 objects recompiled (12 m 26 s CPU, -j6), link 47 m 32 s, end 19:44:31, `exit=0` (log `dll\rebuilt8-e2\build8e2_FinalRelease.log`); a first attempt failed at compile on 3 lines of CvUnit.cpp (D8) |
| DLL | `R10\engine\dll\rebuilt8-e2\CvGameCoreDLL.dll` 10,375,168 bytes, sha1 60a8bd99e3e8ce323c68064426cf6db6813f17fd; PDB 82,947,072 bytes, sha1 0f4b2beb8bec; `sha1.txt`, `build8.sh` beside them |
| binary check | `pecompare.py` against rebuilt7g and against rebuilt8-e1: "compatible at the interface level" (section 6) |
| test content | `R10\engine\core2\make_layer_merge.py` (reusable generator) -> `core2\xml\zDepend_Horizons_GX_CIV4ImprovementInfos.xml` (79 merge entries: 21 complementary Types, 58 mark carriers) + report; `core2\xml\Horizons_GL_CIV4GameText.xml` (27 texts the DLL asks for); NOT installed |
| scenarios | `R10\engine\core2\strata_core2_tests.py` (rules, option-off, autoplay modes) + E1's `core1\strata_core1_layers.py` for the save round trip; commands in section 7; NOT run |

## 1. What the patch does

Step 5 - rules (CvPlot.cpp new functions after core1's block; header block after core1's block)
- `placementCheck` / `canPlaceInLayer` / `getPlacementRefusal`: a type that is not tagged, or any type with the option
  off, goes to the primary place exactly as before (only "the same improvement again" is refused). A tagged type with
  the option on: refused if already on the tile (1); a member of its family in a place -> it replaces that member in
  place, but only upward along upgrade edges (2 = downgrade refused; `isImprovementUpgradeReachable`, BFS over
  `ImprovementUpgrade` + `AlternativeImprovementUpgradeTypes`, 16 steps); else the first free place (3 = none free,
  checked only when `!bTestVisible`, so the button shows greyed out with a reason); land use against every other layer
  (4, only when `!bTestVisible`): conflict = one carries a mark the other refuses (`isLandUseConflict`).
- Rule G1: `setImprovementType(primary type)` first removes the complementaries that conflict with it
  (`removeConflictingComplementaries`); an automatic UPGRADE of the primary that would do so is refused (it waits).
- `setImprovementType` redirect (deferred from E1, D3): a tagged type with the option on goes to `placeImprovement`;
  `NO_IMPROVEMENT` still means "the primary". Every caller that builds, upgrades or places through
  `setImprovementType` (build completion `changeBuildProgress`, `upgradePlot` from the popup, events, Python) therefore
  lands in the right layer without a change of its own.
- `CvPlot::canBuild`: the layer test replaces "not the same improvement again" (canonical CvPlot.cpp 3331-3337);
  unique range compares every layer of the neighbours; decision 11 Q4: a build that removes a feature which a STAYING
  complementary requires is illegal (`isLayerRequiredFeatureRemoved`; a layer the build replaces or destroys by G1 does
  not count).
- `canHaveImprovement`: the "upgrade must not lose the bonus" rule (canonical 2914-2920) skips complementary targets
  (judged per layer) and does not fire while another layer trades the bonus; river-side uniqueness (3053) compares every
  layer of the neighbour.
- Upgrades: `canUpgradeImprovementInLayer(iLayer, eTarget, eTeam)` = the target's own rules + its layer: layer 0
  refuses tagged targets (cross-layer upgrade ignored with the option on) and conflicting ones; a complementary layer
  needs a tagged, absent, non-conflicting target and keeps a bonus unless another layer trades it. Used by the primary's
  `doImprovementUpgrade` (its 4 candidate tests), by the upgrade popup (the layer holding the popup's current type), and
  by `doComplementaryUpgrade(iLayer)`: each complementary place has its own timer / cache / hash (core1's members); the
  AI takes the main upgrade, else the first valid alternative; a human with several choices gets the popup.
- Events: `canApplyEvent` places through the layer test; removal needs any layer; `applyEvent` removes the event's own
  improvement if it stands here, else the pillage target (G7). Advanced start: tagged types cost -1 (G10).

Step 6 - effects (every loop runs only when `hasComplementaryImprovement()`; with the primary alone the old code runs)
- Yields: `calculateYield` adds every complementary layer (display: as the active team remembers it);
  `getYieldWithBuild` adds the layers the build does not replace or destroy, and their route deltas;
  `CvPlayer::calculatePlotRouteYieldDifference` and the route build help per layer.
- Resources: `isBonusExtracted` (any layer trades), `isHasValidBonus` (vicinity), `doTurnUnits` guardable resources,
  `countUnimprovedBonuses`; the zobrist resource predicate is `hasAnyImprovement()` at all seven sites (CvPlotGroup.cpp
  addPlot / removePlot / zobristHashSetter, CvGameCoreUtils.cpp countPlotGroup, CvPlot setBonusType x2, the mutator - it
  now toggles when "any improvement present" flips); the mutator's plot-group update fires when "any layer trades the
  bonus" flips. The bracket `updatePlotGroupBonus(false/true)` around every layer change (core1) now counts the
  resource once whatever the number of providers.
- Irrigation (`isPotentialIrrigation` any layer), canals (`isCanMoveSeaUnits` any layer), terrain damage, animals
  (`canEnterPlot`), promotions (`canAcquirePromotion` / `canKeepPromotion`), GOM conditions (unit and plot), event
  triggers (`ImprovementsRequired`), feature growth (`doFeature`), `canHaveFeature` (every layer must accept the
  feature), building `PrereqOrImprovements`, worked-plot counts, culture distance: ANY.
- Sight / detection: `seeFromLevel`, `getElevationLevel`, `CvUnit::visibilityRange` and the three visibility-intensity
  functions take the BEST layer (G2). Defence: `defenseModifier` SUM (help: remembered layers), `isBombardable` (a
  bombardable layer, damage below the sum), `changeDefenseDamage` capped at the sum, and the mutator clamps the damage to
  the sum when a tile has or had a complementary (D3's deferred clamp); bombard messages name the bombardable layer.
- Culture per turn and the push on acquisition, health, happiness, property manipulators: EACH layer.
- Counters by difference: `setOwner` (player counts + culture push) and `processArea` (area counts) move every layer.
- Discovery takes the best odds of the layers; depletion the trading layer with the first odds, then every
  complementary is re-validated; a feature that goes takes the complementaries that require it; city founding, erase,
  nuke fallout, global warming (G11) and advanced-start city removal clear every layer (`clearImprovements`).

Step 7 - pillage and destruction (guide rule 7)
- `getPillageTargetLayer` = the highest occupied complementary slot (newest), then the other, then the primary;
  `pillageImprovementInLayer` downgrades along the layer's own chain; a complementary whose pillage target is not a
  tagged type (or already stands there) empties its place; the primary keeps its rebuilt7g statement.
- `CvUnit::pillage` (one layer per pillage; the route only when no layer is left, as before), `canPillage`, pillage on
  move, `sabotage` / `canSabotage`, `CvPlayer::doEspionageMission` + its cost, air bomb (`airBomb` outside DCM,
  `airBomb1`, `bombardRanged`: the newest complementary with AirBombDefense > -1, else the primary), event destruction
  in `CvCity::applyEvent` / `CvPlayer::applyEvent` (`isImprovementDestructible` = any destructible layer).
- NOT here (decision 13 G12): the marauder double downgrade stays - its second downgrade hits the SAME layer as the
  first (`iHzLayer` is fixed for the whole pillage), as rebuilt7g's does for the primary; the global improvement count.

Step 8 - texts (CvGameTextMgr.cpp, CvDLLWidgetData.cpp; keys in `core2\xml\Horizons_GL_CIV4GameText.xml`)
- Plot hover: every complementary place the active team knows ("X (beside)", upgrade turns of the layer); the bonus
  line "not provided" only if no layer provides it; the best-build hint hidden when it stands on any layer.
- Improvement help / Civilopedia: "Complementary ..." (option-qualified), "Land use: ...", "Cannot share a tile
  with: ..." with the 16 mark names `TXT_KEY_LANDUSE_*`.
- Build help: the yield change subtracts only what the build replaces (family member) or destroys (G1); red "Will
  destroy" per conflicting complementary; "Keeps ..." for the layers that stay; "Replaces ... (same family)"; red
  reasons for refusals 2, 3, 4 and for decision 11 Q4.
- Pillage action help, event help, espionage help: the real target. Health help per type on any layer.

Step 9 - Python (CyPlot; plus core1's API)
- `getPillageImprovementType()`, `isComplementaryPlacement(i)`, `canPlaceImprovement(i, iTeam)` (own rules + layer
  rules), `getPlacementRefusal(i)` (0-4), `getPlacementLayer(i)`, TEST: `pillageImprovement()`, `validateLayers()`,
  `validateMapLayers(bSight)`. Core1's `setAdditionalImprovementType` now refuses unless the type is placed as
  complementary in this game (tagged and option on).
- The Assets Python that the content batch must port (not DLL work): `CvGameUtils.doPillageGold` should read
  `getPillageImprovementType()` (it reads the primary today, so a pillaged complementary pays the primary's gold);
  WorldBuilder / `CvWBDesc` save lines (core paper E.4).

The validator (risk 1)
- `validateLayers()` per plot: packing, duplicates, primary types in a complementary place (NOTE: only the debug
  writer can do that), mark caches, the plot yield cache against a fresh `calculateYield` (the city's cache is fed by
  differences of it), the defence clamp.
- `validateMapLayers(bSight)`: every plot as above, then recounts of the area and player improvement counts (every
  layer), every plot group's bonus counts (the contributions of `updatePlotGroupBonus(true)` of its member plots: city
  free bonuses, capital import - export, extracted resources) and both zobrist hashes (CvPlot is a friend of
  CvPlotGroup); with bSight it removes every sight source (`CvMap::updateSight(false, false)`), counts what is left (a
  consistent map is blind), adds them back and compares every team's count with the value before. Ends with a SUMMARY
  line. Costs nothing in play (nothing calls it).

## 2. The invariant: option off, or option on with nothing tagged

With no complementary improvement on the map every changed function returns what rebuilt7g returns (READ, per
patch): each new loop or term is behind `hasComplementaryImprovement()` (one short compare), the revealed-memory
pointer, `iLayer > 0`, or `isComplementaryPlacement(e)` (which reads the improvement's flag first and the option only
for a tagged type: with untagged XML the option is never read). Hot paths: `canBuild` adds one flag read
(`isSecondaryLayer`) per improvement build; `calculateYield` one compare; `isBonusExtracted` one compare, only when the
primary does not trade; `isCanMoveSeaUnits` one compare after the old terms; `isCity(true)` is untouched (G3).

With tagged XML and the option OFF: tagged types are primary everywhere (they go to layer 0, rule C.2 1); marks are read
only by the layer test and G1, which find no complementary; so play equals rebuilt7g with that XML. The only
difference an XML install makes is the asset checksum (E1 D2: it changes as soon as an improvement is tagged).

## 3. Sites where the option-off path is not literally the old code (same result by construction)

| site | old | new, and why it is the same without layers |
|---|---|---|
| `setImprovementType` | body | two extra tests (`isComplementaryPlacement` false for untagged / option off; `hasComplementaryImprovement` false) |
| `placeImprovement` (core1) | layer 0 for untagged | `setImprovementType` for everything not placed as complementary |
| mutator zobrist toggle | `(new == NO) != (old == NO)` (layer 0) | `hadAny != hasAny`; with the primary alone the same flip |
| mutator plot-group trigger | trade(new) != trade(old) | the same with `othersTrade` OR-ed in; othersTrade is false with the primary alone |
| `doImprovementUpgrade` (4 tests), upgrade popup (2) | `canHaveImprovement(e, team, false, true)` | `canUpgradeImprovementInLayer(0, e, team)` = that call, then true for untagged targets without layers |
| `canBuild` | `primary == e -> false` | `!canPlaceInLayer(e, bTestVisible)`: for an untagged type exactly "primary == e" |
| `seeFromLevel`, `getElevationLevel` | `+ seeFrom(primary)` | `+ getLayerSeeFrom()`: the primary's value when it stands alone |
| `defenseModifier` | primary (help: remembered primary) | the remembered / real layer sum only when layers or their memory exist, else the old value |
| `isImprovementDestructible` | primary > -1 && AirBombDefense > -1 | `getDestructibleTargetLayer() >= 0`: the same test on the primary when no complementary exists |
| `pillageImprovementInLayer(0)` (all pillage / bomb / espionage paths) | `setImprovementType(pillage(primary))` | the same, with a tagged pillage target replaced by NO (cannot happen untagged) |
| pillage, air bombs, ranged bomb, event destruction | `getImprovementType()` | `getImprovementInLayer(iHzLayer)`, layer 0 when no complementary |
| erase, nuke fallout, city founding, global warming, advanced start | `setImprovementType(NO)` | `clearImprovements()` = `changeImprovementInLayer(0, NO)` when no complementary |
| `getUpgradeTimeLeft` | `primary == e ? progress : 0` | the same, else (only with layers) the layer's progress |
| texts | primary | the same lines, extra lines only for layers; refusal codes 2-4 exist only for tagged types |

## 4. Deviations and own decisions (paper / rulings silent or not matching the source)

- D1 Q4 is applied to COMPLEMENTARY layers only. Applied to the primary it would make illegal what rebuilt7g allows
  (e.g. a feature-removing build on a tile whose primary requires the feature; today `setFeatureType` then removes that
  primary, canonical CvPlot.cpp 7066-7072) and break the option-off invariant. Coordinator: confirm.
- D2 G1 for upgrades: a primary UPGRADE that would destroy a conflicting complementary is refused (waits); a primary
  BUILD destroys it. The paper speaks only of builds.
- D3 Pillage of own tiles: the paper (G1 / G5) says pillage in own territory without war is refused; the source allows
  it for an improved own tile (`CvUnit::canPillage`, canonical CvUnit.cpp 8778-8782: it refuses only when the owned tile
  has NO improvement or belongs to someone else). So a player CAN remove a complementary by pillaging it with an own
  unit (newest first). Unchanged; noted for the guide.
- D4 Cross-layer edges: a complementary's pillage target that is a primary type empties the place; a primary's pillage
  target that is a tagged type empties the primary; a primary's upgrade to a tagged type is ignored with the option on.
- D5 Comp upgrade choice of the AI: main upgrade if valid, else the first valid alternative (no `AI_getImprovementValue`
  for complementary layers - AI paper).
- D6 Not done here because they are AI (step 10): `CvSelectionGroup::groupBuild` safe automation and decision 11 Q3
  ("leave old improvements" may fill an empty complementary place, never replace a family member), worker AI,
  `isActionRecommended`, `CvTeamAI::AI_mapTradeVal`, `AI_bombardCity`; drawing (step 11): `getVisibleImprovementState`,
  `getVisibleBonusState`, `setCurrentEra`, sound scripts. `CvPlayer::initTriggeredData` (21380) still names the primary.
- D7 The validator's sight check changes the map's sight counts only where they were already inconsistent; it is a
  bench tool, never for a player's game.
- D8 `apply_patches8core2.py` has a second patch kind, REGION (old-text counts inside one function); it fails loudly as
  the anchored kind does. Build incident: the first compile failed on three CvUnit.cpp lines (my generator renamed
  `extraVisibleImprovement` inside the function name); fixed in the script, CvUnit.cpp restored from the canonical tree
  and re-patched; a from-scratch regeneration (canonical + 7g + core1 + core2) equals the build copy byte for byte.

## 5. Test content (`R10\engine\core2\`, NOT installed)

| file | goes to | needs |
|---|---|---|
| `xml\zDepend_Horizons_GX_CIV4ImprovementInfos.xml` (+ `.report.txt`), written by `make_layer_merge.py` | `<mod>\Assets\Modules\Horizons\` (the `zDepend_` prefix sorts after every `Horizons_*` file, round-7 TX precedent; Horizons loads after Pepper2000, so the P2K types exist) | rebuilt8, core1's schema lines (`core1\xml\C2C_CIV4TerrainSchema.xml`) - without them the validating loader refuses the new tags |
| `xml\Horizons_GL_CIV4GameText.xml` | `<mod>\Assets\XML\GameText\Modules\Horizons\` | - (without it the new lines show bare keys) |
| core1's `CIV4GameOptionInfos.xml`, `Horizons_GE_CIV4GameText.xml`, `C2C_CIV4TerrainSchema.xml` | E1 paper section 5 | - |

The generator: per table row the live entries in load order (core file, then every module leaf of the MLF tree,
files sorted as NTFS does), the PropertyManipulators of the LAST live entry restated verbatim (an improvement merge
drops them, memory `c2c-merge-entry-losses`; 16 of the 79 entries carry a block), then the three tags at the end. My
hand-written tag merge for a sparse entry (READ, CvImprovementInfo.cpp core1 2e): the new entry's flag wins if set,
else the old one's; the mark lists are united - so a later sparse merge by another module keeps the tags, and a
merge cannot remove a mark or a flag. Report of the current run: no Type missing, no primary-only flag, no bad mark,
16 derived families, one table family split: `tide` = Tide Mill and Tidal Harness are two families until batch GX adds
the edge Tide Mill -> Tidal Harness (as the table says). Solar keeps its live yields and terrains. Options: `--table`,
`--out`, `--name`, `--types A,B`, `--no-marks`.

## 6. Binary check (no game)

| comparison | sections (virtual size) | exports | imports | result |
|---|---|---|---|---|
| rebuilt7g vs rebuilt8-e2 | .text 7,765,050 -> 7,803,066 (+38,016), .rdata +7,200, .data +1,188, .reloc +2,678 | 1302 = 1302, none missing or new, ordinals equal | the same 10 DLLs with the same function counts (boost_python 59, python24 34, msvcp71 152, msvcr71 76, kernel32 52 ...) | compatible at the interface level |
| rebuilt8-e1 vs rebuilt8-e2 | .text 7,775,818 -> 7,803,066 | identical | identical | compatible at the interface level |

- DLL 10,375,168 bytes (rebuilt7g 10,326,016, rebuilt8-e1 10,342,400).
- Warnings: `CvPlayer.cpp(7228) C4244` (the pre-existing one of canonical line 7226, moved two lines by core2's
  edits Y1 / Y2 above it) and `LNK4089` - the warning set of every full build; none from a patched line.
- No export, import or virtual function added; no data member added by core2 (CvPlot gains functions only).

## 7. Game tests - PREPARED, NOT RUN

Staging (coordinator, game closed): `R10\engine\dll\rebuilt8-e2\CvGameCoreDLL.dll` + `.pdb` into `HZ\engine\dll\rebuilt8-e2\`
(and `'rebuilt8-e2'` into `KNOWS_AUTOMATE_PERFORM`, dllswap.py line 83); for the rules tests install core1's three XML
files and core2's two files (section 5). Run `python HZ\bench\bench.py status` first; one game at a time.

| test (core paper F rows 5-9) | command | pass |
|---|---|---|
| A option-off parity, untagged XML | `python <R10>\engine\core1\parity8.py rebuilt8-e2 <SAVE> ref=rebuilt7g tag=e2a` | ALL PASS (save, roundtrip, det1, det2) |
| B option ON, untagged XML (core1 XML installed, GX not) | `... parity8.py rebuilt8-e2 <SAVE> ref=rebuilt7g steps=det1,det2 tag=e2b` | det1 / det2 PASS |
| C option OFF, tagged XML (GX installed, a new game with the option unticked: run det with `ctl:` option off is not available in bench.py - use the `off` scenario below instead) | `python HZ\bench\bench.py run e2_off timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=off` with the option entry's `bDefault` set to 0 for this run only | `E2 OK OFF tagged-type-replaces-primary` |
| R1-R8, R10, R11 rules (everything installed, option ON) | `python HZ\bench\bench.py run e2_rules timeout=1500 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=rules` | `E2 SUMMARY ok N fail 0`: R1 turbine beside a farm and yields add up; R2 solar refused on a farm (4), allowed on a mine (0); R3 third complementary refused (3); R4 family upgrade in place, no downgrade by building (2); R5 a farm built over mine + solar removes the solar; R6 a worked farm + turbine: the tile gains exactly the turbine's yields and the city moves the same way (its % modifiers may scale it); R7 a resource with two providers stays connected when one goes, goes with the second, validator clean; R8 600 random mutations (redirected placement, primary changes, removal, pillage, clearing, debug writer) with the per-plot validator after each and the map validator every 100, final with sight: no MISMATCH; R10 pillage hits layer 2, then 1, then 0, then nothing, the road stays; R11 the solar pedia names cropland |
| R9 counters after 50 turns of autoplay | `python HZ\bench\bench.py run e2_auto timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD turns=55 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=autoplay ctl:scn_turns=50` | `E2 OK R9a` at the start and `E2 OK R9b counters-after-autoplay` (validateMapLayers(True) without MISMATCH) |
| save / WorldBuilder-Python round trip with layers | E1 commands (b) of `ENGINE_CORE1_BUILD.md` section 7 with `dll=rebuilt8-e2` | as there |
| hover lists the layers | eyes / bench pictures on R1's tile (`shot()` with the mouse over the tile, bench\SHOTS.md) | two lines "Wind Turbine (beside)" etc. under the farm |

`<SAVE>` = a COPY of a big late save (E1 paper section 7). The rules / autoplay runs start new games (quickstart), so no
save is needed there.

## 8. Open risks

- Nothing is game-tested. The highest risks are where state is kept by difference (risk 1): the validator and R8 / R9
  are meant to catch them; the sight check of the validator is the coarsest part (it relies on `CvMap::updateSight`
  re-deriving every source).
- Text keys are first drafts (batch GU); `TXT_KEY_IMPROVEMENTHELP_UPGRADE_TURNS` opens a parenthesis the hover closes.
- `doPillageGold` (Assets Python) still prices the primary; WorldBuilder Python not ported (content work).
- R6's city check accepts any change at least as large as the tile's in the same direction; a negative city yield
  modifier could make it report FAIL falsely.
