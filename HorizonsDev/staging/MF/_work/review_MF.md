# Review of batch MF (round 16 "Sunward") - r16-rev-x, 2026-12-08

Read as a stranger against `CONTENT_PLAN_R16.md` A / C, DECISIONS 0-15, `R16_TOOLS.md` C, notes_MF.md, and the
engine source of rebuilt18 (`SRC` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`). Read-only scan
helper written for this review: `_work\rev_scan.py` (builds / improvements / events / triggers of the live game).

## Validator

- before: `ERRORS: 51  WARNINGS: 7` (log `_work\rev_validate_before.txt`). All 51 errors are "defined by staged batch
  QL" = r16-look's picture batch `HZ\staging\QL` (a copy of MF's Types and texts, moved out at its restore - see
  `look\PICTURES_MODELS_R16.md` line 15-18). 0 errors that are not QL duplicates. The 7 warnings are part B's
  whole-game layer pairs (not MF's).
- after: `ERRORS: 51  WARNINGS: 7`, same 51 QL duplicates, 0 others. `gen_mf --check`: 19 Types, 31 keys, 0 problems.
  Only `Horizons_MF_CIV4GameText.xml` changed (diff checked against a copy of the previous output).

## The carriers, tag by tag against the source

| claim | verdict | source |
|---|---|---|
| Lay-a-Field legal on a berth | PROVEN. `canHaveImprovement(FIELD_SITE)`: not a city; berth is bNoImprovement but the site lists it in FeatureMakesValid (3693); site has no PrereqTech; no MapCategoryTypes on either side = valid (`isMapCategory`, CvGameCoreUtils.h 385-400); Inner Solar System is not water (P2K terrain has no bWater) and the plot is no peak; valid by FeatureMakesValid (3812) | CvPlot.cpp 3672-3866 |
| ... and nowhere else | PROVEN. The site has no TerrainMakesValid, no hills / fresh water / river / bonus make-valid: only the berth validates it. FeatureChange part refuses a plot already holding the same feature (4262) | CvPlot.cpp 3805-3828, 4258-4266 |
| refused in a rival's borders | PROVEN. bOutsideBorders: refused when the plot's team is not NO_TEAM and not the builder's team (any other team, allies included); the button still shows (bTestVisible) | CvPlot.cpp 4149-4158 |
| one field per plot | PROVEN. A field feature is bNoImprovement and not in the site's FeatureMakesValid -> canHaveImprovement false | CvPlot.cpp 3693 |
| the placeholder never lands | PROVEN. A build with FeatureChange never calls setImprovementType | CvPlot.cpp 12079-12086, 12150-12154 |
| no city on a field | PROVEN (bNoCity) | CvPlayer.cpp 6359 |
| a city on a berth / quarry clears it | PROVEN (iPopDestroys 0 or 1 -> setFeatureType(NO_FEATURE) at founding; on the city plot only) | CvCity.cpp 324-329, 6975-6981 |
| nobody can pillage a field / berth / veil / quarry | PROVEN: there is no improvement on the plot; pillage and the spy "destroy improvement" need an improvement or a route | CvPlayer.cpp 16750-16790 |
| no live build removes or replaces our features | PROVEN by scan (`rev_scan.py builds / imps`): every live FeatureChange / TerrainChange / PlotTypeChange build has a placeholder improvement; the only one valid on Inner Solar System is PLACE_ASTEROID (blocked by bNoImprovement on berth and fields); none is valid on Sun, Mercury or Asteroid Surface by terrain. Feature removal lists are per feature (`isFeatureRemove`), our features are in none | CvPlot.cpp 4234-4267, 12093-12121 |
| no live XML event removes them | PROVEN: an event with iFeatureChange -1 clears ANY feature (`applyEvent` 14617-14620), but all such live triggers require Forest / Burnt forest / Dormant volcano on the plot, or (Spicy) a plot that can hold Spices; the +1 events need `canHaveFeature` (Earth terrains) | CvPlot.cpp 14548-14620; `rev_scan.py events / triggers` |
| no engine process removes them | PROVEN: global warming and nuclear winter (`CvGame::doGlobalWarming`, which WOULD clear any feature on space plots) are not compiled (`// #define GLOBAL_WARMING`, CvGameCoreDLL.h 226; call guarded at CvGame.cpp 5770-5772); feature disappearance needs iDisappearance > 0 (default 0, CvInfos.cpp 13530); feature spread never overwrites (doFeature returns when a feature stands, 12852-12862); nukes skip bNukeImmune and impassable plots (CvPlot.cpp 2236-2241) | as given |
| no live Python removes them | PROVEN for every `setFeatureType` caller in `Assets\Python` except two exotic paths: WoodlandCycle / CvEventManager forests key on forest features or grassland; the global-warming event on Earth terrains and FEATURE_ICE; HzDeepTime only on plots it recorded and only when the feature is its own (`_apply`, review S3); HzWorldwright on its KS rows; HzAtlas / NaturalWonders at map start. RESIDUAL (low): `CvEventManager.onNukeExplosion` sets smog over radius 1 / 5 for UNIT_POISON_NUKE / NOVA without any test (both units are MAPCATEGORY_EARTH, nuke range 0, so they cannot reach the Sun on the Sol map - UNVERIFIED in the game); an amphibious spy's destroy-improvement mission sets fallout on a plot that has a route (CvPlayer.cpp 16783-16787). The ledger audit restores fields (FIXLIST P-items) | Assets\Python |
| veil keeps the Sun impassable | PROVEN: with a feature on the plot `isImpassable` takes the FEATURE's bImpassable (veils 1) | CvPlot.cpp 6466-6481 |
| veil keeps the Sun Scoop legal | PROVEN: veils are not bNoImprovement, Sun Scoop is valid by TerrainMakesValid TERRAIN_SUN; no live build with FeatureChange is valid on the Sun | CvPlot.cpp 3693, 3805 |
| berth / field do not open or close Inner Solar System | PROVEN: the terrain is passable; the features are bImpassable 0 | P2K_CIV4TerrainInfos.xml |
| R3 movement | PROVEN: `iRegularCost = terrain + feature` (feature iMovement 0 adds nothing); hills / peak terms unchanged | CvPlot.cpp 5299-5330 |
| quarry legal on Mercury / Asteroid Surface only, once | PROVEN: TerrainMakesValid only; CUT_A/B/C and Caloris are bNoImprovement and unlisted | CvPlot.cpp 3693, 3805 |
| quarry on a plot that already holds an improvement | FOUND, documented: legal (a primary placement refuses only the same improvement again, `placementCheck` 8801-8830) and the old improvement STAYS (setFeatureType removes an improvement only when the feature goes and it needs one, 7944-7956); afterwards no new improvement can be built there (bNoImprovement). No live improvement on these terrains upgrades. The help text now says both | CvPlot.cpp 7821-7970 |

## Merge entries (three units)

PROVEN tag by tag: `Builds` is united (`CopyNonDefaultsFromVector`, CvXMLLoadUtility.h 679-691; CvUnitInfo.cpp 4209,
5334), `FormationType` FORMATION_TYPE_DEFAULT takes the live value (5854); CvUnitInfo.cpp has no Horizons change since
the merge-loss census (memory note), so the loss list is still FormationType, CivilizationNames, ExtraHoverText,
iAttack/iDefenseCombatModifier; `live_mf.py units` (run again): each live unit carries only FormationType of these. No
other live file restates the three units. Nothing is lost.

## Changed (through gen_mf.py; texts only)

1. `TXT_KEY_BUILD_HZ_SW_LAY_FIELD_HELP`: + "Your own fields give beam points, which you split on the Swarm tab of the
   History screen." (nothing on the unit, build or berth told the player where the beam is; only a hint did).
2. `TXT_KEY_BUILD_HZ_SW_OPEN_QUARRY_HELP`: + "An improvement already on the plot stays, but no new improvement can be
   built on a quarry." and "gives your empire" (the source facts above; the player otherwise learns it by surprise).
3. FIXLIST X4 / decision 16.5: Cohort help + "The swarm needs random events switched on: in a game without them no
   berths are marked, and the Dyson Swarm Coordinator brings the Swarm Keystone with it."; concept page, Keystone
   paragraph + "In a game without random events, or on a map without a Sun, there is no swarm to build: there the
   Coordinator brings the Keystone with it."; berth pedia + "Berths are marked only in a game with random events
   switched on." (the full sentence broke the pedia's 130-word window). Constants `X4_EVENTS` / `X4_SHORT` in gen_mf.py.
   Five text entries changed in all; every module XML file byte-identical to before.

4. Decision 17 (2026-12-08): the Cohort has NO `<Capture>` tag any more (gen_mf.py). Proven: the enum's default is -1
   = NO_UNIT (CvInfoUtil.h EnumWrapper::initVar); a defenceless unit with NO_UNIT is killed without a capturing player
   (CvUnit.cpp 15355-15366) and no capture unit is created (1704-1708), so a captured Cohort is destroyed. Validator MF
   `ERRORS: 51  WARNINGS: 7` (all QL duplicates, 0 others), names `batch MF: 0 clash(es)`, gen_mf --check 0 problems.

## Read and found sound (no change)

Unit: a Rigger copy; no UnitUpgrades (upgrade-hiding rule cannot bite); iAdvancedStartCost -1; hurry priced out;
PrereqAnd FEEDSTOCK + PrereqOr docking bays. Texts: facts match the fetched pages (IKAROS 2010, statite patent 1993,
Dyson 1960 Science 131, O'Neill 1974 / 1976 with Kolm, 2013 Acta Astronautica 89 cited by journal, Caloris ~1,550 km).
Numbers in texts come from `plan\constants_r16.tsv` (re-run gen_mf after a bench retune).

## Open / for others

- **Captured Cohort** (`Capture` = the Cohort itself, as the Rigger): a civilization that captures one gets a field
  layer without mass; an AI owner would get a ledger field outside the pulse caps (at most one per capture). Left as
  the Rigger has it; if the coordinator wants it closed, `Capture` NONE in gen_mf.py (UNVERIFIED what C2C does with a
  non-combat unit without a capture type - BtS kills it).
- **Shared build progress**: progress is per plot and build, not per player (CvPlot.cpp 11954): a rival's Cohort can
  finish a berth another player's Cohort started; the first Cohort is then not consumed (the build becomes illegal).
  Vanilla behaviour; noted for the guide.
- R1 / R2 (mass gate in `canTrain`, automation) are r16-rev-py's; nothing found here that answers them.
- Bench: see FIXLIST "For the bench" (lines marked r16-rev-x).
