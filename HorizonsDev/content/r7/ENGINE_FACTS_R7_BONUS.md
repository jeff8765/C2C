# Engine facts, round 7: map resources ("bonuses") and tile improvements

Researcher: engine agent for map resources, 2026-11-14. Nothing under `Assets` was changed and the game was not started.
`DLL` = `HorizonsDev\engine\c2c\Sources` (the build the game runs). `probe` = `HorizonsDev\content\r7\bonus_probe\`
(scripts, tables and extracted models; list at the end). Verdict words: **SAFE** = read in the source and consistent with
live data or real logs; **RISK** = works, with a cost or a trap named in the line; **UNVERIFIED** = not provable without
the running game.

Numbers of the installed mod: 909 bonuses, **118 map resources** (`iPlacementOrder > -1`; the same 118 have
`iConstAppearance > 0`): 25 LUXURY, 24 CROP, 22 PRODUCTION, 20 STRATEGIC, 12 LIVESTOCK, 9 MISC, 6 SEAFOOD
(`probe\bonuses.tsv`).

---

## Recommendations

### (a) Recipe for one new map resource

**1. Bonus XML** in a module file `Horizons_<BATCH>_CIV4BonusInfos.xml` (the file is not schema-validated; tags are read
by name, order is free). One complete entry, a luxury plant:

```xml
<BonusInfo>
	<Type>BONUS_HZ_SAFFRON</Type>
	<Description>TXT_KEY_BONUS_HZ_SAFFRON</Description>
	<Civilopedia>TXT_KEY_BONUS_HZ_SAFFRON_PEDIA</Civilopedia>
	<BonusClassType>BONUSCLASS_MISC</BonusClassType>           <!-- NOT LUXURY / CROP / ...: see trap T1 -->
	<ArtDefineTag>ART_DEF_BONUS_HZ_SAFFRON</ArtDefineTag>      <!-- must exist, or the game crashes at start (T4) -->
	<TechReveal>TECH_GATHERING</TechReveal>
	<TechCityTrade>TECH_SPICE_TRADE</TechCityTrade>
	<YieldChanges>
		<iYieldChange>0</iYieldChange>
		<iYieldChange>0</iYieldChange>
		<iYieldChange>3</iYieldChange>
	</YieldChanges>
	<MapCategoryTypes>
		<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>
	</MapCategoryTypes>
	<iHappiness>1</iHappiness>
	<iPlacementOrder>9</iPlacementOrder>                        <!-- 0..15; last, after every live Earth resource -->
	<iConstAppearance>100</iConstAppearance>                    <!-- must be > 0: this is what the pedia and trade screens call a map resource -->
	<iMinAreaSize>3</iMinAreaSize>
	<Rands>
		<iRandApp1>25</iRandApp1>
		<iRandApp2>25</iRandApp2>
		<iRandApp3>25</iRandApp3>
		<iRandApp4>25</iRandApp4>
	</Rands>
	<iTilesPer>44</iTilesPer>                                   <!-- eligible plots / 3.5 gives about 4 copies on Standard -->
	<iUniqueRange>4</iUniqueRange>                              <!-- no second copy within 4 + world size plots (same land mass) -->
	<bHills>1</bHills>
	<bFlatlands>1</bFlatlands>                                  <!-- bNormalize stays 0 (T3); bArea stays 0 -->
	<TerrainBooleans>
		<TerrainBoolean><TerrainType>TERRAIN_PLAINS</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>
		<TerrainBoolean><TerrainType>TERRAIN_SCRUB</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>
		<TerrainBoolean><TerrainType>TERRAIN_ROCKY</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>
	</TerrainBooleans>
</BonusInfo>
```

What changes per kind (everything else as above; `E` = plots that pass the terrain rules, measure it with `sim_bonus.py`):

| kind | class | order | terrain rule | relief flags | latitude (installed scale, section 1.4) | extra |
|---|---|---|---|---|---|---|
| crop | `BONUSCLASS_MISC` | 9 | `TerrainBooleans` PLAINS / GRASSLAND / SCRUB (+ `FeatureBooleans` FLOOD_PLAINS with `FeatureTerrainBooleans` DESERT) | `bFlatlands` (+ `bHills`) | none, or `iMaxLatitude` 6-8 | `iHealth 1`, yields 3 / 0 / 0 or 2 / 0 / 1 |
| luxury plant | `BONUSCLASS_MISC` | 9 | warm: `FeatureBooleans` JUNGLE (FOREST, SAVANNA) + `FeatureTerrainBooleans` GRASSLAND / LUSH / MUDDY / MARSH; the feature is the climate | `bHills`, `bFlatlands` | better none (trap T2) | `iHappiness 1`, yields 0 / 0 / 3 |
| mineral | `BONUSCLASS_MISC` | 9 | ROCKY / JAGGED / BADLAND / BARREN / DESERT / SCRUB ... | `bHills`, `bPeaks` (+ `bFlatlands`) | none | yields 0 / 2 / 1 or 0 / 0 / 3; `bNoRiverSide`, `bBonusCoastalOnly` (guano) where wanted |
| sea | `BONUSCLASS_SEAFOOD` | 9 | COAST, COAST_POLAR, COAST_TROPICAL (+ SEA*, OCEAN* for open water, LAKE_SHORE / LAKE for lakes) - list ALL variants (1.6) | none | cold `iMinLatitude 7`, warm `iMaxLatitude 4` (latitude is the only climate handle at sea) | `iMinAreaSize 10` keeps it out of lakes; `iUniqueRange 3` |

Copies on a new map (DLL formula, section 1.2): `floor(1 + r + E_free * 10 / (iTilesPer * (worldSize + 7)))` with
`r` between 0 and 0.96 and `E_free` the eligible plots that carry no resource yet - on Standard `floor(1.5 + E_free / iTilesPer)`.
Simulated on C2C_Sol with 29 test resources tuned this way (`cand_R_recommended.json`), median copies per map: Duel
1-3, Standard 3-4 (single maps 1-7), Huge 3.5-6; **no live resource loses a copy** (`sim_std12_R.tsv`,
`sim_duel12_R.tsv`, `sim_huge6_R.tsv`).

**2. Art define** in `Horizons_<BATCH>_CIV4ArtDefines_Bonus.xml` (this file IS validated against `Caveman2Cosmos.xsd`:
exactly these tags in this order; `SHADERNIF` may follow `KFM`; nothing else exists - no `bShadowCastor`):

```xml
<BonusArtInfo>
	<Type>ART_DEF_BONUS_HZ_SAFFRON</Type>
	<fScale>1.0</fScale>
	<fInterfaceScale>1.0</fInterfaceScale>
	<NIF>Art/Terrain/Horizons/hz_bn_saffron/hz_bn_saffron.nif</NIF>
	<KFM/>
	<Button>Art/Interface/Buttons/Horizons/hz_bn_saffron.dds</Button>
	<FontButtonIndex>233</FontButtonIndex>
