# Round 6 "Atlas" - engine facts (read in the DLL source and live files, 2026-11-13)

`MOD` = mod root, `SRC` = `MOD\HorizonsDev\engine\c2c\Sources` (line numbers of this build), `PY` = `MOD\Assets\Python`,
`XML` = `MOD\Assets\XML`. "Inferred" marks every statement not read directly in code. Nothing was run in the game.

## Corrections found later in the round (coordinator, 2026-11-13; sources: R6_review_A.md, R6_review_B.md, bench run r6a)

* A2 `bAddsFreshWater`: makes only the wonder's OWN plot fresh (`CvPlot::isFreshWater`, CvPlot.cpp 1776-1819);
  neighbours and cities get nothing, yet the help prints "Acts as a source of fresh water". Do not use it; give
  the landmark building `bProvidesFreshWater` instead.
* A2 yields: the live tag is `<iYieldChange>` (three children read by position); `<iYield>` loads too.
* A6 movement: a feature's `iMovement` is ADDED to the terrain's (CvPlot.cpp 4449-4453); `bCountsAsPeak` adds +3 and
  PEAK_EXTRA_MOVEMENT.
* Start normalisation (`CvGame::normalizeRemoveBadFeatures`) deletes features near starting plots that give neither
  food nor production: give every natural wonder at least 1 food or 1 production.
