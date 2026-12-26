# Review KA - the map works (mechanics) - r12-rev-m, 2026-12-01

Read: the staged XML of `staging\KA`, `_work\gen_ka.py` and its tables, the engine source
`C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources` (= rebuilt14 + perf; the earth / earthai items are NOT yet in the
tree, so their rules are read from `content\r12\engine\apply_patches15earth.py` / `...earthai.py`, quoted as `earth.py <line>`).
Line numbers `CvPlot.cpp` etc. are of `c2cbuild15`. Independent checks: my scripts in the session scratchpad
(`rev_units.py`: every merged unit against every loaded live definition; `rev_terr.py`: live terrains).

Result: **BLOCKER 0, FIX 3 (all applied), NOTE 9, DECIDE 3.**
After my changes: `gen_ka.py` (writes) + `--check` 0 faults; `validate_r12.py staging\KA` ERRORS 0, WARNINGS 7 (round 10's
live layer pairs, not KA); `names_r12.py --batch KA` 0 clashes.

## FIX (applied through `_work\texts_KA.tsv`, then `gen_ka.py`)

**F1 - Empolder / Hydraulic Fill help promised a refusal the engine does not make.** `TXT_KEY_BUILD_HZ_EMPOLDER_HELP` and
`TXT_KEY_BUILD_HZ_LAND_FILL_HELP` said "Refused ... on the last water plot beside a city". `hzCanReshape` (earth.py 502-521,
the water branch) refuses only: not PLOT_LAND, terrain distance != 1, no adjacent land, a water target terrain, no other
water plot adjacent; plus city / resource / territory / foreign units / whole-map rebuild (487-501). "Never the last water
beside its city" exists only as an AI veto (ENGINE_BUILD_R15 2, A1). A human can make a harbour city landlocked. Clause
removed from both lines (see DECIDE D1 for the engine alternative). "Join two land masses or close a strait" is true:
`hzWouldRecalculateAreas` (earth.py 88-143) = the decision block of `setPlotType` (CvPlot.cpp 6895-6963).

**F2 - Ship Canal help: "A Barge Canal can also grow into one."** An improvement upgrade runs only on a WORKED plot (or one
with `bUpgradeRequiresFortify`): `CvPlot::doTurn` CvPlot.cpp 707 `if (isImprovementUpgradable() && (isBeingWorked() ||
...isUpgradeRequiresFortify()))`. Inland canal tiles (0/0/2) are often unworked and then never grow. Now: "A Barge Canal on
a worked tile also grows into one in time." This also answers the bench question of decision 16 ("does a Barge Canal
upgrade when nobody works the tile"): **no, by source** - the bench need not test it.

**F3 - Flood Reservoir help: "where it would take the river from a neighbouring city or river-side improvement".** The
engine is stricter: when the plot has a river on a side, ANY of the 8 neighbours being a city, or holding an improvement
(any layer) with `bRequiresRiverSide`, refuses (earth.py 549-566). And the placeholder `IMPROVEMENT_HZ_RESERVOIR_WORKS`
has `bRequiresRiverSide`, so every legal reservoir plot has a river side. Text now: "...and next to a city or a river-side
improvement such as a watermill, whose river it would take." (consequence: DECIDE D2).

## DECIDE (coordinator)

**D1 - "Last water beside a city" for Empolder / Hydraulic Fill.** The plan (works.tsv rows Empolder / Land Fill,
"refuses") wanted an engine refusal; rebuilt15 has it only for the AI. Recommendation: accept as is (the player's choice;
text F1 is now truthful). Alternative: about 8 lines in `hzCanReshape`'s water branch (refuse when an adjacent city plot
would have no other adjacent water plot) - the engineer's, before rc1.