</BonusArtInfo>
```

Model: a static NIF of the art3d kit, world units, `fScale 1.0`, origin = plot centre at ground level (sea: water
surface). Keep it a compact clump, about 70-120 units across and 15-60 high, never a plot-sized plate (section 3.5).

**CORRECTION from the real game (bench Stage 2, 2026-11-14 evening):** `CvBonusInfo::getChar()` returned
**675 + index** for the 17 new resources, not 8900 + index as derived below; the CELLS (233-249, row 17 + index // 25)
are right and every new glyph shows correctly in both font sizes (pictures `HorizonsDev\bench\out\r7_pictures`). Only
the stated character base is wrong - read every "8900" in this file with that in mind.

**3. Glyph.** `FontButtonIndex` picks the small text icon: character `8900 + index`, cell (row 17 + index // 25,
column index % 25) of the symbol grid in `Assets\res\Fonts\GameFont.tga` and `GameFont_75.tga`. Indices 0-232 are
taken; **233-249 are 17 empty cells in both textures** - enough for 17 own glyphs without changing the texture size
(`probe\font_patch.py` writes patched copies; installing the two core files is the coordinator's step). More than 17:
share. Sharing an index is harmless (401 culture bonuses share 145; all 17 Horizons goods use 104; P2K uses 45, the
barley glyph).

**4. Improvement hookup.** Give the resource to the live improvement chain of its kind with **module merge entries**
(section 4.2): a file `Horizons_<BATCH>_CIV4ImprovementInfos.xml` holding, for every improvement of the chain, an entry
with only `<Type>`, a `<BonusTypeStructs>` block for the new resources, and - where the live improvement has one - a
verbatim copy of its `<PropertyManipulators>` block (trap T5). Chains: section 4.3. Until this is seen working in the
game (test G5), design the buildings so that they do not depend on it: `RawVicinityBonus` /
`PrereqRawVicinityBonuses` need only the resource inside the city's radius (section 5).

### (b) Animals

Do not model animals with the static kit. The live herd animals are skinned and, llama and guinea pigs apart, animated
by a KFM (23 of 27 animal / sea-creature models carry `NiSkinInstance`, 20 run a KFM; `probe\models_survey.tsv`). Two
workable ways, both with precedent in the mod:

* **Texture swap of a live animated animal.** Precedent: C2C's bison is the cow (`Bison/cow.nif` with the texture
  name changed to `bizon.dds` inside, the cow's `.kfm` and `.kf` files byte-identical), walrus = sea lion, mammoth =
  elephant. Without touching a NIF: copy the donor's folder (`.nif`, `.kfm`, the four `.kf`) byte for byte into
  `Art/Terrain/Horizons/<name>/` and put the repainted texture there under the ORIGINAL file name (`Sheep.nif` asks
  for `Sheep.dds`, `Deer.nif` for `Deer.dds`, `Cow.nif` for `Cow.dds`, each plus the shared `32dropshadow.dds`; a
  model looks for the bare name in its own folder; the KFM names `Sheep.nif` and the `.kf` files relatively). Goats
  on the sheep, reindeer on the deer, yak and water buffalo on the cow / bison. The body shape stays the donor's.
  UNVERIFIED: the copy-with-same-name variant and how it looks - needs game frames (G10).
* A static herd (the live kangaroo, poultry and murex resources are plain static meshes). Stiff, but inside the kit.

Recommendation: at most 2-3 animals, as texture swaps, and only if the painters can work on the donor's UV layout;
otherwise leave animals out of round 7.

### (c) Offering the new resources to an EXISTING game

Three mechanisms exist; none needs engine changes.

1. **The engine does it by itself, slowly.** `CvPlot::doBonusDiscovery` (1.7) rolls every turn, on every worked plot
   without a resource, for map resources whose reveal tech the owner knows and whose terrain rules fit: base odds
   1 in `40000 * speed% / 100 * 10 * (copies on map + 1) / (25 * (worldSize + 4))` - in the player's game (Snail 600 %,
   Large) 1 in 12,000 for the first copy, then 24,000, 36,000 ... per roll. With 161 megacities that is, by estimate,
   a handful of copies per resource over some hundred turns. It also means new resources appear in AI lands. Nothing to do.
2. **One-time event, the Great Survey pattern** (`Assets\Python\Contrib\HzAtlas.py`: trigger with `PythonCanDo`, events
   with `PythonCallback`, wrappers in `CvRandomEventInterface.py`). Recommended as the main way:
   * gate: human player, not WorldBuilder, and `CyMap().getNumBonuses(i) == 0` for MOST of the new resources (an O(1)
     call each; on a new map the generator has placed them - but a small map can leave one or two at 0, so do not
     gate on "any");
   * for each new resource with no copy: target = the DLL formula (all its inputs are exposed: `getRandAppearance()`,
     `getTilesPer()`, `getUniqueRange()` - C2C_World.py 3035-3052 uses them from Python);
   * candidates: one pass over `CyMap().plots()` with a terrain pre-filter, then `pPlot.getBonusType(-1) < 0`,
     `not pPlot.isCity()`, `pPlot.canHaveBonus(iBonus, False)`; keep the resource's own unique range; pick with
     `GAME.getSorenRandNum`; `pPlot.setBonusType(iBonus)`;
   * **improved plots are fine** - unlike a natural wonder, a resource needs no cleared plot (the engine's own discovery
     puts resources under improvements every turn); prefer unimproved plots, then improved ones, so that no "reserves"
     choice is needed. The plot keeps its improvement; the resource is connected once an improvement that lists it
     stands there;
   * if the latitude limits leave too few candidates on a foreign map, repeat with `canHaveBonus(iBonus, True)`.
3. **Great Farmer builds** (`BUILD_BONUS_*`, section 4.4): plants a resource the player already owns one copy of. Not
   recommended for round 7: the unit lives in module NotSoGood, which loads AFTER Horizons, so a merge entry would be
   read before the unit exists (UNVERIFIED order case), and sea resources cannot be planted at all.

A building that grants the resource (`ExtraFreeBonuses`, like the live `BUILDING_RESOURCES_SALT`) is a fourth,
placement-free way to give an old empire access.

### (d) What must be tested in the running game

| id | test | pass |
|---|---|---|
| G1 | start with the new bonus, art-define (and font) files | no XML error box, `xml.log` clean; each `BONUS_HZ_*` resolves; `isMapBonus()` true; `getChar()` = 8900 + index |
| G2 | font: city screen resource bar, pedia resource list, a help text | new glyphs show, old glyphs unchanged, both at a high and a low resolution (`GameFont_75.tga`) |
| G3 | new Sol maps, Duel and Standard, 3 seeds each | counts per new resource in the `[MGU] After adjustment` lines of PythonDbg.log inside the simulated range; none on Moon / Mars / space plots; live resources' counts unchanged against `probe\mapstats.tsv` |
| G4 | pictures of every new model: flat, hill, coast, with and without an improvement, default zoom and close | `resmgr.log` has no "failed to load" line naming our files; no slab, no floating part |
| G5 | improvement merges: after load, for every merged improvement `isImprovementBonusTrade(new)` and `isImprovementBonusMakesValid(new)` are true, the OLD resources are still true, the yields of old resources unchanged, its pollution still works; build the chain on a new resource and let it upgrade | city `hasBonus`; farm on the resource grows into the next stage; plot pollution of a farm / mine as before |
| G6 | a `RawVicinityBonus` building and a `VicinityBonus` building | buildable only with the resource in the radius (improved and connected for the second); disabled the turn after `setBonusType(-1)` |
| G7 | the player's save: load, 5 turns | no new warning besides the usual "assets changed" popup; no new resource on the map before the event; the event fires once for the human; counts as designed; turn time back to back with the round-6 baseline |
| G8 | save / load after placement; then load that save with the round-7 files removed | same state after the reload (compare a digest, never the save files); without the round-7 files the plots simply lose the resource (warnings, no crash) |
| G9 | new map: look at 8 capitals | no capital has the same new resource as "start sweetener" (bNormalize 0) |
| G10 | one animal texture swap, if any | animates like its donor, no pink / missing texture |

### (e) Traps

* **T1 class crowding (the big one).** A land resource in CROP, LUXURY, PRODUCTION, STRATEGIC or LIVESTOCK must keep
  3 to 5 plots (Standard) away from every other resource of its class on the same land mass, and the live resources already
  saturate that: on a Standard Sol map the generator wants 15 sapphires and places 0. A new resource in those classes
  with the usual late placement order gets **0 copies**; with an early order it gets its copies and **wipes out the live
  crops** (simulated: CROP 55 -> 16 copies, corn 8 -> 0, wheat 6 -> 0). Use `BONUSCLASS_MISC` (range 0) and order 9 for
  land, `BONUSCLASS_SEAFOOD` (range 0) for sea. Section 1.5.
* **T2 latitude scale.** The installed bonus XML is the "Rescaled Latitude Limits" variant: equator 0, pole about 14.
  It fits C2C_Sol (and the player's Snofru space map). On every other map script the same numbers are degrees:
  `iMaxLatitude 4` = four degrees. Prefer terrain and features over `iMaxLatitude`; `iMinLatitude` is harmless.
* **T3 `bNormalize`.** Start normalisation walks the map-resource list from the END and takes the first that fits; our
  resources are the last entries. `bNormalize 1` on a food resource = that resource beside every capital.
* **T4 missing art define = crash at start.** `assignFontIds` dereferences `getArtInfo()` of every bonus without a
  NULL test (CvGameTextMgr.cpp 34895; `getBonusArtInfo` returns NULL for an unknown tag, CvArtFileMgr.cpp 47-56).
* **T5 improvement merge drops `PropertyManipulators`.** `CvImprovementInfo::copyNonDefaults` does not merge them
  (CvImprovementInfo.cpp 909 reads, 926-1158 never copies): a merge entry without the block silently removes the
  pollution of the farm, plantation, mine line and quarry. Restate the block verbatim. (For BONUS merge entries it is
  the opposite: the old manipulators are appended, so restating would double them.)
* **T6 every bonus needs a valid `BonusClassType`.** `CvPlayerAI::resetBonusClassTallyCache` indexes an array with
  it (CvPlayerAI.cpp 4418-4425); -1 writes outside the array.
* **T7 `iPlacementOrder` 0..15 only** (`addBonuses` loops `iOrder < 16`), and -1 means "not a map resource".
* **T8 sea terrains at generation time.** When the DLL places resources, all water is still plain `TERRAIN_COAST` /
  `TERRAIN_OCEAN`; `_POLAR` / `_TROPICAL` / `SEA` variants are made afterwards. A sea resource that lists only
  variants is never placed; one that lists only the plain ones fails `canHaveBonus` in a running game. List all.
* **T9 two font files, outside the module.** `GameFont.tga` and `GameFont_75.tga` are core files: back them up, patch
  both, restore both on uninstall. An index that points at an empty cell should show a blank (inference); an index
  beyond the grid (250+) is UNVERIFIED - do not use.
* **T10 name overlap.** C2C already has saffron, black pepper, cinnamon, cochineal, emerald, cinnabar, sorghum,
  millet, taro, cassava, soybean, quinoa, orange, chili, cod, tuna, salmon, goat, reindeer and yak as BUILDINGS keyed on
  other resources (`BUILDING_PLANTATION_SAFFRON` needs spices + incense, `BUILDING_NET_TUNA` needs fish ...), and
  `BONUS_SPONGES`, `BONUS_CINNABAR_ORE`, `BONUS_LAZULITE_ORE` exist as manufactured goods. Free of any overlap:
  ginseng, sandalwood, lapis lazuli, opals, saltpeter, guano, oysters, water buffalo. Design decision, not an engine one.
* **T11 health / happiness on the bonus is empire-wide**: +1 in every city that has access (section 5.3).

### (f) Decisions for the coordinator

1. Class: live `BONUSCLASS_MISC` for all new land resources (recommended, no new file) or a new zero-range class
   (same placement, UNVERIFIED load). Not CROP / LUXURY / PRODUCTION / LIVESTOCK.
2. Improvement hookup: merge entries into the live chains (recommended, with test G5 early; start with the sea
   resources on Fishing Boats) or buildings only (`RawVicinityBonus` + provider buildings).
3. Glyphs: 17 free cells. With more than 17 resources, which ones share (cod / tuna / salmon could use the fish
   glyph 15, new grains the wheat glyph 19). And: the pack would change two core font files for the first time.
4. Animals: none, or 2-3 texture swaps (section (b)).
5. Old games: trickle only, or the one-time event of (c).2; and whether farms should "discover" the new crops
   (`iDiscoverRand`, section 4.2).
6. Names that C2C already uses for buildings or goods (T10): keep both side by side, avoid them, or tie the old
   buildings to the new resources (a building merge - not examined here).

---

## 1. Bonus XML and placement

### 1.1 Tags of `CvBonusInfo::read` (CvBonusInfo.cpp 386-492; defaults from the constructor 13-52 and the read calls)

| tag | default | use |
|---|---|---|
| `Type`, `Description`, `Civilopedia`, `Help`, `Strategy`, `Button` | "" | base info (CvInfos.cpp 172-183); the button comes from the art define |
| `BonusClassType` | -1 | spacing class (1.2), AI tally (T6), globe-layer filter |
| `ArtDefineTag` | "" | required (T4) |
| `TechReveal`, `TechCityTrade`, `TechObsolete` | none | visible / connectable / obsolete (4.5) |
| `YieldChanges` | 0 0 0 | plot yield once revealed (CvPlot.cpp 8039-8041) |
| `iAITradeModifier`, `iAIObjective` | 0 | AI trade value percent (CvPlayerAI.cpp 9491); extra AI weight for the resource (x10 in its value, CvPlayerAI.cpp 9402; war and pillage targets, CvTeamAI.cpp 596, CvUnitAI.cpp 12165). Live map resources leave both at 0 |
| `iHealth`, `iHappiness` | 0 | per city with access (5.3) |
| `iPlacementOrder` | -1 | > -1 = in the map-resource list; placement pass 0..15 |
| `iConstAppearance`, `Rands/iRandApp1..4` | 0 | base count in hundredths; `isMapBonus()` = any of them > 0 (CvBonusInfo.cpp 149-158) |
| `iPlayer` | 0 | hundredths per living civ (no live resource uses it) |
| `iTilesPer` | 0 | density: one per that many eligible plots, scaled by world size |
| `iMinLandPercent` | 0 | a WATER plot is refused while the land share of the resource's copies is below this (oil 62) |
| `iUniqueRange` | 0 | no same resource within range + world size, same area |
| `iGroupRange`, `iGroupRand` | 0 | cluster: after each placement, every eligible plot within the range gets one with that percent chance |
| `iMinAreaSize` | 0 | area (land mass or water body) must have at least this many plots |
| `iMinLatitude`, `iMaxLatitude` | 0, 90 | 1.4 |
| `bArea` | 0 | "one land mass first" (1.2) |
| `bHills`, `bFlatlands`, `bPeaks` | 0 | allowed relief; a land resource with none of them can stand nowhere |
| `bBonusCoastalOnly`, `bNoRiverSide` | 0 | coastal plots only; not beside a river |
| `bNormalize` | 0 | may be added beside capitals (T3) |
| `TerrainBooleans`, `FeatureBooleans`, `FeatureTerrainBooleans` | none | plot terrain is listed, OR (plot has a listed feature AND its terrain is in the feature-terrain list) |
| `MapCategoryTypes` | none | must share a category with the plot's terrain (1.6) |
| `Categories`, `PropertyManipulators` | none | unused by live map resources |

Not tags: `m_piImprovementChange` is never read; `bPeaks` is read as shown.

SAFE: every tag is optional and read by name (`GetOptionalChildXmlValByName`), with the default shown; an entry needs
only the tags it uses, in any order.

### 1.2 Placement, as the engine does it

Evidence: CvMapGenerator.cpp 563-593 (`addBonuses`), 595-671, 673-688, 690-710, 712-758, 40-131, 1003-1037;
CvPlot.cpp 2772-2855 (`canHaveBonus`); CvGlobals.cpp 3096-3101 (the list = every bonus with `getPlacementOrder() > -1`,
in index order).

1. `addBonuses`: a map script may replace it whole (`addBonuses`) or per resource (`addBonusType`). Otherwise
   `for iOrder 0..15: for each map resource in index order with that order:` `bArea ? addUniqueBonusType : addNonUniqueBonusType`.
2. Count (`calculateNumBonusesToAdd`): `(iConst + rand(r1) + rand(r2) + rand(r3) + rand(r4) + livingCivs * iPlayer
   + eligiblePlots * 1000 / (iTilesPer * (worldSize + 7)))`, times 1.25 with the More Resources option, `/ 100`,
   **never less than 1**. `eligiblePlots` = plots where `canHaveBonus` is true NOW (a plot that already has a resource
   is not eligible). World size: Duel 0, Tiny 1, Small 2, Standard 3, Large 4, Huge 5, Giant 6, Gigantic 7.
3. `canHaveBonus` (static rules): no resource yet; `isPotentialCityWork` (some land within the 37-plot city cross);
   feature not `bNoBonus`; terrain rule; relief (`isHills` -> `bHills`, else peak or peak-like feature -> `bPeaks`,
   else flat land -> `bFlatlands`; water has no relief test); coastal / river-side flags; area size; latitude unless
   the script says `isBonusIgnoreLatitude`; map category.
4. `canPlaceBonusAt` (spacing): `canHaveBonus`, then a script hook, then for water the land-percent rule, then
   **class range**: `rc = class iUniqueRange; if rc > 0: rc += (worldSize + 1) / 2` - no resource of the same class
   (or the same resource) within `rc` plots on the same area; then **own range**: `ru = iUniqueRange; if ru > 0: ru += worldSize`
   - no same resource within `ru` on the same area. Both halved with More Resources.
5. `placeBonusWithCluster`: all plots in random order; the first that passes `canPlaceBonusAt` gets a copy; then the
   cluster loop (range `iGroupRange + worldSize / 3`, chance reduced on larger maps, at most `range + (worldSize + 1) / 2`
   extra, **`canHaveBonus` only - clusters ignore both spacing rules**); continue until the count is used up or the plots are.
6. `bArea 1`: the same, one area at a time, best area first = largest `areaPlots / (number of bArea resource types
   already on it + 1)`; it moves to the next area only if copies are left. On the Sol map the first "areas" tried are
   space and the ocean (no eligible plot, nothing happens), then the continents. Not "one area only".
7. Leftover copies are dropped silently. There is no retry and no emergency copy in the DLL.

Class ranges (`Assets\XML\Terrain\CIV4BonusClassInfos.xml`): MISC 0, SEAFOOD 0, STRATEGIC 1, CROP 2, LUXURY 2,
PRODUCTION 2, LIVESTOCK 3 (and 0 for MANUFACTURED, CULTURE, GENMODS, WONDER).

SAFE: the port of exactly these functions (`probe\sim_bonus.py`) reproduces real maps: against the 61 real Duel Sol
runs in `bench\out` the real median lies inside the simulated range for 115 of 118 resources (mean difference of
medians 0.46 copies); against the one real Standard Sol seed (run `sol1`, low sea level, 2,458 Earth land plots - the
simulation reproduces that land count exactly) for 110 of 118.

### 1.3 How many copies on a Standard map

Real maps the game generated (PythonDbg.log lines of `c2CMapReport`, collected by `probe\mapstats.py` into
`mapstats.tsv`; min / median / max):

| resource | values | Sol Standard 152x152 (1 seed) | Sol Duel 88x88 (61 runs) | Pangaea / Continents Standard 96x64 (19 runs, DLL placement) |
|---|---|---|---|---|
| barley | const 200, tiles 64, lat 0-90 | 18 | 5 / 5 / 6 | 12 / 12 / 13 |
| wheat | const 100, tiles 16, lat 2-8 | 9 | 6 / 11 / 11 | 0 / 1 / 2 |
| cow | const 200, tiles 92, lat 0-8 | 13 | 4 / 4 / 5 | 3 / 3 / 3 |
| spices | const 100, tiles 144, lat 0-90 | 11 | 3 / 3 / 3 | 7 / 7 / 8 |
| sugar | const 100, tiles 64, lat 0-6 | 6 | 1 / 2 / 3 | 0 / 0 / 0 |
| diamond | const 250, tiles 200 | 11 | 4 / 5 / 5 | 9 / 9 / 10 |
| rubies, sapphires | const 100, tiles 128 | 0, 0 | 4 / 4 / 5 | 11 / 12 / 12, 2 / 7 / 11 |
| iron | const 400, tiles 400 | 9 | 5 / 5 / 6 | 8 / 8 / 8 |
| fish | const 500, tiles 92 | 27 | 16 / 18 / 18 | 16 / 17 / 19 |
| pearls | const 500, tiles 128 | 13 | 10 / 10 / 10 | 8 / 10 / 10 |

Typical live values: `iConstAppearance` 100-400 land, 500 sea; rands 25 each (50 sea); `iTilesPer` 64-200 (10-32 for
narrow terrain rules). A Standard Sol Earth holds about 2,030 land plots at medium sea level (2,460 at low) with
about 400 (460) live land resources on them - 19 % of the land - and about 180 sea resources (simulated).

SAFE: the table holds counts of maps the game itself generated (its logs). For a NEW resource take the count from the
simulator (1.5), not from a live neighbour's values: what it gets depends on its class and order first.

### 1.4 Latitude

* The engine compares whole degrees: `CvPlot::getLatitude()` = `abs(getLatitudeMinutes() / 60)`, the row mapped
  linearly between the script's `getBottomLatitude()` and `getTopLatitude()` (default -90 / 90), CvPlot.cpp 5650-5708;
  the test is `getLatitude() > iMaxLatitude` or `< iMinLatitude` -> refused (CvPlot.cpp 2837-2848).
* The installed XML uses small numbers: 65 latitude limits in `CIV4BonusInfos.xml`, all between -11 and 10
  (wheat 2-8, corn 3-8, banana 0-5, rubber 0-3, beavers and mammoth 8-90, walrus 10-90). It is raxo2222's "Rescaled
  Latitude Limits" for the space maps (`PublicMaps\Readme_26Space_Maps.txt` 9-11; CHANGELOG.md 8252).
* **C2C_Sol adapts to it**: `poleLatitude()` finds the scale from the bonus XML and `getTopLatitude()` returns
  `14 / (Earth radius share)` so that the top of the Earth disc is latitude 14 (PrivateMaps\C2C_Sol.py 597-641; the
  map edge is 24 on Standard). One unit = 6.4 real degrees. What stands where (6 simulated Standard maps,
  `probe\sol_latitudes.py`):

| latitude | real degrees | Earth land plots | what grows there |
|---|---|---|---|
| 0-2 | 0-19 | 380 | grassland with the jungle belt (jungle 36 / 24 / 9 plots per row band), savanna |
| 3-6 | 19-45 | 950 | grassland, plains, forest, savanna, flood plains; desert, dunes, salt flats scattered through 0-6 |
| 7 | 45-51 | 190 | grassland + taiga begins |
| 8 | 51-58 | 160 | taiga, tundra, jagged |
| 9 | 58-64 | 130 | permafrost |
| 10-12 | 64-84 | 215 | ice |
| 13 | 84-90 | 0 | water |

  So on Sol: tropics only = `iMaxLatitude 2` (jungle belt) or 3 (to 26 degrees); warm = `iMaxLatitude 5-6`;
  temperate = 3-7; cold only = `iMinLatitude 7` (taiga) or 8; polar = `iMinLatitude 9-10`.
* The player's old game is on `PublicMaps\SM - Snofru Large02_V3.CivBeyondSwordWBSave` (108 x 200, `top latitude=63`,
  `bottom latitude=-14`, lines 7-10): Earth lies between -14 and +14 there, the same scale as the XML.
* **Every other map script** (edge 90; Arboria 50, Balanced 70, Inland Sea 60) reads the same numbers as degrees. Real
  consequence on the 19 Pangaea / Continents Standard maps: wheat 0-2 copies, sugar, tea, tobacco, vanilla, cotton, banana 0.
  A new resource with `iMaxLatitude` behaves the same there; `iMinLatitude 7` means "anywhere beyond 7 degrees".

RISK: `iMaxLatitude` means Sol units (6.4 degrees each) on C2C_Sol and the player's Snofru map, but plain degrees on
every other script, where it removes the resource from all but an equatorial strip. Use it only where terrain and
features cannot express the climate (sea resources).

### 1.5 Why class and order decide everything (trap T1)

The spacing box on Standard is 9 x 9 plots for CROP, LUXURY and PRODUCTION (range 2 + 2), 7 x 7 for STRATEGIC, 11 x 11
for LIVESTOCK. About 100 luxury copies fill the 2,000-2,400
Earth land plots of a Standard Sol map, and the generator stops finding room: real seed `sol1` placed diamonds 11 and then
geodes 0, rubies 0, sapphires 0, cocoa 0, turquoise 0; crops squash, apple, banana, mango, papaya, pistachio,
pomegranate, prickly pear, guava 0; prime timber 0, natural gas 0. The simulation shows the same and the size of the
shortfall ("wanted" against placed, 30 seeds): sapphires 15 -> 0, natural gas 23 -> 1, wheat 34 -> 7, jade 15 -> 2.

Simulated with 24 land + 5 sea test resources appended after the live ones, 12 Standard seeds each
(`python compare_variants.py std12_base std12_A_late std12_B_early std12_C_own0 std12_C_own1`):

| variant | new land resources get | live resources |
|---|---|---|
| live classes, live-typical order (7 / 6) | **0 copies** (median 0 for all 24) | unchanged |
| live classes, order 4 | what they want (2-9 each) | CROP 55 -> 16, LIVESTOCK 58 -> 36, LUXURY 100 -> 53, PRODUCTION 115 -> 99 copies per map; corn 8.2 -> 0.1, wheat 6.2 -> 0, henna 7.8 -> 0.8 |
| class with range 0 (new class, or the live `BONUSCLASS_MISC`), order 9 | what they want | **unchanged** (they only take free plots, after everything else) |
| new class with range 1, order 9 | less for narrow terrains (goats 0, water buffalo 0-3) | unchanged |
| sea resources in `BONUSCLASS_SEAFOOD` (range 0) | what they want (order 8 or 9) | order 8: the live lobster (order 9) loses 0.8 of its 24 copies; order 9: unchanged |

SAFE: `BONUSCLASS_MISC` + order 9 for land, `BONUSCLASS_SEAFOOD` + order 9 for sea.
What the class still does besides spacing: the globe-layer resource filters name STRATEGIC, LUXURY, PRODUCTION, CROP,
LIVESTOCK, SEAFOOD, MISC (CvPlayer.cpp 25714-25745) - a MISC resource with `iHappiness > 0` and no health still shows
under "Luxury", with `iHealth > 0` and no happiness under "Growth"; the AI's tech-value multiplier counts revealed /
owned resources per class (CvPlayerAI.cpp 4998-5021). Pedia, city screen and foreign advisor sort by `isMapBonus()`,
not by class (Pedia.py 557 and 1120, CvMainInterface.py 337, CvForeignAdvisor.py 41).

UNVERIFIED: a NEW class by module (`*_CIV4BonusClassInfos.xml`, tags `Type` + `iUniqueRange`, loaded before the
bonuses, CvXMLLoadUtilitySet.cpp 792). It places like MISC in the simulation, but the only file of the kind is in the
disabled zWIP module, and it buys nothing but a name.

### 1.6 Earth only

`isMapCategory(plot, bonus)` (CvGameCoreUtils.h 384-404) passes when either side has no category or one is shared; the
plot's categories are its TERRAIN's (CvPlot.cpp 13457-13466). All 37 Earth terrains carry `MAPCATEGORY_EARTH` (water
also `MAPCATEGORY_AQUATIC`), the Moon `LUNAR`, Mars `MARTIAN`, space `CISLUNAR` / `SOLAR_SYSTEM` ... - no live map
resource uses the tag; they rely on their terrain lists, which is already sufficient because every route into a
plot goes through the terrain rule (a feature only helps together with a listed feature-terrain).
SAFE: Earth terrain lists + `MAPCATEGORY_EARTH` as a second lock. Simulated: 309 new copies on 3 Standard Sol maps,
0 outside the Earth disc. Space water on Sol is `TERRAIN_METHANE_OCEAN` only, so sea resources stay in Earth's seas.
Python `setBonusType` checks nothing - a placement script must call `canHaveBonus` itself.

Sea terrains: at placement time Earth's water is `TERRAIN_COAST` (next to land) or `TERRAIN_OCEAN`
(CvMapGenerator.cpp 945-961); `placeC2CBonuses` in `afterGeneration` then makes `SEA` (ocean next to coast), the
`_POLAR` / `_TROPICAL` variants and `LAKE_SHORE` / `LAKE` (CvMapGeneratorUtil.py 1648-1681; on Sol redone by
`fixEarthClimate`). Deep ocean more than 3 plots from any land can never hold a resource (`isPotentialCityWork`).

### 1.7 Other code that places map resources

* **Start normalisation** (not on C2C_World, which disables it): `normalizeAddFoodBonuses` (CvGame.cpp 1679-1760) and
  `normalizeAddExtras` (1851-2092) loop `for iK = GC.getNumMapBonuses() - 1; iK > -1; iK--` and take the first
  resource with `isNormalize()`, food > 0 (extras: food and production >= 0, reveal tech known), trade tech of the start
  era, and `canHaveBonus` (1743-1756, 1985-2003). Module resources are at the end of the list = first choice.
* **Discovery in play**, every turn: `CvPlot::doTurn` -> `doBonusDiscovery` (CvPlot.cpp 630-643, 687-799) for every
  owned plot without a resource that is worked or improved. Up to 15 failed rolls (worked) over the map-resource list
  from a random start; odds = the improvement's `iDiscoverRand` for that resource, else 40000 on a worked plot; needs
  the reveal tech and `canHaveBonus` (latitude included); scaled `* speedHammer% / 100 * 10 * (copies + 1) / (25 * (worldSize + 4))`.
* **`placeC2CBonuses`** (CvMapGeneratorUtil.py 1556-1746) only swaps named animals by hemisphere and adds seals to
  one-plot islands; new resources are not touched.
* **Map scripts** (`grep` of `PrivateMaps\*.py`): every one is data driven, a new map resource is placed without changes.

| scripts | mechanism |
|---|---|
| C2C_Sol, Big_and_Small, Hemispheres, Inland_Sea, Mirror, Tectonics | no override: DLL default |
| Arboria, Archipelago, Balanced, Continents, Custom_Continents, Donut, Fractal, Global_Highlands, Islands, Lakes, Pangaea, Shuffle, Terra, Tilted_Axis, Planet_Generator | `addBonusType` handles only named live resources (9 strategic ones when "balanced" is chosen; silver and deer on Arboria) and calls `allowDefaultImpl()` for the rest |
| C2C_World, C2C_World_Remixed | own Python placer over `GC.getMapBonus` (C2C_World.py 3014-3407): same rules, three passes (the third ignores class spacing) plus an emergency copy, so every resource gets at least 1 |
| PerfectMongoose, PerfectWorld2f, Totestra | own placer over all bonuses with order >= 0, with emergency passes |

SAFE: none of the 26 scripts in `PrivateMaps` needs a change for a new map resource (all read, not run; the real
counts of `mapstats.tsv` are Sol and Pangaea / Continents maps). On the five scripts with their own placer the counts
follow that placer, not 1.2.

---

## 2. Module loading

* Load order: terrains 782, bonus classes 792, techs 799, features 800, **bonuses 811**, improvements 816, buildings
  833, builds 836, units 842 (CvXMLLoadUtilitySet.cpp). Art defines earlier (614-615). A bonus refers only to things
  loaded before it.
* A module file is taken by suffix: the lower-case name from its last `_civ4` on must equal the class file name
  (CvXMLLoadUtilitySetMod.cpp 289-321), so `Horizons_XY_CIV4BonusInfos.xml`, `..._CIV4ArtDefines_Bonus.xml`,
  `..._CIV4ImprovementInfos.xml`, `..._CIV4BonusClassInfos.xml` all load. Core files first, then modules in MLF order
  (Alt_Timelines, Cultures, Pepper2000, FutureBuildings, Horizons, Thunderbrd, NotSoGood, Bad_Karma), files of a
  folder in directory order (`FindFirstFile`, alphabetical on NTFS).
* A new `Type` is appended (CvXMLLoadUtilitySet.cpp 1610-1629): our resources become the LAST map resources. Effects
  of the index: last inside their placement order (1.2), first for start normalisation (T3). A file that sorts before
  `Horizons_OP_` shifts the 17 live Horizons goods up; harmless (saves map by name, section 7), avoidable with a batch
  code after "RS".
* An existing `Type` is merged: the new entry is read, `copyNonDefaults(old)` fills its default fields, and it
  replaces the old one at the same index (1631-1643). Live proof for bonuses: `P2K_CIV4BonusInfos.xml` 647-684 adds
  lunar terrains to iron, titanium and bauxite ore with entries that hold only `Type` + `TerrainBooleans`.
* Schema: files that name an `.xsd` are validated and any warning aborts the load (CvXMLLoadUtility.cpp 60-71,
  CvXMLLoadUtility.h 31-47): the art defines. `x-schema:` files (bonus, improvement, build, unit infos) are not.

SAFE: new map resources from a module file - P2K's 12 space map resources come from one (the 17 Horizons goods, not
map resources, load the same way).
SAFE: a merge entry on a live BONUS (P2K does it); its terrain lists are united with the old ones.
RISK: of our files only the art defines are schema-checked: one wrong or misplaced tag there and the file is refused.

---

## 3. Art

### 3.1 The art define

`CvArtInfoBonus::read` (CvInfos.cpp 19464-19477) = `Type`, `NIF`, `KFM` (19424-19440), `fScale`, `fInterfaceScale`
(229-234), `Button`, `SHADERNIF` (optional), `FontButtonIndex`. XSD (`Assets\XML\Schema\Caveman2Cosmos.xsd` 218-231):
sequence `Type, fScale, fInterfaceScale, NIF, KFM, [SHADERNIF], Button, FontButtonIndex`, all but `SHADERNIF` required.
`fInterfaceScale` scales the model in interface views (live values 0.5-1.6). Art defines never merge - a module entry
with an existing `Type` replaces it whole ("for Art files we stick to FULL XML definitions", 19479-19482).

SAFE: module files carry art defines - `Modules\Horizons\Horizons_CIV4ArtDefines_Bonus.xml` (17 goods,
`Art/Empty.nif`, `<KFM/>`, index 104) and `Modules\Pepper2000\P2K_CIV4ArtDefines_Bonus.xml` (real models, e.g.
`Art/Terrain/Resources/HELIUM3/helium3.nif` with an empty KFM).

### 3.2 The glyph

* `CvGameTextMgr::assignFontIds` (CvGameTextMgr.cpp 34794-34911): `bonusBaseID = iSavePosition + 125`,
  `setChar(bonusBaseID + getArtInfo()->getFontButtonIndex())` (34891-34896). `iSavePosition` is 8775 here: yields
  8483, commerce 8500, religions from 8550 with two characters each, and the religion and corporation lists are padded
  to 50 + 50 entries while fonts are assigned (CvXMLLoadUtilitySet.cpp 962-966; `GAMEFONT_TGA_RELIGIONS` /
  `_CORPORATIONS` = 50 in `Assets\res\Fonts\GameFont_GlobalDefines.xml`), so 8550 + 200 -> next multiple of 25 = 8775.
  **Bonus character = 8900 + FontButtonIndex.** Cross-check: religions are hard-wired to 8550 + 2 x TGA index
  (CvInfos.cpp 17357-17370) and sit in symbol row 3 of the texture; row 17 is then 8900, and the pictures in row 17
  are clam at column 10, corn 11, fish 15 = their XML indices.
* The textures (`probe\font_cells.py`, sheet `probe\font\bonus_cells.png`): `GameFont.tga` 528 x 640, cells 20 x 20 on
  a 21 px pitch, first symbol row at y = 72; `GameFont_75.tga` 428 x 520, cells 16 x 16, pitch 17, first row at y = 56;
  25 cells per row, 27 symbol rows, bonus rows 17-26 = indices 0-249. 32-bit RLE TGA, origin bottom-left, written by
  paint.net with a TGA 2.0 extension area. Separator lines are transparent magenta with one cyan pixel at the foot of
  each cell; a glyph must stay inside its cell.
* Use: 231 distinct indices 0-232 are used by 909 bonuses (74 and 171 hold a picture nobody uses); 103 distinct ones
  by the 118 map resources. Shared indices are normal (145 x 401, 104 x 90, 81 x 23, 45 x 10). The comment in
  `CIV4ArtDefines_Bonus.xml` line 2 names **-364** as "no own icon": 8900 - 364 = 8536, the "no entry" sign in symbol row 2.
* Adding glyphs: PIL re-encodes both unchanged textures to the byte-identical header and image stream
  (`font_patch.py --selftest`); the tool patches cells 233-249 in copies, keeps the extension area and footer, and
  verifies that no pixel outside the patched cells changed.
* The glyph appears wherever code prints `getChar()`: city screen resource lists, trade screens, pedia lists, help
  lines such as "+1 health from (glyph)". There is no `[ICON_BONUS_X]` text tag (CvDllTranslator.cpp 20-70).

SAFE: the arithmetic (character 8900 + index; cell row 17 + index // 25, column index % 25) and the 17 empty cells
233-249 in both textures; sharing an index (the live data does it 400-fold).
UNVERIFIED: the exe's reading of the patched files (test G2: glyphs are painted by the exe, nothing offline can show
them), and a taller texture with a 28th row (the C2C team has grown this atlas before - see the comment in
`Assets\Python\Screens\SimpleScreens\GameFontScreen.py` 84 - but nothing here proves the limit).

### 3.3 Is a KFM required? No

SAFE: 32 of the 118 live map resources have a NIF and an empty KFM, e.g. corn, coconut, mango, papaya, pistachio,
pomegranate, olives, peyote, prickly pear, tobacco, mushrooms, prime timber, llama, guinea pigs, kangaroo, parrots,
poultry, lobster, murex, silk, geode, fossil beds, hydrothermal vent, helium-3. 15 of them are pure static meshes
without skin or controller blocks (olives, peyote, prickly pear, tobacco, mushrooms, prime timber, kangaroo, poultry,
murex, geode, fossil beds, ancient relics ...). `mushrooms.nif` is the kit's own layout: `NiNode "Scene Root"`
[`NiVertexColorProperty` 0x1, `NiZBufferProperty` 0xF] with one textured shape (dump via `art3d\nifkit.py dump`).
What a KFM adds on the Firaxis models: four sequences `default / normal / worked / not_worked` (`wheat_master_worked.kf`
...) that switch the look when the plot is worked. A static model always looks the same.

### 3.4 Measured models (`probe\models_survey.tsv`, all 118; sizes after `fScale`, plot = 180 units)

| kind | examples (footprint x by y, height range z, triangles) |
|---|---|
| field crops (animated) | wheat 183 x 180, z -1..27, 140; rice 147 x 146, z ..55; cotton / dye 157-189 square, z 1..62-74, 410; grapes 180 x 180, z 0..37 |
| field crop, static | corn 165 x 164, z -1..46, 2,398; melons / pumpkin 183 x 180, z -1..27, 120 |
| tree and bush crops | banana, apple, dates, fig, mango ... 76 x 75, z up to 54, 240; spices / coffee / tea (scale 0.5) 79 x 78, z ..36 |
| compact static plants | prickly pear 89 x 67, z -2..71, 1,392; mushrooms 67 x 75, z ..49, 918; peyote 51 x 59, z ..34; prime timber 108 x 121, z 0..79 |
| minerals (animated mine dressing) | gold 160 x 156, z -9..51, 308; iron 148 x 153, z -15..61; gems 150 x 147, z -17..60, 626; marble (0.7) 126 x 126; coal 143 x 142 |
| mineral, static | geode 112 x 98, z -26..23, 1,827 |
| animals | cow 1,184 triangles, sheep 914, deer 1,138, horse 1,712, camel 2,446 - all skinned (1-7 `NiSkinInstance`), KFM; static exceptions: kangaroo 115 x 130, z -5..47, 2,590 (no skin), poultry 49 x 51, llama and guinea pigs (skinned, no KFM) |
| sea | fish 76 x 96, z -8..9 (skinned, KFM); clam 62 x 76; whale 169 x 111; static: murex 74 x 91, z -2..12, 2,027 (shells + a wave decal) |

Sizes of skinned models are bind-pose values and only indicative. Versions: 113 NIF 20.0.0.4, 5 older (10.x).
Live `fScale`: 75 x 1.0, the rest 0.07-15 (the model decides). Median 410 triangles, maximum 4,663.

SAFE: plants, minerals and shells as static models (live precedents above).
RISK: animals - the live herd animals are skinned models, most with a KFM; the static kit cannot write those
(Recommendations (b)).

### 3.5 How a resource model sits on the plot

* By the data the art define's NIF is drawn whole at the plot centre, times `fScale`: several live static "models"
  are L-system piece libraries whose spread only fits a plot after scaling (olives 341 x 356 at 0.5, tobacco at 0.6).
  The drawing itself is in the exe - inference, not seen by us. Our convention as for round 6: world units,
  `fScale 1.0`, +Z up, origin at ground level; art under `Assets\art\Terrain\Horizons\<name>\`.
* Improvements are drawn by the plot L-system (`Assets\XML\Buildings\CIV4PlotLSystem.xml`, 415 `Class="Bonus"`
  attributes). Its generic rules say `BONUS_ALL` (e.g. farm fields: `NO_BONUS,BONUS_ALL,!BONUS_WHEAT,!BONUS_POTATOES`,
  line 45), so a farm or plantation on a NEW resource draws its generic pieces around our static model. No L-system
  change is needed; do not add one (a core file, and unknown names in it are UNVERIFIED).
* Consequence for modellers: a plot-filling field would lie under the farm's own fields (the live static corn does
  exactly that). Build a compact clump at the centre (70-120 units), tall enough to read (15-60), no ground plate, and
  apply the round-6 rules (no straight opaque edge above ground; ground lies up to about 10 units below the origin;
  hills fall up to 30).
* Sea: origin at the water surface; live sea models span z -8..+12. A blended wave decal at z 1 works on the live murex.

UNVERIFIED: how a new static model looks in the game - rotation, the look together with each improvement, fog tint -
until pictured (G4).

---

## 4. Improvements

### 4.1 How an improvement declares its resources

`BonusTypeStructs / BonusTypeStruct` (reader `SetImprovementBonuses`, CvXMLLoadUtilitySet.cpp 2088-2148): `BonusType`,
`bBonusMakesValid` (the improvement may be built on the resource whatever the terrain), `bBonusTrade` (it connects the
resource), `bObsoleteBonusMakesValid`, `iDiscoverRand`, `iDepletionRand`, `YieldChanges` (extra plot yield on that
resource). The data is an array over ALL bonuses, indexed by the bonus index found by name (2095, 2120). After loading,
`doPostLoadCaching` writes into each bonus which improvements trade it (CvGlobals.cpp 3083-3095).

Rules that use it: `canHaveImprovement` (CvPlot.cpp 2874-2999): makes-valid + trade on a visible resource = valid at
once (2961-2969); an upgrade that would lose the resource is refused (2913-2920). `isBonusExtracted` (1626-1652):
a resource is connected only if the team has `TechCityTrade` AND (a city stands on the plot OR the improvement has
`bBonusTrade` for it or is a universal provider) AND the plot is on the trade network.

### 4.2 Adding new resources to EXISTING improvements by module merge

`CvImprovementInfo::copyNonDefaults` (CvImprovementInfo.cpp 926-1158) merges the list **per bonus index**
(1038-1068): for every bonus, each field of the new entry that is still default takes the old entry's value. A merge
entry that lists only the new resources therefore keeps all old ones. Every other tag of the improvement is restored
from the old entry (art define, yields, techs, upgrade and pillage targets through the delayed-resolution copy
1141-1153, terrain and feature lists, tech and route yields), **except `PropertyManipulators`** (read at 909, never
copied) and the improvement-level `iDepletionRand` (unused, no live improvement sets it). The per-bonus arrays are
allocated for all bonuses before the merge (CvXMLLoadUtilityInit.cpp 19-44), so a short entry cannot hit a NULL.

```xml
<ImprovementInfo>
	<Type>IMPROVEMENT_PLANTATION</Type>
	<BonusTypeStructs>
		<BonusTypeStruct>
			<BonusType>BONUS_HZ_SAFFRON</BonusType>
			<bBonusMakesValid>1</bBonusMakesValid>
			<bBonusTrade>1</bBonusTrade>
			<YieldChanges>
				<iYieldChange>0</iYieldChange>
				<iYieldChange>0</iYieldChange>
				<iYieldChange>4</iYieldChange>
			</YieldChanges>
		</BonusTypeStruct>
	</BonusTypeStructs>
	<PropertyManipulators> ... verbatim copy of the live IMPROVEMENT_PLANTATION block (CIV4ImprovementInfos.xml 1786-1795) ... </PropertyManipulators>