* Start "sweetening" (`CvGame::normalizeAddExtras`, CvGame.cpp 1851 ff.) PLANTS a feature on every empty plot of a
  start's radius: the first feature by index with `iAppearance` > -1 (the default is 0!) and food + production > 0
  that `canHaveFeature`. Bench run r6b: the Maelstrom 17 times on one map. Every natural wonder needs
  `<iAppearance>-1</iAppearance>` (the guide's old rule "never iAppearance" was wrong).
* A corrupt / truncated .nif crashes the game silently at game start; a missing one is only logged by name in
  resmgr.log (bench runs s3dA-s3dC2).
* Events: ONE event is drawn on only 7-10 percent of turns (`iEventChancePerTurn` / EVENT_PROBABILITY_ROLL_SIDES)
  by weight from all possible triggers (live weights sum to about 72,000): a once-only story with a two-digit weight
  is practically never seen. Round 6 uses `iWeight -1` + the stateless pacer `hzAtlasStoryTurn` instead.
* Free great-person UNITS granted by events in space cities are Earth-only units and can never leave the city:
  grant free great SPECIALISTS instead (`CvCity::applyEvent` accepts any specialist type).
* An obsolete building is REMOVED from the city (`CvTeam::changeObsoleteBuildingCount`), not kept inactive.
* A `bFood` unit turns the city's whole food surplus into hammers and stops growth while it is queued.
* Re-adding an improvement is never traceless (author-AY, survey choice 3): `CvPlot::setImprovementType` fires
  `improvementBuilt` (CvPlot.cpp 7463-7466), and `CvEventManager.onImprovementBuilt` (1160-1219) CREATES a militia unit
  for IMPROVEMENT_FARM under Conscription; the DLL also resets the upgrade progress (7358-7363; Python can read only
  `getUpgradeTimeLeft`), pushes the improvement's culture again (7403-7406) and can make a city reassign its citizens
  (7473-7481). Removing one is what a pillage does (`improvementDestroyed`, 7468-7471). Never "remove, test, put back".
* Feature changes (`CvPlot::setFeatureType`, 6942-7087) are traceless and may replace a feature directly in one call,
  EXCEPT with GAMEOPTION_MAP_PERSONALIZED on a forest / jungle landmark plot: any change deletes the landmark and its
  signs (6980-6984), and removing the feature of an owned one angers nearby cities (6961-6979). Python cannot read
  landmarks. Removing a feature also drops an improvement that requires it (7065-7073).
* Python's `CyPlot.isCoastal()` is NOT the `isCoastal()` that `canHaveFeature` uses: the binding passes the world's
  OceanMinAreaSize (CyPlot.cpp, `isCoastal`), the DLL's own checks use the default -1 = any adjacent water / land
  whatever its size (CvPlot.cpp 1722-1741, CvPlot.h 221). They differ next to small lakes and inside small seas.
  `isCoastalLand`, `isAdjacentToLand` and `isNone` are not bound; a CyPlot off the map is still true in Python.

## Summary - the facts that most affect design

1. **New natural wonders work as module features.** `*_CIV4FeatureInfos.xml` and `*_CIV4ArtDefines_Feature.xml` load from
   `Modules\Horizons` by file-name suffix (two live modules do it: Pepper2000, Bad_Karma\War_Of_The_Worlds). The art file
   is XSD-validated (Caveman2Cosmos.xsd, strict element order); the FeatureInfos file (`x-schema:`) is not.
2. **The Type must contain `_PLATY_`** - that string alone makes the map script place it, the reveal popup fire, and the
   Pedia list it under "Natural Wonders". `FEATURE_PLATY_HZ_*` qualifies everywhere.
3. **The reveal popup looks for `ART_DEF_MOVIE_` + the text after `_PLATY_`** - for `FEATURE_PLATY_HZ_X` that is
   `ART_DEF_MOVIE_HZ_X`, a namespace round 1 already uses for building splashes (`ART_DEF_MOVIE_HZ_OLDUVAI_GORGE` ...).
   Name the features `FEATURE_PLATY_HZ_NW_<NAME>` (movie `ART_DEF_MOVIE_HZ_NW_<NAME>`) to avoid any clash. `.dds` works.
4. **Placement = `canHaveFeature` + no bonus + no other `_PLATY_` feature within 2 plots, one copy, random plot**,
   once, at map generation, by all 26 map scripts in `PrivateMaps` (incl. C2C_Sol). WorldBuilder / scenario maps and
   existing games get nothing. `canHaveFeature` refuses PEAK plots, plots with any feature or improvement; it does NOT
   test water/land - the terrain list (`TerrainBooleans`) is everything (Krakatoa, Great Barrier, Nukuoro, Shark Bay,
   Sugarloaf are water features today).
5. **On C2C_Sol every space plot is flat land** (`PLOT_LAND`; only Titan's methane seas and the Earth disc rim are
   water; hills/peaks only on Earth), so a space wonder needs nothing but its space terrain in `TerrainBooleans`.
   Feature `MapCategoryTypes` are read but never checked for placement (pedia line only).
6. **None of the 22 live natural wonders gives a tile yield except the Great Barrier (1F 0P 2C).** A wonder with
   `bCountsAsPeak` makes its plot impassable and yield-less (0 in `calculateNatureYield`) for a team without
   Mountaineering's `bCanPassPeaks`, unless a route is on it. `iHealthPercent` = health /100 to every city whose 37-plot
   square contains the plot (owned or not).
7. **A feature replaces the terrain's impassability** (`CvPlot::isImpassable`): a wonder without `bImpassable` on
   TERRAIN_SUN or TERRAIN_ORBIT (both `bImpassable`) would open that plot. Never list those two.
8. **The core volcano event can destroy a new wonder.** `EVENTTRIGGER_VOLCANO_ERUPTION_NEW` may pick any plot without
   a bonus; its guard `canDoNewVolcano` (`PY\EntryPoints\CvRandomEventInterface.py:5980`) protects a hard-coded list of
   the 22 old wonders only, then `doVolcanoPlot` overwrites the feature with FEATURE_VOLCANO_ACTIVE. Fix needed (one
   line: reject any feature whose Type contains `_PLATY_`), or accept the risk.
9. **`PrereqOrFeature` = construction-only, any listed feature on any plot of the city's CURRENT radius owned by the
   city's team** (or unowned when "Strict vicinity" is off, the default). Not re-checked later: the building stays on if
   the feature or the plot is lost. No AND variant. 182 live uses (Horizons uses it 4 times). Help line shown.
10. **Event triggers can require "one of N features"** (`FeaturesRequired`, any-of, no length limit) and pick the plot;
    the trigger text has NO argument for the feature name (`%s7` terrain, `%s8` improvement, `%s9` bonus ...), so
    either one trigger per wonder or an event `PythonHelp` that names it. With `bPickCity` the city is drawn FIRST and
    only its plots are searched (no retry) - for wonder events leave `bPickCity` out and use `bOwnPlot`; the city is
    then the player's nearest city to the plot.
11. **Python hooks**: trigger `PythonCanDo`(data), `PythonCanDoCity`(eTrigger, ePlayer, iCityId), `PythonCanDoUnit`
    (eTrigger, ePlayer, iUnitId), `PythonCallback`(data); event `PythonCanDo` / `PythonCallback` / `PythonExpireCheck` /
    `PythonHelp` (eEvent, data). All looked up by name in module `CvRandomEventInterface` (`PYRandomEventModule`). An
    exception = False / nothing / empty string.
12. **No era condition exists on triggers.** "Enter era N" = `OrPreReqs` all era-N techs + `ObsoleteTechs` all era-(N+1)
    or era-(N+2) techs (any one known blocks), `iWeight -1`, not recurring - or a `PythonCanDo` on `getCurrentEra()`.
13. **The capital**: `BUILDING_PALACE` (bCapital), never replaced, never obsolete, no continuous requirement ->
    `bPickCity` + `BuildingsRequired` BUILDING_PALACE + `iNumBuildings 1` always picks the capital.
14. **World units**: `iMaxGlobalInstances` on UnitInfo (first tag after Type); the limit counts units EVER CREATED
    (`CvGame::m_paiUnitCreatedCount`, never decremented) - a consumed worldship can never be built again.
    `iMaxPlayerInstances` counts living units. An outcome may carry `<EventTrigger>`: the pure-XML route to an
    event-only building for the city the unit stands in.
15. **Game script data belongs to BUG** (`BugData` pickles a dict into `CyGame` script data and rewrites it on every
    save): never call `CyGame.setScriptData` directly - use `SdToolKit.sdSetGlobal("Horizons", key, value)`. For the
    Great Survey a non-recurring `bGlobal` trigger is already a durable, saved "done" flag; no extra store is needed.

### Not determined

* Q14 era table (C14) was counted by a script over the merged tech XML; tech display names were taken from the last
  text file read (base, then modules) - which text file wins when two define one key was not checked in the loader.
* How the closed-source exe resolves a Python function name on `CvRandomEventInterface` (attribute vs. module dict):
  inferred to be an attribute lookup, so `from X import *` would work - not proven; use thin wrappers (C11).
* Whether a 3D natural-wonder model needs anything beyond `TILE_ART_TYPE_NONE` + one `FeatureArtPiece` (live wonders
  use exactly that; model scale behaviour not examined).
* Whether the AI values a natural-wonder plot (no NW-specific AI code found by grep; not studied further).

---

## A. Natural wonders as map features

### A1. Loading from a module

* Features: `LoadGlobalClassInfo(GC.m_paFeatureInfo, "CIV4FeatureInfos", "Terrain", L"/Civ4FeatureInfos/FeatureInfos/FeatureInfo", false, &GC.m_FeatureInfoReplacements)` (`SRC\CvXMLLoadUtilitySet.cpp:800`).
* Art: `LoadGlobalClassInfo(ARTFILEMGR.getFeatureArtInfo(), "CIV4ArtDefines_Feature", "Art", L"/Civ4ArtDefines/FeatureArtInfos/FeatureArtInfo", false)` (`:617`); movies the same way, `"CIV4ArtDefines_Movie"` (`:608`).
* `LoadGlobalClassInfo` (`:1793-1904`) loads the base file, then module files: with the MLF (this install,
  `MOD\Assets\Modules\MLF_CIV4ModularLoadingControls.xml`, Horizons `bLoad 1`) via `loadModControlArray` ->
  `MLFEnumerateFiles`, which matches the part of the file name from the last `_civ4` on, case-insensitive
  (`SRC\CvXMLLoadUtilitySetMod.cpp:288-310`). So `Horizons_AN_CIV4FeatureInfos.xml`, `Horizons_AN_CIV4ArtDefines_Feature.xml`
  and `Horizons_AN_CIV4ArtDefines_Movie.xml` all load.
* Validation: the parser is Xerces with `Val_Auto` + schema, and the error handler throws on warnings too
  (`SRC\CvXMLLoadUtility.cpp:61-77`, `CvXMLLoadUtility.h:31-52`). The art define header
  `xsi:noNamespaceSchemaLocation="..\..\Xml\Schema\Caveman2Cosmos.xsd"` is validated; the FeatureInfos header
  `xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml"` (XDR) is not (same as buildings; memory
  `horizons-pack.md`).
* Live module examples: `MOD\Assets\Modules\Pepper2000\P2K_CIV4FeatureInfos.xml` (25 features) +
  `P2K_CIV4ArtDefines_Feature.xml`; `Modules\Bad_Karma\War_Of_The_Worlds\AlienPlants_CIV4FeatureInfos.xml` (3).

FeatureArtInfo, exact XSD sequence (`XML\Schema\Caveman2Cosmos.xsd:277-319`; every element required, in this order):
`Type, bAnimated, bRiverArt, TileArtType, LightType, fScale, fInterfaceScale, Button, FeatureVariety+`;
FeatureVariety = `FeatureArtPieces (FeatureArtPiece+ = ModelFile+, Connections), FeatureDummyNodes, bGenerateRotations,
VarietyButton`. Live natural-wonder pattern (`XML\Art\CIV4ArtDefines_Feature.xml:2127-2147`):

```xml
<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\..\Xml\Schema\Caveman2Cosmos.xsd">
	<FeatureArtInfos>
		<FeatureArtInfo>
			<Type>ART_DEF_FEATURE_ULURU</Type>
			<bAnimated>0</bAnimated>
			<bRiverArt>0</bRiverArt>
			<TileArtType>TILE_ART_TYPE_NONE</TileArtType>
			<LightType>LIGHT_TYPE_SUN</LightType>
			<fScale>4</fScale>
			<fInterfaceScale>1.0</fInterfaceScale>
			<Button>Art/Terrain/Natural_Wonders/uluru/button.dds</Button>
			<FeatureVariety>
				<FeatureArtPieces>
					<FeatureArtPiece>
						<ModelFile>Art/Terrain/Natural_Wonders/Uluru/Uluru.nif</ModelFile>
						<Connections />
					</FeatureArtPiece>
				</FeatureArtPieces>
				<FeatureDummyNodes />
				<bGenerateRotations>0</bGenerateRotations>
				<VarietyButton>Art/Terrain/Natural_Wonders/uluru/button.dds</VarietyButton>
			</FeatureVariety>
		</FeatureArtInfo>
	</FeatureArtInfos>
</Civ4ArtDefines>
```

The feature's button = the art define's `Button` (`CvFeatureInfo::getButton`, `SRC\CvInfos.cpp:13395-13399`). Movie
define (`Horizons_CIV4ArtDefines_Movie.xml` pattern): `<MovieArtInfo><Type>ART_DEF_MOVIE_HZ_NW_X</Type><Path>Art/Movies/Horizons/hz_nw_x.dds</Path></MovieArtInfo>`.

### A2. Every tag `CvFeatureInfo::read` reads (`SRC\CvInfos.cpp:13473-13578`)

Plus `CvInfoBase::read` (Type, Description, Civilopedia, Help, Strategy, Button, bGraphicalOnly ...). All optional.

| tag | meaning (where used) | default |
|---|---|---|
| `ArtDefineTag` | feature art define | "" |
| `YieldChanges` (`<iYield>` x3 F/P/C) | added to the plot's base yield (`recalculateBaseYield`, `SRC\CvPlot.cpp:7939-7946`) | 0 |
| `RiverYieldChange` (`<iYield>` x3) | added if a river touches the plot (same place) | 0 |
| `iMovement` | movement cost | 0 |
| `iSeeThrough` | sight change | 0 |
| `iHealthPercent` | +-health/100 for cities (A6) | 0 |
| `iDefense` | defence % (`CvPlot::defenseModifier`, `CvPlot.cpp:4298`) | 0 |
| `iAdvancedStartRemoveCost` | | 0 |
| `iTurnDamage` | damage % per turn to units on it | 0 |
| `iWarmingDefense` | global warming defence | 0 |
| `iAppearance` | chance per 10000 to appear at map generation (`CvMapGenerator.cpp:554`) | 0 |
| `iDisappearance` | chance to vanish per turn (`CvPlot::doFeature` 10600-10607) - keep 0 | 0 |
| `iGrowth` | growth onto empty neighbours | 0 |
| `iPopDestroys` | population at which a city removes it | -1 |
| `bNoCoast` / `bCoastalOnly` / `bNoRiver` / `bRequiresRiver` / `bRequiresFlatlands` / `bNoAdjacent` / `bNoBonus` / `bNoCity` | placement (A3) | 0 |
| `bAddsFreshWater` | fresh water for neighbours | 0 |
| `bImpassable` | replaces the terrain's impassability (A6) | 0 |
| `bNoImprovement` | no improvement unless the improvement lists the feature in `FeatureMakesValids` (`CvPlot.cpp:2895`) | 0 |
| `bVisibleAlways` | | 0 |
| `bNukeImmune` | | 0 |
| `bCountsAsPeak` | plot acts as a peak (`isAsPeak`, `CvPlot.cpp:6546-6549`) | 0 |
| `OnUnitChangeTo` | feature a unit turns it into | "" |
| `FootstepSounds`, `WorldSoundscapeAudioScript`, `EffectType`, `iEffectProbability`, `GrowthSound` | sound / effects | - |
| `TerrainBooleans` (`<TerrainBoolean><TerrainType>..</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>`) | the ONLY terrain gate (A3) | none = never placeable |
| `iSpread` | spreads onto neighbours | 0 |
| `iCultureDistance` | extra culture distance (Realistic Culture) | 0 |
| `bIgnoreTerrainCulture` | terrain culture cost ignored ("oasis, floodplain, nat'l wonders", `CvCity.cpp:6430-6434`) | 0 |
| `bCanGrowAnywhere` | | 0 |
| `Categories` | int list | - |
| `MapCategoryTypes` | read; used only by `CvPlot::canBuild` for builds that ADD a feature (`CvPlot.cpp:3448`) and by the pedia (`CvGameTextMgr.cpp:30377-30384`); NOT by `canHaveFeature` | empty |
| `AfflictionCommunicabilityTypes` | only with OUTBREAKS_AND_AFFLICTIONS | - |
| `PropertyManipulators` | property sources (pollution etc.) | - |

No `HillsYieldChange`, no culture or commerce tag on features. Nothing else is read.

The 22 live wonders (`XML\Terrain\CIV4FeatureInfos.xml`). All have `bNoCity 1`, `bNukeImmune 1`, `bIgnoreTerrainCulture 1`
and (except Great Barrier) `bNoImprovement 1`, `bNoBonus 1`; soundscape ASSS_OASIS_SELECT_AMB (Auyantepui: jungle).
None has `iHealthPercent`, `iAppearance`, `MapCategoryTypes`, `RiverYieldChange`. **Yields: only Great Barrier (1/0/2).**

| feature | TerrainBooleans | iMove | iDef | peak | flat | other |
|---|---|---|---|---|---|---|
| AUYANTEPUI | GRASSLAND | - | - | 1 | 1 | bNoCoast |
| GREAT_BARRIER (2 plots) | COAST_TROPICAL | 5 | - | - | - | yields 1/0/2, iTurnDamage 15, iCultureDistance 2, water pollution -5 near |
| EVEREST | ICE, PERMAFROST, JAGGED, TUNDRA | 2 | - | 1 | - | |
| FUJI | ICE, PERMAFROST, JAGGED, TUNDRA | 1 | - | 1 | - | air pollution +5 near |
| AURORA (latitude 70-90) | ICE, TUNDRA, TAIGA | - | - | - | - | |
| BAIKAL | GRASSLAND, PLAINS, TAIGA | 1 | - | - | 1 | bNoCoast, bNoRiver, bAddsFreshWater |
| BARRINGER_CRATER | SCRUB, DESERT, BARREN | 1 | - | - | 1 | |
| BASALT_ORGAN | SALT_FLATS, BARREN, ROCKY | 1 | 25 | - | 1 | |
| DEVILS_TABLE | PLAINS, DESERT, SCRUB | 1 | 25 | - | - | |
| SOPKA | ICE, PERMAFROST, JAGGED, TUNDRA | 1 | - | 1 | 1 | air pollution +10 near |
| KRAKATOA | COAST, COAST_TROPICAL, SEA, SEA_TROPICAL | 1 | - | 1 | - | water feature; air pollution +10 |
| NGORONGORO_CRATER | PLAINS, GRASSLAND, SCRUB | 1 | - | - | 1 | bAddsFreshWater |
| NUKUORO | COAST_TROPICAL | 2 | - | - | - | water |
| PAMUKKALE | TAIGA, ICE, TUNDRA | 2 | - | - | 1 | bAddsFreshWater |
| PRAVCICKA_BRANA | PLAINS, ROCKY, SCRUB | 2 | 25 | - | 1 | |
| SHARK_BAY | COAST, COAST_TROPICAL | 2 | 25 | - | - | water |
| SINAI | DESERT, DUNES | - | - | 1 | 1 | |
| SUGARLOAF | COAST, COAST_TROPICAL, COAST_POLAR | - | - | 1 | - | water + bNoCoast = only coast-terrain water with no land neighbour (rare) |
| ULURU | DESERT, SCRUB | 1 | 25 | - | 1 | |
| VICTORIA_FALLS | LUSH, MUDDY, MARSH | 1 | - | - | 1 | bNoRiver, bAddsFreshWater |
| KILIMANJARO | SCRUB | 2 | - | 1 | - | |
| DEAD_SEA | SALT_FLATS, DESERT | 1 | - | - | 1 | bNoRiver |

(`iSeeThrough 1` on all but AURORA, BARRINGER, NGORONGORO.)

Other code that knows the old wonders by name: `IMPROVEMENT_NATURE_PRESERVE` lists 14 of them in `FeatureMakesValids`
(`XML\Terrain\CIV4ImprovementInfos.xml:2694-2860`, the only improvement allowed on a `bNoImprovement` wonder);
landmark-style buildings already exist with `PrereqOrFeature` on old wonders (BUILDING_GRAND_EARTH_FESTIVAL
`GreatWonders:6479`, Regular 50203 / 74798 / 81284 / 81393, zAnimals, Horizons FW); the volcano Python (A4 / summary 8).

Minimal new feature (tags as live; all others default):

```xml
<Civ4FeatureInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">
	<FeatureInfos>
		<FeatureInfo>
			<Type>FEATURE_PLATY_HZ_NW_EXAMPLE</Type>
			<Description>TXT_KEY_FEATURE_HZ_NW_EXAMPLE</Description>
			<Civilopedia>TXT_KEY_FEATURE_HZ_NW_EXAMPLE_PEDIA</Civilopedia>
			<ArtDefineTag>ART_DEF_FEATURE_HZ_NW_EXAMPLE</ArtDefineTag>
			<YieldChanges>
				<iYield>0</iYield>
				<iYield>1</iYield>
				<iYield>2</iYield>
			</YieldChanges>
			<iMovement>1</iMovement>
			<iSeeThrough>1</iSeeThrough>
			<bRequiresFlatlands>1</bRequiresFlatlands>
			<bNoCity>1</bNoCity>
			<bNoImprovement>1</bNoImprovement>
			<bNoBonus>1</bNoBonus>
			<bNukeImmune>1</bNukeImmune>
			<bIgnoreTerrainCulture>1</bIgnoreTerrainCulture>
			<TerrainBooleans>
				<TerrainBoolean>
					<TerrainType>TERRAIN_DESERT</TerrainType>
					<bTerrain>1</bTerrain>
				</TerrainBoolean>
			</TerrainBooleans>
			<WorldSoundscapeAudioScript>ASSS_OASIS_SELECT_AMB</WorldSoundscapeAudioScript>
		</FeatureInfo>
	</FeatureInfos>
</Civ4FeatureInfos>
```

### A3. `CvPlot::canHaveFeature(eFeature, bOverExistingFeature = false)` (`SRC\CvPlot.cpp:5355-5387`)

Returns false if any of:
1. the plot already has a feature (unless `bOverExistingFeature`; Python's `CyPlot.canHaveFeature` always passes false,
   `CyPlot.cpp:202-205`);
2. the plot has an improvement that does not list the feature in `FeatureMakesValids`;
3. `isPeak()` = plot type PLOT_PEAK (`:6541`);
4. `bNoCity` and a city is on the plot;
5. the plot's terrain is not in `TerrainBooleans`;
6. `bNoBonus` and the plot has a bonus;
7. `bRequiresFlatlands` and the plot is HILLS;
8. `bNoCoast` and `isCoastal()` - for land: a water neighbour; for WATER plots: a land neighbour (`:1722-1742`);
9. `bCoastalOnly` and not coastal;
10. `bNoRiver` and a river; `bRequiresRiver` and no river;
11. `bNoAdjacent` and a neighbour has the same feature.

There is no land/water test: **WATER plots: yes** (terrain list decides; live: Krakatoa, Great Barrier, Nukuoro, Shark
Bay, Sugarloaf). **HILLS: yes** unless `bRequiresFlatlands`. **PEAK plots: never.** A "mountain" wonder is a feature
with `bCountsAsPeak` on flat land or hills (Everest, Fuji, Kilimanjaro ...).

### A4. The placement script and the reveal

**When placed.** `CvMapGeneratorUtil.placeC2CBonuses()` ends with `NaturalWonders.NaturalWonders().placeNaturalWonders()`
(`PY\CvMapGeneratorUtil.py:1556` def, `:1744-1746`). Called from `afterGeneration` of 24 scripts in `MOD\PrivateMaps`
(C2C_Arboria ... C2C_Totestra, **incl. `C2C_Sol.py:1195`**, before `fixEarthClimate`, which keeps a natural wonder's
water terrain, `:1187-1189`); C2C_World.py:4667 and C2C_World_Remixed.py:4632 call `placeNaturalWonders()` directly.
`.CivBeyondSwordWBSave` maps (PrivateMaps, PublicMaps, Multimaps) run no map script: **no wonders there** (inferred
from the absence of any call in `PY\pyWB\CvWBDesc.py`). It never runs in a game already started.

**What it does** (`PY\Platyping\NaturalWonders.py:14-80`), for each FeatureInfo whose Type contains `FEATURE_PLATY_`,
in feature index order:
* candidate = every map plot with no bonus, `canHaveFeature`, and no `FEATURE_PLATY_*` feature within a square of
  radius 2 (radius 3 for big wonders); Aurora also needs latitude 70-90;
* ONE copy on a random candidate (`setFeatureType(iFeature, 0)`, variety 0); a big wonder also puts a second copy on a
  random suitable neighbour (no neighbour -> next candidate);
* it does NOT check whether the feature already exists on the map (calling it in a running game would add duplicates).

Hard-coded lists (`:10-12`): `lBigWonder = ["FEATURE_PLATY_GREAT_BARRIER"]`; `lLatitude = [("FEATURE_PLATY_AURORA", 70, 90)]`;
`iFirstGold = 50`. New wonders need no entry unless they are two-plot or latitude-bound (then edit the script).

**Reveal.** `Assets\Config\init.xml:106` loads `Assets\Config\NaturalWonders.xml` = `<mod id="NaturalWonders"
module="NaturalWonder_EM"><event type="plotRevealed" function="onPlotRevealed"/>`; the cityBuilt / cityRazed handlers
are commented out in BOTH files, so `placeWonderBuilding` / `findNewCity` are never called (dead code inside a `'''`
string, `PY\Platyping\NaturalWonder_EM.py:18-28`; no exception). The DLL fires `plotRevealed` only when a team's
revealed flag changes false->true (`SRC\CvPlot.cpp:9497-9500`) - placing a wonder on an already revealed plot
triggers nothing. `checkReveal` (`NaturalWonders.py:83-150`): skips NPC teams and WorldBuilder; first team to see it
(no other PC team has the plot revealed) -> every member gets `50 x gamespeed%` gold and a message; others get a
"first discovered by" message; the active player gets a popup `BUTTONPOPUP_PYTHON_SCREEN` "showWonderMovie"
(data1 = feature, data3 = 3) and a message with the feature button.

**Popup** (`PY\Screens\CvWonderMovieScreen.py:37-43, 47-52, 102-104, 122-123`): movie type 3 looks up
`ART_DEF_MOVIE_` + `sType[sType.find("_PLATY_")+7:]`; missing define -> `CvArtFileMgr::getMovieArtInfo` returns the
"ERROR" define or NULL (`SRC\CvArtFileMgr.cpp:45-63`; no "ERROR" movie exists) -> no popup. `.bik` / `.nif` play as a
movie; **`.dds` is shown as a still** (`addDDSGFC`, 720x480 at 16,42) and after 3 seconds the info panel shows the
feature's `Civilopedia` text. Header = feature Description. Graphic option "no movies" suppresses it.

### A5. Space terrain on C2C_Sol

`PrivateMaps\C2C_Sol.py`: `generatePlotTypes` starts with `PLOT_LAND` everywhere (`:680`), sets only the Earth disc rim
and Titan's methane plots to `PLOT_OCEAN` (`:681-684`) and gives hills / peaks only to Earth plots (`:689-715`). All
bodies and all space are flat land. Terrains (`:749-875`): Luna mix LUNAR_REGOLITH / MARE / HIGHLAND / RILLE / DOME;
Venus VENUS / _LOWLANDS / _HIGHLANDS; Mars MARTIAN_PLAINS / BARREN / ROCKY / PERMAFROST / DESERT / DUNES + MARTIAN_ICE
caps; single terrains SUN, MERCURY, JUPITER, SATURN, URANUS, NEPTUNE, IO, EUROPA, GANYMEDE, CALLISTO, TITAN,
ENCELADUS, UMBRIEL, TRITON; METHANE_OCEAN (water); a few ASTEROID_SURFACE plots in the belt; KUIPER_BELT_OBJECT pairs;
background ORBIT, CISLUNAR_SPACE, INNER_ / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE. Space features placed first by
`addSpaceFeatures` (`:1007-1049`: craters on Luna, small moons and rings next to the giants, asteroids, sednoids, Oort
cloud) block those plots.

So for `canHaveFeature` and the script a space plot is a flat land plot with no bonus (unless one was placed) and no
river: `TerrainBooleans` of the body's terrain is enough; `bRequiresFlatlands` is harmless; `bNoCoast` only matters
next to Titan's seas. Space terrain facts (`Modules\Pepper2000\P2K_CIV4TerrainInfos.xml`): yields 0F 0P 2C (bodies) or
1C (space); **TERRAIN_SUN and TERRAIN_ORBIT are `bImpassable`** (a feature would override that, A6); every terrain
carries `MapCategoryTypes` (e.g. LUNAR, MARTIAN, VENUSIAN, TITANIC, SOLAR_SYSTEM + JOVIAN for the giants and their
moons). Map categories do not apply to features (A2). A body is small: one wonder per body occupies a 5x5 exclusion
square; two wonders on the same small body need more than 2 plots between them.

### A6. How a wonder plot works for a city

* Workable like any plot of the city radius (`CvCity::canWork`, `SRC\CvCity.cpp:1741-1795`) if it has any yield > 0
  (`hasYield`, `CvPlot.cpp:8267`). Yield = terrain + plot type + feature + river (`recalculateBaseYield`
  `:7915-7953`) + extra yield (`calculateYield` `:8145-8180`). `bNoImprovement` does not touch yields; it only blocks
  improvements (and so improvement yields). The 21 yield-less live wonders yield only their terrain's base.
* `bCountsAsPeak`: `isAsPeak()` true -> `isImpassable(team)` true unless the team has `bCanPassPeaks`
  (TECH_MOUNTAINEERING, `XML\Technologies\CIV4TechInfos.xml:11408`) (`CvPlot.cpp:5600-5615`); an impassable peak-like
  plot has nature yield 0 unless it has a route (`calculateNatureYield` `:8018-8053`), so it is unworkable unless
  event `PlotExtraYields` gave it extra yield. Peak defence / movement / culture distance / build time rules apply.
* `isImpassable`: with a feature the FEATURE's `bImpassable` is used instead of the terrain's (`:5612-5614`).
* `iHealthPercent` (`CvCity::updateFeatureHealth` / `calculateFeatureHealthPercent`, `CvCity.cpp:8096-8155`): summed
  over all 37 plots around the city (`plots(NUM_CITY_PLOTS)`, owned or not, regardless of the city's current radius);
  good health = sum/100 (100 = +1 health); bad health is scaled down for cities below 7 population.
* Features never spread onto or replace a feature (`doFeature` returns at once on a plot with a feature, `:10599-10609`).
  Global warming may change the terrain under a wonder; `setTerrainType` (`:6878ff`) does not remove features.

### A7. Pedia

`PY\Screens\Pedia\Pedia.py:1070-1085`: the Natural Wonders list = every FeatureInfo whose Type contains `_PLATY_` and
`bGraphicalOnly` is 0, sorted by Description; `:579-582` files a jump to such a feature under the same sub-category.
New `FEATURE_PLATY_HZ_*` appear automatically. The page (`PediaFeature.py:58-163`) shows Description, the art button,
`Civilopedia` text, "buildings enabled" = every building with `PrereqOrFeature` on it (A8 buildings show up here!),
growth / vanish chances, yields, hazard, warming defence and `CyGameTextMgr().getFeatureHelp` (incl. map-category lines).

---

## B. Buildings near a feature

### B8. `PrereqOrFeature`

* XML (live, `Modules\Horizons\Horizons_OW_CIV4BuildingInfos.xml:695-700`):
  ```xml
  <PrereqOrFeature>
  	<PrereqFeature>
  		<FeatureType>FEATURE_ASTEROIDS</FeatureType>
  		<bPrereqFeature>1</bPrereqFeature>
  	</PrereqFeature>
  </PrereqOrFeature>
  ```
  Several `PrereqFeature` = OR. Schema `C2C_CIV4BuildingsSchema.xml:1175-1183` (not in BuildingInfo's content model -
  same harmless quirk as PrereqOrTerrain; the file is not validated).
* Read: `SetVariableListTagPair(&m_pbPrereqOrFeature, L"PrereqOrFeature", GC.getNumFeatureInfos())`
  (`SRC\CvBuildingInfo.cpp:2652`).
* Checked only in `CvCity::isValidTerrainForBuildings` (`SRC\CvCity.cpp:20296-20325`) <- `isValidBuildingLocation`
  (`:18289-18320`) <- `canConstructInternal` inside `if (!bTestVisible && !bExposed)` (`:2685`) and `setFreeBuilding`
  (`:14749`). The test: some plot of `plots()` = the city's CURRENT radius (`getNumCityPlots()`, `CvCity.h:165`) has
  the feature AND (plot team == city team, OR plot unowned and game option GAMEOPTION_EXP_STRICT_VICINITY off - default
  off, `XML\GameInfo\CIV4GameOptionInfos.xml:396-399`). The city's own plot counts.
* **Construction-only**: `CvCity::checkBuildings` (`:20430ff`, the continuous test) checks replacement, bonuses,
  fresh water, civics, war, power, population, religion - not terrain / feature / improvement. A built landmark keeps
  working after the wonder plot is lost or the feature removed (inferred consequence).
* No AND variant for features (`PrereqAndTerrain` exists for terrains). No map-category coupling (the building's own
  `MapCategoryTypes` are checked separately, `:18315`).
* Help line: "Requires A or B in city vicinity" (`CvGameTextMgr.cpp:24018-24032`, TXT_KEY_IN_CITY_VICINITY); the
  feature pedia lists the building (A7).
* Live count: 182 `<PrereqOrFeature>` blocks (Regular 53, Cultures module 47, P2K 44, zAnimals 10, GreatWonders 9,
  SpecialBuildings 7, GroupWonders 6, NationalWonders 2, Horizons FW 2 / HI 1 / OW 1; +1 in `Modules\zWIP`). Existing natural-wonder lists:
  BUILDING_GRAND_EARTH_FESTIVAL (7 wonders + CRATER, CAVES), Regular 50203 (the four volcano wonders), etc.
* Same breath: `PrereqOrTerrain` / `PrereqAndTerrain` (`<PrereqTerrain><TerrainType/><bPrereqTerrain>1`; owned plots
  only; TERRAIN_PEAK matches `isAsPeak`, TERRAIN_HILL matches hills, `:20197-20270`) and `PrereqOrImprovement`
  (`<ImprovementType>` list, owned plots only, `:20277-20292`). All three: current radius, construction-only.

---

## C. Events

### C9. Plot conditions and how the plot / city are picked

Trigger tags read (`CvEventTriggerInfo::read`, `SRC\CvInfos.cpp:22607-22767`); plot test `CvPlot::canTrigger`
(`SRC\CvPlot.cpp:11996-12157`), every list = ANY of:

| tag | test |
|---|---|
| `bOwnPlot` | plot owner == the player |
| `iPlotType` (0 peak, 1 hills, 2 land, 3 ocean) | exact plot type |
| `FeaturesRequired` `<FeatureType>` | plot feature in list (`NONE` = no feature, live line 96) |
| `TerrainsRequired` `<TerrainType>` | terrain in list |
| `ImprovementsRequired` `<ImprovementType>` | improvement in list |
| `BonusesRequired` `<BonusType>` | bonus (as the player sees it if `bOwnPlot`) |
| `RoutesRequired` `<RouteType>` | route in list and no city on the plot |
| `bUnitsOnPlot` + `UnitsRequired` + `iNumUnits` | one of the player's qualifying units stands there |
| `bPrereqEventPlot` + `PrereqEvents` | same plot as the prereq event's data |
| `iNumPlotsRequired` N | at least N qualifying plots must exist; switches plot picking on |

Picking (`CvPlayer::initTriggeredData`, `SRC\CvPlayer.cpp:20911-21123`):
* `bPickCity`: ONE city is drawn first among cities passing `CvCity::isEventTriggerPossible` (`pickTriggerCity`
  `:22971-22999`; the city test does not look at plots), then only that city's 37 plots (`plots(NUM_CITY_PLOTS, true)`,
  city plot excluded, any owner unless `bOwnPlot`) are searched; none -> no event this time (no retry with another city).
* no `bPickCity`: every plot of the map is tested (`:21082-21093`); a random qualifying plot is taken and the city =
  `findCity(plot, the player)` = the player's nearest city, any area (`:21104-21109`).
* without plot conditions the plot = the city's plot (`:21118-21121`) - plot effects of the event then hit the city tile.

"One of 60 features": yes, `FeaturesRequired` with 60 `<FeatureType>` entries (a vector, `SetOptionalVector`).
Trigger texts get these arguments (`:21372-21384`): %s1 other civ adjective, %s2 city, %s3 unit, %s4 religion, %s5
building, %s6 other player's city, %s7 terrain, %s8 improvement, %s9 bonus, %s10 route, %s11 corporation - **no
feature**. WorldNewsTexts (`:21393-21403`): %s1 own civ adjective, %s2 city, %s3 religion, %s4 other civ, %s5 other city,
%s6 corporation. To name the wonder: one trigger per wonder, or an event `PythonHelp` (C11) that reads the plot.

Pattern for a wonder event (inferred from the above; same tags as live `EVENTTRIGGER_FORTIFIED_CAVE_IN_DISREPAIR`,
`XML\Events\CIV4EventTriggerInfos.xml:15000-15024`, which picks an own plot with an improvement):

```xml
<iPercentGamesActive>100</iPercentGamesActive>
<iWeight>100</iWeight>
<iNumPlotsRequired>1</iNumPlotsRequired>
<bOwnPlot>1</bOwnPlot>
<FeaturesRequired>
	<FeatureType>FEATURE_PLATY_ULURU</FeatureType>
	<FeatureType>FEATURE_PLATY_HZ_NW_EXAMPLE</FeatureType>
</FeaturesRequired>
```

### C10. Plot effects of an event (`CvPlot::canApplyEvent` / `applyEvent`, `SRC\CvPlot.cpp:12159-12276`)

Tags on EventInfo: `FeatureType` + `iFeatureChange`, `ImprovementType` + `iImprovementChange`, `BonusType` +
`iBonusChange`, `RouteType` + `iRouteChange`, `PlotExtraYields`. Checked in `CvPlayer::canDoEvent` (`:21550-21556`),
applied at `:21895-21901` to the trigger data's plot.

| effect | can apply when | does |
|---|---|---|
| `iFeatureChange` > 0 | no improvement AND `canHaveFeature(feature)` (so: no feature yet, terrain listed, not peak ...) | `setFeatureType(feature)` |
| `iFeatureChange` < 0 | plot has a feature | removes ANY feature (a natural wonder too!) |
| `iImprovementChange` > 0 | improvement differs and `canHaveImprovement` (blocked by `bNoImprovement` unless FeatureMakesValid) | sets it |
| `iImprovementChange` < 0 | plot has an improvement | removes it |
| `iBonusChange` > 0 | `canHaveBonus` (blocked by `bNoBonus`) | sets the bonus |
| `iBonusChange` < 0 | plot has a bonus | removes it |
| `iRouteChange` > 0 | always | sets the route |
| `iRouteChange` < 0 | plot has a route and no city | removes it |
| `PlotExtraYields` | always | ADDS (`setExtraYield` is `+=`, `:7957-7965`) permanent extra yield |

### C11. Python hooks in this build

All calls go to module `PYRandomEventModule` = `"CvRandomEventInterface"` (`SRC\CvDefines.h:161`) by function name;
the Python function receives ONE tuple (`argsList`):

| XML tag (on) | called from | argsList | must return |
|---|---|---|---|
| `PythonCanDo` (trigger) | `CvPlayer::initTriggeredData` `:21337-21357` | `(EventTriggeredData,)` - may be modified | bool |
| `PythonCanDoCity` (trigger) | `CvCity::isEventTriggerPossible` `CvCity.cpp:18329-18339` | `(eTrigger, ePlayer, iCityId)` | bool |
| `PythonCanDoUnit` (trigger) | `CvUnit::getTriggerValue` `CvUnit.cpp:25001-25010` | `(eTrigger, ePlayer, iUnitId)` | bool |
| `PythonCallback` (trigger) | `CvPlayer::trigger` path `:20825-20828` | `(EventTriggeredData,)` | - |
| `PythonCanDo` (event) | `CvPlayer::canDoEvent` `:21710-21716` | `(eEvent, EventTriggeredData)` | bool |
| `PythonCallback` (event) | `CvPlayer::applyEvent` `:22041-22044` | `(eEvent, EventTriggeredData)` | - |
| `PythonExpireCheck` (event) | `CvPlayer::checkExpireEvent` `:22753-22760` | `(eEvent, EventTriggeredData)` | bool (True = expire) |
| `PythonHelp` (event) | `CvGameTextMgr` `:33351-33356` | `(eEvent, EventTriggeredData)` | unicode string |

EventTriggeredData fields used live: `ePlayer`, `iPlotX`, `iPlotY`, `iCityId`, `eReligion` ...
(`CvRandomEventInterface.py:163-168` `expireHolyMountain1`). On an exception the exe's `callFunction` returns false and
`Cy::call` returns the default (`SRC\CvPython.h:343-354`): False / no effect / empty string; the traceback goes to
PythonErr.log; an assert dialog only in an assert build (`FPythonAssert`, `CvPython.h:17`).

Live pattern (`XML\Events\CIV4EventTriggerInfos.xml:5110-5138`, `CvRandomEventInterface.py:4740-4754`):

```xml
<bPickCity>1</bPickCity>
<PythonCanDoCity>canTriggerSailingFounded</PythonCanDoCity>
```
```python
def canTriggerSailingFounded(argsList):
  ePlayer = argsList[1]
  iCity = argsList[2]
  city = GC.getPlayer(ePlayer).getCity(iCity)
  if city is None:
    return False
  ...
```

`from SomeModule import *` at the end of CvRandomEventInterface.py: the function would become an attribute of the
module; whether the exe looks functions up as module attributes is **inferred** (closed source), not proven. Safer and
self-evidently working: thin wrappers in CvRandomEventInterface.py with a lazy import, e.g.
`def hzAtlasSurvey(argsList):` / `import HzAtlas` / `return HzAtlas.survey(argsList)`. The file header says "no
other modules should import this"; the live `EventSigns.py` and `CvAppInterface.py:59` do import it anyway.

### C12. Capital-only events

`BUILDING_PALACE` (`XML\Buildings\NationalWonders_CIV4BuildingInfos.xml:6372-6416`): `bCapital 1`,
`bGovernmentCenter 1`, `iMaxPlayerInstances 1`, `MAPCATEGORY_EARTH`, no ObsoleteTech, no ReplacementBuildings, no
continuous requirement. It is the only `bCapital` building in XML and modules (grep). No palace chain to list.
`bPickCity` + `BuildingsRequired` (`<Building>BUILDING_PALACE</Building>`) + `iNumBuildings 1` -> the capital
(`CvCity::isEventTriggerPossible` `:18341-18355` needs `iNumBuildings > 0` too). Alternative: `PythonCanDoCity` returning
`city.isCapital()` (bound, `CvPythonCityLoader.cpp:77`). A capital founded off Earth (Palace is Earth-only) is a corner
case not examined.

### C13. "On entering an era" in pure XML

Triggers have no era field (read list above; `TriggerText`'s `<Era>` only filters texts). Tech tests in
`CvPlayer::isEventTriggerPossible` (`:23055-23099`): `ObsoleteTechs` `<ObsoleteTech>` = ANY known blocks;
`OrPreReqs` `<PrereqTech>` = any one known; `AndPreReqs` `<PrereqTech>` = all known. Non-recurring triggers fire once
(`isTriggerFired`, `:23066-23069`). `iWeight -1` = tested every turn outside the random roll (`doEvents` `:22641-22647`).
A player's current era = highest era of any known tech (`CvTeam.cpp:5282-5285`).

Cleanest form, one trigger per era N:
```
iWeight -1, bRecurring 0, iPercentGamesActive 100
OrPreReqs   = every enabled tech of era N
ObsoleteTechs = every enabled tech of era N+2   (any one known blocks)
bPickCity 1 + BuildingsRequired BUILDING_PALACE + iNumBuildings 1  (if the choice grants a capital building)
```
At install, a player whose current era is E (it knows era-E techs and, by definition of the current era, no era-E+1
tech) gets **two** popups: era E-1 (blocked only by an era-E+1 tech) and era E; era E-2 and older are blocked. With
`ObsoleteTechs` = era N+1 the trigger means exactly "current era == N" (one popup at install), but an era passed within
a single turn (two techs at once, free techs, trade) then loses its spirit. `PythonCanDo` returning
`GC.getPlayer(data.ePlayer).getCurrentEra() >= N` is the alternative if Python is acceptable. Every choice must be
always applicable (ROUND5_GUIDE rule 9), the capital building must not already exist in that city.

Note for every new trigger: `iPercentGamesActive` is rolled only at game start (`CvGame::initEvents` `:9558-9567`,
stored in the save, `:8463-8477`); a trigger added to an already running game is always active.

### C14. Eras: enabled techs and entry techs

Source: `XML\GameInfo\CIV4EraInfos.xml` (14 eras, no module era file), `XML\Technologies\CIV4TechInfos.xml` + every
`Modules\**\*CIV4TechInfos.xml` (944 techs after merging same-Type entries; XML comments skipped, so comment-blanked
techs are not counted at all), names from `XML\GameText\Global_CIV4GameText.xml` (no module overrides an era key).
Counted by a throw-away Python script (real XML parser); "disabled" = `<bDisable>1</bDisable>`.

| idx | Type | shown as | techs | disabled | **enabled** | entry techs (iGridX, iGridY, iCost) |
|---|---|---|---|---|---|---|
| 0 | C2C_ERA_PREHISTORIC | Prehistoric | 99 | 1 | **98** | CAVE_DWELLING (1,1,3), NOMADISM (1,9,3), LANGUAGE (1,17,3), SCAVENGING (2,5,4), GATHERING (2,13,4) |
| 1 | C2C_ERA_ANCIENT | Ancient | 94 | 0 | **94** | SEDENTARY_LIFESTYLE (19,9,74), IDEOGRAMS (20,3,84), ARCHERY (20,5,84), AGRICULTURE (20,9,84), COMMUNITY (20,17,84) |
| 2 | C2C_ERA_CLASSICAL | Classical | 59 | 0 | **59** | CLASSICAL_LIFESTYLE (32,11,401), SHIP_BUILDING (33,1,448), ARISTOCRACY (33,3,448), MILITARY_TRAINING (33,5,448), IRON_WORKING (33,7,448), MATHEMATICS (33,9,448) |
| 3 | C2C_ERA_MEDIEVAL | Medieval | 54 | 0 | **54** | MEDIEVAL_LIFESTYLE (41,9,1040), THEOLOGY (42,1,1132), ENGINEERING (42,7,1132), CIVIL_SERVICE (42,9,1132), FIRE_BRIGADES (42,11,1132) |
| 4 | C2C_ERA_RENAISSANCE | Renaissance | 59 | 0 | **59** | RENAISSANCE_LIFESTYLE (50,9,2208), PRINTING_PRESS (51,5,2364), GUNPOWDER (51,7,2364), HUMANISM (51,9,2364), ASTROLABE (51,15,2364) |
| 5 | C2C_ERA_INDUSTRIAL | Industrial | 67 | 0 | **67** | INDUSTRIAL_LIFESTYLE (61,9,4925), PHOTOGRAPHY (62,1,5187), MARINE_BIOLOGY (62,3,5187), DEPUTIZATION (62,5,5187), STEAM_POWER (62,9,5187) |
| 6 | C2C_ERA_ATOMIC | Atomic | 102 | 0 | **102** | ATOMIC_LIFESTYLE (71,9,9094), CAO_DAI (72,1,9484), ABSTRACT_MATHEMATICS (72,3,9484), PROPAGANDA (72,7,9484), INDUSTRIALISM (72,13,9484) |
| 7 | C2C_ERA_INFORMATION | Information | 79 | 0 | **79** | INFORMATION_LIFESTYLE (86,9,19246), STEALTH (87,1,19916), FORENSICS (87,3,19916), GENE_MANIPULATION (87,5,19916), PLANETARY_EXPLORATION (87,7,19916) |
| 8 | C2C_ERA_NANOTECH | Nanotech | 85 | 0 | **85** | NANOTECH_LIFESTYLE (99,9,35299), NANO_ARCHITECTURE (100,1,36429), ADVANCED_ENVIRONMENTAL_SYSTEMS (100,3,36429), BIOMETRIC_WARFARE (100,5,36429), THOUGHT_SCANNING (100,7,36429) |
| 9 | C2C_ERA_TRANSHUMAN | Transhuman | 76 | 0 | **76** | TRANSHUMAN_LIFESTYLE (110,9,61449), DEEP_SPACE_COLONIES (111,1,63426), ARTIFICIAL_PHOTOSYNTHESIS (111,3,63426), UNIFICATION_PHYSICS (111,7,63426), BINARY_LEGISLATION (111,9,63426) |
| 10 | C2C_ERA_GALACTIC | **Stellar** | 66 | 15 | **51** | GALACTIC_LIFESTYLE (123,9,122420), ANTIMATTER_PRODUCTION (124,1,126324), COLONY_ARCOLOGY (124,5,126324), PARATERRAFORMING (124,11,126324), ASTROECOLOGY (124,15,126324) |
| 11 | C2C_ERA_COSMIC | Cosmic | 51 | 51 | **0** | - |
| 12 | C2C_ERA_TRANSCENDENT | Transcendent | 52 | 52 | **0** | - |
| 13 | C2C_ERA_FUTURE | Future | 1 | 1 | **0** | - |

(All TECH_ prefixes dropped.) Every playable era from Ancient on opens with a `*_LIFESTYLE` tech at the lowest grid
column; the Stellar era's is still named "Galactic Lifestyle". Eras 11-13 are unreachable (all techs disabled), so an
era-spirit set ends at Stellar; for Transhuman and Stellar the "era N+2" obsolete list is empty (nothing blocks).
No tech tag marks "first of era"; nothing else era-related was found on TechInfo besides `<Era>`.

---

## D. Worldships (batch AO)

### D15. Population removal, world limit, owner building

* Embedded outcome Python may call `CyCity.changePopulation(-n)` and `changeHasBuilding(i, True)` on
  `plot.getPlotCity()` - both bound (`CvPythonCityLoader.cpp:115, 337`). `changePopulation` = `setPopulation(pop + n)`
  with NO lower clamp (`CvCity.cpp:6907-6982`, only an assert): the Python must keep the city at >= 1 (test in
  `isPossible`, not only in `doOutcome`). Rules for the blocks (no comments before the first line, try/except, module
  name in `<PythonName>`, default `bKill` consumes the unit, `isPossible` re-run before execute): `staging\OU\notes_OU.md`
  :164-258 and `staging\QP\notes_QP.md`:100-160. The DLL's own `<iPopulationBoost>` only takes the number given
  (`CvOutcome.cpp:1149-1153`, applied to `findCity(unit plot, owner)`); a negative value would subtract (inferred: no
  sign check in the code).
* World limit: `<iMaxGlobalInstances>1</iMaxGlobalInstances>` on UnitInfo, directly after `<Type>`
  (`XML\Schema\C2C_CIV4UnitSchema.xml:1788-1791`; read `CvUnitInfo.cpp:4051`). Live: `UNIT_SPARTACUS`
  (`XML\Units\U_Land_CIV4UnitInfos.xml:48248-48249`), 404 heroes in `Modules\Cultures\Cultures_Heroes_CIV4UnitInfos.xml`.
  `CvGame::isUnitMaxedOut` = units EVER created (`CvGame.cpp:4979-4990`, incremented in `CvUnit::init` `:398`, never
  decremented) -> **after the worldship is consumed no second one can be built anywhere**. `iMaxPlayerInstances`
  counts living units (`CvPlayer.cpp:13744-13765`), so a national limit refills; GAMEOPTION_NO_NATIONAL_UNIT_LIMIT
  lifts national limits only. NPCs cannot build world units (`CvPlayer.cpp:6520`).
* Pure XML owner building: an `<Outcome>` may carry `<EventTrigger>` (`CvOutcome.cpp:1507`, live
  `UNIT_LAWYER` -> `EVENTTRIGGER_LAWYER_LITIGATION`, `U_Land_CIV4UnitInfos.xml:34333-34340`). On execute, if the trigger
  has `bPickCity` and the unit stands in a city, `initTriggeredData(trigger, true, that city)` (`CvOutcome.cpp:1292-1302`)
  -> the trigger's events fire with that city, so an event with `Building` + `iBuildingChange 1` grants it there.
  Preconditions in `isPossible` (`:535-558`): `isEventTriggerPossible(trigger, bIgnoreActive=true)` (weight must not
  be 0: `iWeight 0` = impossible, `:23035-23038`), the city passes the trigger's city test, the plot passes `canTrigger`.
  Catch: such a trigger also takes part in the ordinary random roll if `iWeight` > 0 and its conditions hold; guard it
  (e.g. `PythonCanDo` that refuses unless a flag set by the outcome Python is present) or grant the building from the
  outcome's `doOutcome` Python (`changeHasBuilding`, the OU-proven route) - simpler.

### D16. "Owns building X" follow-ups

Confirmed (`CvPlayer.cpp:20980-20996`): without `bPickCity`, `BuildingsRequired` + `iNumBuildings N` = sum of
`getBuildingCount` over the list >= N (owned copies, active or not: counted in `setupBuilding` ->
`handleBuildingCounts`, `CvCity.cpp:14358-14362`). With `bPickCity` + `BuildingsRequired` + `iNumBuildings 1` the
picked city must have one ACTIVE building of the list (`CvCity.cpp:18341-18355`) and `%s5` names it (`:21205-21224`).

---

## E. Script data

`CyPlot.get/setScriptData` (`CvPythonPlotLoader.cpp:146-147`), `CyGame`, `CyPlayer`, `CyCity` and `CyUnit` all exist;
plot script data is saved with the plot (`CvPlot.cpp:10584-10590`). Users: `BUG\BugData.py:215-223` owns CyGame
script data (one pickled dict, loaded at OnLoad, rewritten in `_handleOnPreSaveEvent` `BugEventManager.py:325-330`);
`Contrib\SdToolKit.py` (API on top of BugData: `sdGetGlobal / sdSetGlobal(ModID, var, val)`, `:72-90`) used by
Revolution, DynamicCivNames, EventSigns ...; WorldBuilder screens edit plot / unit / city script data.

Recommendation for "Great Survey done / declined": make the survey trigger `bGlobal 1`, non-recurring: once any player
fires it, `setTriggerFired` marks it for every player (`CvPlayer.cpp:20784-20811`), saved with the player, and it can
never fire again - that IS the flag (its "decline" choice is just another event of the same trigger). For a newcomer
civ (Revolution) read ROUND5_GUIDE's OPEN-event note. If Python needs to know more (which wonders were placed),
`SdToolKit.sdSetGlobal("HorizonsAtlas", "survey", 1)`; never `CyGame.setScriptData` directly (BugData would overwrite
it at the next save). An event-only building in the capital is the worst store (it moves with capture and must not be
duplicated).

The survey Python itself must place only features NOT already on the map (`placeNaturalWonders` would duplicate old
ones), and late-game land is mostly improved / featured (`canHaveFeature` refuses both) - expect far fewer candidate
plots than at map generation; players who already revealed the plot get no discovery popup (A4).