**D2 - No reservoir can ever touch a city.** Placeholder `bRequiresRiverSide` (Horizons_KA_CIV4ImprovementInfos.xml 89,
checked in `canHaveImprovement` CvPlot.cpp 3127-3150) + the E4 neighbour rule (earth.py 549-566, "every neighbour
counts") = a reservoir plot adjacent to a city plot is ALWAYS refused; a 2-3 plot lake cannot reach one either (every
reservoir plot needs its own river side). So the plan's main payoff "a city beside it gains +1 health, the fresh-water
buildings and 431 of 503 coastal buildings" (works.tsv reservoir row; decision 6) is unreachable; a reservoir only gives
fresh water / irrigation to the plots around it. Recommendation (XML only): replace the placeholder's `bRequiresRiverSide`
by `bRequiresIrrigation` (fresh water OR an irrigation chain, `canHaveImprovement` 3063-3066 / `isIrrigationAvailable`
1938-1943). Then the first reservoir sits on the river (and keeps away from cities and mills, E4), and a second plot beside
it - fresh water through the new lake, no river side of its own - may touch the city: lake 2 <= HZ_RESERVOIR_MAX_LAKE 3.
The E4 river veto still protects every river-side city. (`isFreshWater` 1859-1897: a land plot is fresh when it has a
river side or a fresh water plot within 1, so the plot beside a new lake qualifies.) Side effect to accept: a plot fed only
by an irrigation chain (no fresh water) also becomes legal - a lake "from a canal"; XML has no "requires fresh water"
flag (`bFreshWaterMakesValid` only validates, and every Earth land terrain is already valid). Needs a line in works.tsv /
notes and the help text; I did NOT apply it (a design change).

**D3 - Module GlobalDefines.** The loader exists: `CvXMLLoadUtility::SetGlobalDefines` (CvXMLLoadUtilitySet.cpp 210-237): in
MLF mode `loadModControlArray(aszFiles, "globaldefines")` -> `MLFEnumerateFiles` with "globaldefines.xml"
(CvXMLLoadUtilitySetMod.cpp 438-447) matches every file whose lower-case name ends in "globaldefines.xml" in every module
folder of the MLF load vector (296-320); `Horizons_KA_GlobalDefines.xml` qualifies. The open point is ORDER: the MLF vector
is filled in `LoadPlayerOptions` (CvXMLLoadUtilitySet.cpp 2522-2531, "MLF loading"); if the exe calls `SetGlobalDefines`
before it, the vector is empty and nothing loads. Exe behaviour - not readable; the failure is benign (both reads use
`GC.getDefineINT(name, -1)` = no cap). Keep the bench check of decision 16 (console: `gc.getDefineINT("HZ_CHANNEL_EDGES_PER_CITY")`
= 12). If it reads 0 / -1: the two defines go into `Assets\XML\GlobalDefinesAlt.xml` (read unconditionally, line 168)
through the tools agent's core patch (`tools\apply_core_patch_r12.py`, with `--undo`), and the module file is dropped.

## NOTE (no change)

1. **Placeholders vs the plan's rules (traced, `CvPlot::canBuild` 3317-3556 -> `canHaveImprovement` 2958-3152 ->
   `canPlaceInLayer`/`placementCheck` 8058-8087 -> territory 3435-3454; `CvPlayer::canBuild` 7633-7700; `CvUnit::canBuild`
   11146-11176 -> `isValidDomainForAction` 5707-5727).** All hold:
   - Channel Works: Earth land terrains, no flatland flag = flat or hills; peaks out (`isAsPeak` branch 3028-3042); city out
     (2971); a `bNoImprovement` feature out (2979). River-side / fresh-water-edge / cap = E5 (earth.py 778-946). Missing on
     purpose: `TERRAIN_ICE` (live Earth land terrain, rev_terr.py) - no channel on land ice.
   - Empolder / Land Fill on water: `isWater()` + `bWaterImprovement` passes 3017-3023; COAST / COAST_POLAR / COAST_TROPICAL
     / LAKE_SHORE are all `iDistanceToLand` 1 (rev_terr.py), as E4 wants; `COAST_DEEP*` (also distance 1) excluded by the
     list = "shallow" only. Sea unit: `isValidDomainForAction` DOMAIN_SEA -> `isWater()` true. Primary placement: only "the
     same improvement again" is refused (8067-8086). Territory: not `bOutsideBorders` -> own team and culture range
     (3450-3453). The deferred flip keeps the boat alive (E4, earth.py 682-709). **Legal, by source.**
   - Cut and Fill: `bHillsMakesValid`, no terrain list. Also valid on Martian / lunar hills by XML alone, but every carrier
     is `MAPCATEGORY_EARTH` only (rev_units.py) - unreachable.
   - Green the Desert: irrigation test 3063-3066 before the terrain list; the "special desert validator" 3082-3087 only
     affects Desert, already listed. A team with `isIgnoreIrrigation` (3063) may green without water - harmless.