</ImprovementInfo>
```

Rules for the entry: no other tag (a restated tag replaces the live value); restate `PropertyManipulators` wherever
the live improvement has them - the 18 are plantation, farm, mine, shaft mine, modern mine, core mine, mountain mine,
quarry, hydrocarbon well, lumbermill, treefarm, hybrid forest, workshop, factory, manufacturing complex, forest
preserve, offshore platform, extraction facility; a checker should compare each restated block with the live one.
Leave `iDiscoverRand` out at first: on farms (live value 5000) it would let every farm without a resource roll for
the new crop each turn (1 in 1,500 for the first copy in the player's game) - by estimate about ten copies of each
new crop within a hundred turns there, more at faster speeds. It is a lever for "new crops spread through old
farmland", to be chosen on purpose.

RISK: works by the source (per-bonus merge above; the same loader path runs in the game for bonuses - P2K - and for
units - rounds 2 and 3), but `PropertyManipulators` are dropped unless restated (trap T5).
UNVERIFIED: in the game. No live module merges into an improvement today (`probe\imp_tables.py`: 0 merge entries
among 265 improvements, 0 among 302 builds), so this is the first use of the path: pass test G5 before any content
depends on it.

If the merge fails its game test, the alternatives are, in this order: (1) no hookup - the resource gives its plot
yield, buildings use `RawVicinityBonus`, a provider building grants the tradeable resource; (2) an improvement of our
own (section 9), which costs a build, about 20 unit merge entries and AI tuning.

### 4.3 The live chains (`probe\improvements.tsv`, `imp_bonus.tsv`, `builds.tsv`; * = has PropertyManipulators)

| for | chain (tech) | resources today | typical struct |
|---|---|---|---|
| grain crops | SEED_CAMP (Gathering) > FARM* (Agriculture) > VERTICAL_FARM (Vertical Farming) | 8 / 8 / 53 | valid 1, trade 1; yields 1 / 3 or 2-0-1 / 5-0-4; farm and vertical farm `iDiscoverRand 5000` |
| plantation plants | PLANT_GATHERING_CAMP > PLANT_PICKING_CAMP (Sedentary Lifestyle) > PLANTATION* (Calendar) > VERTICAL_FARM | 20 / 20 / 19 | commerce 1 / 2 / 4 |
| fruit, nuts, spices | FRUIT_GATHERING_CAMP > FRUIT_PICKING_CAMP > ORCHARD (Orchards) > VERTICAL_FARM | 15 each | food 1 / 2-0-1 / 3-0-1 |
| herd animals | SCAVENGING_CAMP (Scavenging) > NOMADIC_HERD (Canine Domestication) > PASTURE (Sedentary Lifestyle) > VERTICAL_FARM | 19 / 8 / 8 | 1 / 1-2-1 / 1-3-2 or 5 |
| game animals | SCAVENGING_CAMP > HUNTING_CAMP > HUNTING_PRESERVE (Monarchy) > WILDLIFE_SANCTUARY (Tourism) | 19 / 11 / 11 / 11 | 2-1 / 3-1-1 / 0-0-6 |
| ores, gems | STONE_TOOLS_WORKSHOP (Tool Making) > MINE* (Mining) > SHAFT_MINE* (Explosives) > MODERN_MINE* > CORE_MINE* (Nanomining) | 10 / 18 / 19 / 19 / 27 | 0-2-2 or 0-0-4, rising; `iDiscoverRand` 2000 / 1000 / 500 / 250, `iDepletionRand 1000` |
| on peaks | EARLY_MOUNTAIN_MINE (Mining) > MOUNTAIN_MINE* (Mountaineering) | 17 / 21 | mountain mine: trade 1, valid 0 |
| stone, clay | EARLY_QUARRY (Mining) > QUARRY* (Masonry) > CORE_MINE* | 6 / 9 | 0-1 / 0-2-2 |
| salts | SALT_GATHERER (Hard Hammer Percussion) > QUARRY* > CORE_MINE* | 2 | 0-0-1 |
| sea food | FISHING_BOATS (Fishing), no upgrade | 7 | food 2-3 or commerce 3 |
| discovery only | JUNGLE_CAMP 24, DESERT_CAMP 13, WETLANDS_CAMP 4 resources | - | only `iDiscoverRand 5000` |

Hook a resource to EVERY member of its chain (an improvement on it only grows into a stage that also trades it).
Sea resources need one entry (fishing boats, no manipulators): the cheapest and safest merge - do those first.

### 4.4 "Bonus - X" planting (module NotSoGood, Great Farmer)

65 `IMPROVEMENT_BONUS_<X>` (`bPlacesBonus`, graphical only) + 65 `BUILD_BONUS_<X>` (`bKill 1`, iTime 200, iCost 30)
carried by `UNIT_GREAT_FARMER`. The link is by NAME, in Python: `CvGameUtils.canBuild` (CvGameUtils.py 30-51) allows
the build on a land plot without a resource if the player has the resource available and (`canHaveBonus` or the
"Greater Great Farmer" option); `CvEventManager.onImprovementBuilt` (1160-1176) removes the improvement and calls
`setBonusType(GC.getInfoTypeForString(szType[12:]))`. The rebuilt DLL short-cuts the callback for every build whose
type does not start with `BUILD_BONUS_` (CvPlot.cpp 3145-3164).

SAFE: new resources need none of it; without a `BUILD_BONUS_<X>` they simply cannot be planted.
UNVERIFIED: the DLL's native `PlaceBonusTypes` list on builds (CvPlot.cpp 3257-3291) - no live XML uses it; leave it.

### 4.5 Techs, and a resource without an improvement

* `TechReveal`: before it `getBonusType(team)` answers "none" (CvPlot.cpp 7136-7146) - no plot yield, no improvement
  validity through the resource, not shown to that player. `TechCityTrade`: needed for the connection. `TechObsolete`: `isBonusObsolete`
  (CvTeam.cpp 2723-2731). A missing tech tag counts as known (`isHasTech(NO_TECH)` is true, CvTeam.cpp 5062-5067).
* Live habits: plants reveal at Gathering (48 of 118), animals at Scavenging, sea at Trap Fishing, ores at Mining /
  Soft Hammer Percussion; trade techs Gathering, Naturopathy, Mining, Fishing, Spice Trade, Weaving, the domestications.
* A resource no improvement trades is connected only by a city founded on it, by a fort-type improvement
  (`bIsUniversalTradeBonusProvider`: fort, wooden palisade, fortified cave, command bunker ...), or granted by a
  building. Its plot yield and every `RawVicinityBonus` use work regardless.

SAFE: a resource without any improvement is legal - it is just never connected by a worker.

---

## 5. Using a map resource in buildings

### 5.1 Requirement tags (reader CvBuildingInfo.cpp 2075-2078, 2644-2647, 2890-2891; test CvCity.cpp 2861-2880, 2973-3011)

| XML | needs | live use (map resources) |
|---|---|---|
| `RawVicinityBonus`, `PrereqRawVicinityBonuses` (any of) | the resource on the city plot or on a plot of the city's radius owned by the player, OR an active building in the city that provides it (`hasRawVicinityBonus`, CvCity.cpp 20918-20985) - no improvement, no tech, no connection | 424 + 64 buildings |
| `VicinityBonus`, `PrereqVicinityBonuses` (any of) | the city has the resource in its trade network AND (it is on the city plot, OR on an owned radius plot that carries an improvement, is connected to the city and whose reveal tech is known, OR an active building of the city provides it) (`hasVicinityBonus` 20836-20908, `isHasValidBonus` CvPlot.cpp 5132-5149) | 441 + 293 |
| `Bonus`, `PrereqBonuses` (any of) | the resource in the city's trade network | 108 + 245 |

`checkBuildings` re-tests every turn and DISABLES a building whose resource requirement is gone (CvCity.cpp 20430-20560).

SAFE: `RawVicinityBonus` / `PrereqRawVicinityBonuses` - the one requirement that does not depend on the improvement
hookup of section 4. `VicinityBonus` and `Bonus` need the resource in the city's trade network: the hookup, a
fort-type improvement, a provider building or a trade deal.

### 5.2 Effect tags and three live chains

`ExtraFreeBonuses` (grants a bonus to the city's network), `BonusHealthChanges`, `BonusHappinessChanges`,
`BonusYieldModifiers` (percent), `BonusYieldChanges`, `VicinityBonusYieldChanges`, `BonusCommercePercentChanges`
(the most used: 524 mentions on 101 buildings), `BonusProductionModifiers`.

* **Indigo**: `BUILDING_INDIGO_GATHERER` (`VicinityBonus BONUS_INDIGO`, Natural Pigments, cost 35, +1 commerce; replaced
  by `BUILDING_FARM_FLOWER_INDIGO` and the Greenhouse) -> `BUILDING_DYE_MAKER` (`PrereqOrBuildings` incl. the gatherer;
  `ExtraFreeBonuses BONUS_DYE` x1) -> consumers of `BONUS_DYE` (`CORPORATION_FASHION`, clothing stores).
* **Cotton**: `BUILDING_PLANTATION_COTTON` (`PrereqVicinityBonuses BONUS_COTTON`, Agriculture, cost 118;
  `ExtraFreeBonuses BONUS_COTTON_FIBERS`) -> `BUILDING_WEAVER` (`PrereqBonuses` any of cotton, hemp, flax, the fibers ...;
  `ExtraFreeBonuses BONUS_CLOTH`; `BonusCommercePercentChanges` +100 % per extra fibre) -> cloth users.
* **Salt**: `BUILDING_SALT_QUARRY` (`VicinityBonus BONUS_SALT` + Mining Camp in the city; yields) and
  `BUILDING_RESOURCES_SALT` (`bAutoBuild`, `PrereqOrBuildings` desalination plant / salt works ...,
  `ExtraFreeBonuses BONUS_SALT` - a building as the source of a MAP resource); consumers: Butchery, Fishmonger, Meat
  Packing Plant `BonusHealthChanges BONUS_SALT +1`; Tannery `BonusYieldModifiers BONUS_SALT` +5 % production.

Pattern for round 7: a "gatherer / works" building with `RawVicinityBonus` (or `PrereqRawVicinityBonuses`) on the new
resource and `ExtraFreeBonuses` of a manufactured good or of the resource itself; consumers through `PrereqBonuses`,
`BonusHealthChanges`, `BonusCommercePercentChanges`. `probe\show_building.py <types>` prints these tags of any building;
`probe\bonus_use.py BONUS_X` lists every user of a resource.

### 5.3 Health and happiness on the bonus itself

`CvCity::processBonus` (CvCity.cpp 4455-4525) applies `iHealth` / `iHappiness` once per city when the city gains
access (0 -> 1 or more copies): every city of the trade network, and trade partners. Live map resources: 49 have
neither, 41 `iHealth 1`, 19 `iHappiness 1`, 5 drugs `-1 / +1`; plot yields sum to 3 for 108 of 118.
RISK: balance, not engine - 20 new resources with +1 each are +20 in all 161 cities of the old empire once connected.

---

## 6. AI and trade

SAFE: nothing needs flavour data. `CvPlayerAI::AI_baseBonusVal` (CvPlayerAI.cpp 8918-9429) builds the value from
`iHappiness` and `iHealth` x 100 and from every unit and building that names the resource, cached per player;
`AI_bonusTradeVal` (9481-9499) scales it by city counts and `iAITradeModifier`; tech choice adds value for techs that
reveal or enable a resource (4988-5046); workers and city AI prefer improvements with `isImprovementBonusTrade`
(CvCityAI.cpp 7801, 10356; CvWorkerService.cpp 105). A resource no improvement trades is simply not "improved for the
resource". With `iDiscoverRand` entries the AI adds +35 to keeping an existing improvement per discoverable resource
(CvCityAI.cpp 9963-9977).

---

## 7. Existing games and saves

* `CyPlot.setBonusType(i)` is `CvPlot::setBonusType` (CyPlot.cpp 408-411; CvPlot.cpp 7161-7224): it updates area and
  map counts, the owner's plot-group resource counts (deferred recalculation), the improvement-upgrade cache, the plot
  yield, the graphics and the globe layer. The engine calls the same function on owned, improved, worked plots
  every turn (`doBonusDiscovery`). Call it from an event callback or a turn handler, never while the map is being loaded.
* Saves store every per-bonus array through the class-mapping table of the tagged format: 35 uses of
  `REMAPPED_CLASS_TYPE_BONUSES` - plot resource (CvPlot.cpp 10964, "allow missing"), area, map, plot group, city (free
  bonuses, counts, vicinity flags), player, team, deals. `ReadClassArray` (CvTaggedSaveFormatWrapper.cpp 3415-3471)
  maps each saved index to its type NAME and then to today's index; arrays are allocated for today's count first
  (e.g. CvPlotGroup.cpp 670-680). A save from before the new resources loads with all their counts 0 and no
  resource on any plot; indices shifted by a new file do not matter. The earlier rounds' load of the player's save
  with added Horizons goods is the live proof of the mechanism.
* Removing the files later: a plot with a now-unknown resource reads as "no resource"; arrays with a non-zero value
  for an unknown name add a warning line ("Current assets are missing in-use class ..."), load continues (3455-3459,
  4314-4317).
* Loading with changed XML shows the usual "modifier recalculation" popup (CvInitCore.cpp 2202-2228).
* What a save from before does on load, in short: nothing visible; then the trickle of 1.7 begins.

SAFE: the player's old save keeps loading with the new resources installed (every per-bonus array is remapped by name).
SAFE: `CyPlot.setBonusType` on any plot of a running game, improved or not (the engine itself does it every turn).
RISK: taking the round-7 files out again strips the resources from the plots, with warning lines - by the source no
crash; test G8 before promising an uninstall.

---

## 8. Performance

Loops that scale with the number of bonuses (`GC.getNumBonusInfos()`: 63 uses in CvCity.cpp, 28 in CvPlayer.cpp, 19 in
CvPlayerAI.cpp, 9 in CvPlotGroup.cpp): per city per turn `doVicinityBonus` (CvCity.cpp 21068-21110) and the
had-vicinity update (1460-1466) - both cheap since the rebuilt DLL fills the vicinity cache in one pass over the
city's plots (20990-21056); `updatePlotGroupBonus` on city plots (CvPlot.cpp 1599-1616); the AI value cache.
+20 on 909 is +2.2 % of work that is now a small share of a turn; +40 buildings on 5,710 is +0.7 % in building loops.
Loops over the MAP resources (118 -> 138): `doBonusDiscovery` is bounded by its attempt limits (15 / 45), not by the
list; the AI's improvement valuation walks the list once per plot looked at (two array reads per entry).
SAFE: nothing measurable expected against the run-to-run spread of the turn timings (about 3 %); confirm with one
back-to-back series (G7). Per resource model: a few hundred to 2,500 triangles, as the live ones.

---

## 9. A new tile improvement of our own (short)

* Needs: `ImprovementInfo` (yields, `PrereqTech`, `TerrainMakesValids` / `FeatureMakesValids`, `BonusTypeStructs`,
  `ImprovementUpgrade` + `iUpgradeTime` for a growth chain, `MapCategoryTypes`), a `BuildInfo` (`PrereqTech`, `iTime`
  below 10000, `iCost`, `ImprovementType`, `EntityEvent`, `Button`), an improvement art define (XSD: `Type,
  bExtraAnimations, fScale, fInterfaceScale, NIF, KFM, [SHADERNIF], Button`), and the build on the workers.
  Templates that ran in the game: `staging\OT\Modules\Horizons\Horizons_OT_*.xml`.
* Workers: builds reach existing units by unit merge entries (`zDepend_Horizons_OT_CIV4UnitInfos.xml`: only `Type`,
  `Builds`, and `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>` restated; the two build lists are united).
  Round 3 did 3 space workers. An Earth land improvement needs about 20 units (`probe\worker_builds.tsv`: Worker, the
  seven work animals, Industrial / Modern Worker, Clones, Android Worker, Undead Worker, six culture workers; early
  ones Gatherer / Neanderthal Gatherer), a sea improvement the 7 work boats.
* Art: a static NIF is established - 82 of 173 live improvement art defines have an empty KFM (fort, vertical farm,
  geothermal factory, radio tower ...). Only 28 of the 265 improvements have their own "goal" pieces in the plot
  L-system, so the others can only come from their art define (inference).
* AI and automation: a tile is valued 10 x food + 8 x production + 6 x commerce with the techs of the moment; only
  improvements that have a build count; automated workers replace anything worth less, including hand-placed
  improvements, unless the player option "Automated Workers Leave Old Improvements" is on (`staging\OT\notes_OT.md`,
  sections 2-4). A new Earth improvement competes with farm, mine and cottage lines on every plot of the old empire:
  keep its value clearly apart from theirs (12 points or more) and restrict it by terrain or by resource.

SAFE: the XML side - round 3's improvements, builds and unit merge entries loaded and ran in the game.
UNVERIFIED: round 3's own improvement models were never looked at in the game ("needs eyes" in its notes) - picture
one before building on it.
RISK: more moving parts than any other item of this round. If one is wanted, make it resource-bound (valid only
through `bBonusMakesValid` on our resources, e.g. a saltern on saltpeter / guano), which keeps the AI question small.

---

## Probe folder (`HorizonsDev\content\r7\bonus_probe\`)

| file | what |
|---|---|
| `bonus_tables.py` -> `bonuses.tsv`, `bonus_art.tsv` | every live bonus with placement values, terrain lists, techs, art define (module merges emulated) |
| `imp_tables.py` -> `improvements.tsv`, `imp_bonus.tsv`, `builds.tsv`; `worker_builds.py` -> `worker_builds.tsv` | improvements, their resources, builds, which unit carries which build |
| `bonus_use.py` -> `bonus_use_all.tsv`; `show_building.py` | who uses which resource (12,208 mentions); bonus tags of named buildings |
| `mapstats.py` -> `mapstats.tsv` | real resource counts from 221 maps generated in earlier bench runs |
| `sim_bonus.py`, `make_candidates.py`, `compare_variants.py`, `cand_*.json`, `sim_*.tsv` | offline port of the DLL placement on emulated Sol maps (5 s per Standard map); candidate resources as JSON in, copies per map out. **Authors: put your real terrain rules in a candidate file and run it before fixing `iTilesPer`.** |
| `sol_latitudes.py` | land, terrain and features per latitude on Sol |
| `extract_models.py`, `measure_models.py` -> `models_survey.tsv`, `models\` | resolves art paths like the game (mod, BtS, Warlords, vanilla FPK), 107 extracted resource folders, measurements |
| `font_cells.py`, `font_patch.py`, `font\` | glyph grid analysis, the patch tool (`--selftest`), sheets of both textures |