2. **The 45 merge entries** (rev_units.py, every loaded file of every Type in MLF order): all 45 Types exist live; Builds
   unite (`CopyNonDefaultsFromVector`, CvXMLLoadUtility.h 679-691; CvUnitInfo.cpp 5334); `FormationType` restated with the
   live value (copy rule 5854); none of the 45 has `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier`,
   `iDefenseCombatModifier` in any file; no entry restates another tag; none already had the build. Upgrades, SubCombat,
   Combat, MapCategory are not restated and are copied from the live entry. No live unit loses anything. Upgrade closure:
   every upgrade target of a carrier carries the build (Worker -> 7 animals, Road Builders, Assarters, Corvee; Workboat
   Middle -> Herring Buss; Workboat Modern -> Construct Ship, Steam Trawler, Bucket Dredger; Bulldozer -> Clones, CEV).
   The only bForceOverwrite unit entries live are in `P2K_Multimaps_Test` (not loaded).
3. **New units**: no live edge INTO Mud Mill / Suction Dredger (upgrade-hiding rule, CvCity.cpp 2301, cannot hide a live
   line); their own edges go to later columns (60 -> 80, 101 -> 115). Donor art paths are live (FPK). Buttons
   `hz_mud_mill.dds`, `hz_suction_dredger.dds` and all 8 build / 2 canal buttons do not exist yet (art_KA.tsv) - must
   exist before install (a missing button draws blank, not a crash).
4. **Canals**: `bCanMoveSeaUnits` is read (CvImprovementInfo.cpp 924, copied 1153; constructor default true at 76 is
   overwritten by the optional read, default false - harmless). The live engine already lets ships act / stand on such a
   plot (`isValidDomainForAction` 5712, `isCanMoveSeaUnits` 5524-5529) and already restricts the tag to coastal land
   (`canHaveImprovement` 3073 `isCoastalLand()` = any of 8 neighbours water, any size, CvPlot.cpp 1785-1802 - a 1-plot
   reservoir counts); E6 adds "or a cardinal canal neighbour". Precedent for a primary improvement drawn without a plot-art
   production: the installed Village Tank (same art define shape, `hz_impr_crater_lake.nif`, no KFM) - no crash risk known.
   A canal kills conflicting complementary layers when built (rule G1, 8069-8086) and its upgrade waits on a conflict.
5. **Polder merge**: the live WN entry has no PropertyManipulators; TechYieldChanges merge cell by cell
   (CvImprovementInfo.cpp 1091-1101) - the Gene Manipulation step stays. Re-home rows (`rehome_KA.tsv` = `content\r12\rehome_r12.tsv`)
   match the live WN lines (improvement 192, build 63); the build has no Terrain/FeatureStructs tied to later techs.
6. **Cut-off 26**: every PrereqTech of builds / improvements / units / tech-yield steps is column >= 27 (gen_ka --check;
   Irrigation 27, live WN comment). FeatureStructs techs (Bronze Working ...) only gate forest clearing inside our builds.
7. **Schema order** of all staged entries follows `C2C_CIV4UnitSchema.xml` BuildInfo (160-191 + the two new lines after
   FeatureChange) and `C2C_CIV4TerrainSchema.xml` ImprovementInfo (700-789); `bCanMoveSeaUnits` is declared (8, 781).
8. **Placeholders never placed**: Channel (E5 adds `getRiverChannel()==0` to CvPlot.cpp 11336-11338), reservoir / reclaim
   / levelling (E4 `getPlotTypeChange()==NO_PLOT`), Green the Desert (live TerrainChange rule 11338). Feature removal runs
   before the reshape (E4 hook sits before 11378), so the reservoir's forest etc. gives its production first.
9. **Carriers count**: notes_KA says the Ship Canal rule gives 16 units, carriers_KA.tsv lists 15 (Bulldozer and CEV
   included). Cosmetic.

## For the engineer (not KA's files)

- `hzChannelCapReached` calls `GC.getDefineINT(string)` + `findCity` + 25 plots on every legal Dig Channel test (worker AI
  scans many plots per turn). Cheap enough per call; cache the define in a static if the A1 profile shows it.
