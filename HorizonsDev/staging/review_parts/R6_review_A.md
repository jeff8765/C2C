# Round 6 "Atlas" - independent review A (natural wonders, landmarks, stories, Great Survey)

Scope: batches AN, AS, AB, AV, AW, AY as staged on 2026-11-13 (read 10:40-11:40). `Sources\` = `HZ\engine\c2c\Sources\`
(the installed build). I edited nothing outside this file and never started the game. Helper scripts and their output
are in my scratchpad (`reviewA\*.py`, `reviewA\placement\`), not in the tree.

**State seen.** Every staged module file of my six batches is byte-identical to the copy already in
`Assets\Modules\Horizons` (live since 09:53-11:09). AY is fully applied to the live mod: `Assets\Python\Contrib\HzAtlas.py`
(hash identical to the staged copy), `NaturalWonders.py` and `CvRandomEventInterface.py` patched at 11:11 with
`.pre-horizons.bak` backups taken at 11:05. The coordinator's bench run `bench\out\r6a` (11:14, C2C_Sol Duel) exists;
I used it as in-game evidence where it applies. AY was complete when I read it (last staged change 10:16, `notes_AY.md`; read in full).

## Verdict

**Count: BLOCKER 0, MAJOR 5, MINOR 21** (AN-6, AV-3 and AW-4 are "behaves as designed, no fix" notes).

Nothing here will crash or corrupt a game: the features load and place (r6a T1/T2), the art defines resolve, the
buildings and events reference only existing, enabled techs and specialists, every story keeps a free choice, no event
or volcano can remove a wonder, and the Great Survey Python is defensive, correct against the Cy API of this build and
passed its in-game test (r6a T6 21/21). The five MAJOR findings are all "content the player will rarely or never see":
several Earth wonders find almost no plot on small maps (and the map-script quota then loses their slots, AY-1); two
water wonders can never be placed on C2C_Sol; two commerce-only wonders are deleted by the engine's start
normalisation; the random-event weights of the 46 stories were never measured against the real event pool; and the
Richat story has a window no realistic owner hits. One engine "fact" the authors relied on is wrong (`bAddsFreshWater`, MINOR because it is
harmless).

---

## Findings

### AN - Earth natural wonders

**AN-1. MAJOR - `Horizons_AN_CIV4FeatureInfos.xml`, `TerrainBooleans` + `bRequiresFlatlands` of ZHANGYE_DANXIA, HEAVEN_LAKE,
RICHAT, DALLOL, SOSSUSVLEI, SALAR_DE_UYUNI, TSINGY, CAPPADOCIA, BUNGLE_BUNGLE, KAILASH - these often fail to appear on
small maps (and some on cold / wet ones).**

Evidence:
* Placement = one random plot among all plots passing `CvPlot::canHaveFeature` (`Sources\CvPlot.cpp` 5355-5387: no
  feature, no improvement, not PLOT_PEAK, terrain listed, not hills if `bRequiresFlatlands`, coast / river rules), no
  bonus, no `_PLATY_` feature within 2 plots (`Assets\Python\Platyping\NaturalWonders.py` 24-80). Old wonders are placed
  first (lower feature index), and forests / jungle / savanna / flood plains / caves already occupy many plots
  (`CvMapGeneratorUtil.placeC2CBonuses` calls the wonder script last, `CvMapGeneratorUtil.py` 1746).
* Real map, C2C_Sol Duel (`bench\out\r6a\bench.log` 38, the candidate count when the quota skipped them): BAOBABS 4,
  TSINGY 7, HEAVEN_LAKE 9, MONUMENT_VALLEY 10, CAPPADOCIA 11, ZHANGYE_DANXIA 12, GRAND_CANYON 14, RICHAT 14, SOSSUSVLEI 14,
  EREBUS 16 candidate plots on the whole Earth - before the 2-plot spacing between them.
* Monte Carlo of the MGU terrain pipeline (a helper's model of `CvMapGeneratorUtil` + `NaturalWonders.py`, 60 maps each,
  all 50 Earth wonders competing, no quota - a model, not the game; `reviewA\placement\fix_48x32_temperate.txt`):
  share of 48x32 (Duel-sized) maps on which the wonder found a plot: ZHANGYE_DANXIA 3 percent, HEAVEN_LAKE 18, RICHAT 20,
  DALLOL 22, BUNGLE_BUNGLE 53, TSINGY 57, CAPPADOCIA 58, KAILASH 63, SALAR_DE_UYUNI 65, MONUMENT_VALLEY 73,
  CHOCOLATE_HILLS 80, EREBUS 80, GRAND_CANYON 83; on a 96x64 cold map SOSSUSVLEI 60, RICHAT 80 percent
  (`fix_96x64_cold.txt`). From 72x48 up almost everything places (`fix_72x48_temperate.txt`), but SOSSUSVLEI (mean 9
  candidates), ZHANGYE_DANXIA (13), RICHAT / DALLOL / SALAR (14-16) and HEAVEN_LAKE (18) stay thin.
* Causes: BADLAND and JAGGED are small and mostly on hills (a real Standard Sol Earth, `bench\out\sol1\logs\PythonDbg.log`
  1072-1090: BADLAND 17, JAGGED 25 plots in all, flat and hills together), and every land wonder has `bRequiresFlatlands`; ZHANGYE_DANXIA lists
  only ROCKY BADLAND BARREN; HEAVEN_LAKE adds `bNoCoast` (no water neighbour at all - `CvPlot::isCoastal(-1)`,
  `CvPlot.cpp` 1720-1738, counts any lake); PLAINS is a small band in C2C (30 plots on 48x32) and much of it is forested.
* The AN notes' own doubt list names RICHAT / SOSSUSVLEI / EREBUS but misses ZHANGYE_DANXIA and HEAVEN_LAKE, the two
  worst.

Fix (terrain additions that stay true to the place; each roughly doubles or triples the candidates):
| wonder | add | reason |
|---|---|---|
| ZHANGYE_DANXIA | DESERT, SCRUB (keep ROCKY BADLAND BARREN) | the Danxia lies in the arid Hexi corridor |
| HEAVEN_LAKE | drop `bNoCoast`; add PERMAFROST; drop `bRequiresFlatlands` | a summit crater lake: hills are the natural ground; Baikal's `bNoCoast` copy is not needed (the feature is on one plot) |
| RICHAT | BARREN, ROCKY | the Adrar plateau is bare rock round the rings |
| DALLOL | BADLAND | the Danakil is the textbook badland |
| SOSSUSVLEI | BARREN, SCRUB | gravel plains and scrub of the Namib edge |
| SALAR_DE_UYUNI | BARREN | the altiplano round the salar |
| TSINGY | ROCKY, GRASSLAND | limestone karst in dry grassland |
| CAPPADOCIA, BUNGLE_BUNGLE | SCRUB / DESERT | steppe; Kimberley semi-desert |
| KAILASH, MATTERHORN, TORRES_DEL_PAINE, EREBUS | drop `bRequiresFlatlands` | they count as peaks anyway; JAGGED / TUNDRA are far commoner on hills (the AN notes' own doubt) |

Re-run `atlas_check.py` T2 on Duel and Tiny after the change.

Measured addendum (placement helper, real `[MGU]` terrain statistics of 9 C2C_Pangaea maps 48x32-120x80 plus a model
re-implementing the generator; per-wonder table in `reviewA\placement\`): on Standard and larger every one of the 28
places on every simulated map; Tiny and Small lose a few; Duel is a CAPACITY problem (50 wonders x 25-plot exclusion
squares against ~470 land plots) - with the old 22 present, Duel placement rates were SOSSUSVLEI 13 percent, BAOBABS 8,
BUNGLE_BUNGLE 2, HEAVEN_LAKE 10, ZHANGYE_DANXIA 13, SALAR 35; without the old wonders they rise to 65-100 percent.
Terrain additions only change WHO loses on Duel; the quota (AY) is the real Duel fix, which makes AY-1 matter. Cold
climate at Standard: SOSSUSVLEI 50, SALAR 57, BUNGLE 73, MONUMENT_VALLEY 77, RICHAT / ZHANGYE 80 percent. Other
scripts: C2C_Totestra makes only DESERT / PLAINS / GRASSLAND / TUNDRA / ICE (`C2C_Totestra.py` 5976-6001) -> ZHANGYE
impossible; Arboria / Donut have latitude 0 (`C2C_Arboria.py` 127-128) -> EREBUS and PERITO_MORENO impossible;
PerfectMongoose / Tectonics / PlanetGenerator never make PERMAFROST / JAGGED / BADLAND (smaller pools only). The
helper's additions (simulated Tiny / Cold after fix): MONUMENT_VALLEY +DUNES +ROCKY (1.00 / .90), SALAR +BARREN +DUNES
(.98 / .97), RICHAT +ROCKY +BADLAND +SCRUB (.98 / .80), DALLOL +DUNES +BADLAND (.98 / .90), SOSSUSVLEI +SCRUB +BADLAND
+BARREN, BAOBABS +GRASSLAND (1.00 / 1.00), ZHANGYE +DESERT +SCRUB +PLAINS (1.00 / .93), HEAVEN_LAKE +PERMAFROST
+JAGGED +PLAINS, BUNGLE_BUNGLE +ROCKY +GRASSLAND (1.00 / 1.00), EREBUS +TUNDRA. These agree with my table above;
take the union. Also consider moving SOSSUSVLEI earlier in the AN file (index order = priority over RICHAT / DALLOL).
Side find: the live SUGARLOAF (coast terrains + `bNoCoast`) can never be placed - pre-existing, not this round.

**AN-2. MINOR - `bAddsFreshWater` on IGUAZU_FALLS, PERITO_MORENO, HEAVEN_LAKE does nothing useful in this DLL;
ENGINE_FACTS_R6 A2 ("fresh water for neighbours") is wrong.** `CvPlot::isFreshWater` (`CvPlot.cpp` 1776-1814) is true
for the plot that HAS the feature (1803-1806); a neighbour only counts adjacent fresh-water WATER terrain
(`isWaterAndIsFresh`, 1816-1819). City fresh water comes only from buildings (`CvCity::changeFreshWater`, 20331-20345,
fed by `bProvidesFreshWater`). Irrigation reaches neighbours only through an irrigated improvement on the plot
(`isIrrigationAvailable`, 1853-1858), which `bNoImprovement` forbids. So the flag only feeds the map's aqueduct art
weight (`getAqueductSourceWeight`, 12553) and prints "Acts as a source of fresh water" in the help (`CvGameTextMgr.cpp`
30329-30332, `Global_CIV4GameText.xml` 7077) - which a player reads as "irrigates my farms". Same for the four live
wonders that have it. The real effect is already in AB (`bProvidesFreshWater` on the three landmarks). Fix: drop the
flag from the three features (or keep it knowingly as flavour) and correct ENGINE_FACTS A2.

**AN-3. MINOR - water wonders: "list coast terrains first" has no effect, and SEA entries mean "off shore".**
`NaturalWonders.py` 69-70 takes a uniform random candidate; list order is never read. SEA is never adjacent to land
(`CvMapGeneratorUtil.py` 1655-1662 turns only ocean next to coast into SEA), so a GALAPAGOS / GREAT_BLUE_HOLE /
MAELSTROM on SEA (roughly 40-45 percent of their candidates: measured Standard maps COAST_TROPICAL 105-179 vs
SEA_TROPICAL 68-117) is two plots off land - workable, and able to unlock the AB landmark / AV story, only once a
coastal city's radius reaches 2. TWELVE_APOSTLES' SEA entry is dead (its `bCoastalOnly` needs a land neighbour,
`CvPlot.cpp` 1720-1727). Fix if wanted: `bCoastalOnly 1` on GALAPAGOS and GREAT_BLUE_HOLE (candidates stay ample: r6a
GALAPAGOS 100); drop SEA from TWELVE_APOSTLES for honesty.

**AN-4. MAJOR - on C2C_Sol, MAELSTROM and TWELVE_APOSTLES are never placed, and GALAPAGOS / GREAT_BLUE_HOLE can land in
polar seas.** Sol's `afterGeneration` runs `placeC2CBonuses` (which places the wonders, `CvMapGeneratorUtil.py` 1746)
BEFORE `fixEarthClimate` (`C2C_Sol.py` 1194-1196). `placeC2CBonuses` zones water by the DLL latitude
(`CvMapGeneratorUtil.py` 1666-1681), and on Sol the whole Earth disc falls in the tropical band: measured on real Sol
maps by the placement helper (`bench\out\final2` Standard: COAST_TROPICAL 948, SEA_TROPICAL 801, OCEAN_TROPICAL 1951,
zero COAST / SEA / polar water at placement; `mega1` Duel the same - the `[MGU] Map Statistics / After adjustment`
block printed at `CvMapGeneratorUtil.py` 1742, just before placement). MAELSTROM (COAST_POLAR SEA_POLAR COAST SEA) and
TWELVE_APOSTLES (COAST SEA) have no candidate at all; GALAPAGOS / GREAT_BLUE_HOLE / HA_LONG_BAY can go anywhere on
Earth's coast, including the polar rows, and `fixEarthClimate` then keeps their tropical water there
(`C2C_Sol.py` 1187-1189). Sol is the mod's showcase map. Fix: give `placeC2CBonuses` a "place wonders" argument
(default on); Sol calls it off, runs `fixEarthClimate`, then `NaturalWonders().placeNaturalWonders()` itself (AY's quota
patch lives inside that function, so it keeps working). Quick alternative: add COAST_TROPICAL to TWELVE_APOSTLES and
MAELSTROM - wrong for both places; not recommended.

**AN-7. MAJOR - PERITO_MORENO and SOSSUSVLEI (yield 0/0/3) are deleted again at game start when they lie near a
starting plot.** `CvGame::normalizeRemoveBadFeatures` (`CvGame.cpp` 1569-1617, called from 2128 during start
normalisation, after the map script) removes every feature with food <= 0 AND production <= 0 inside each start's city
radius, and half of them out to radius +2 (water ones adjacent to land always). The live yield-less wonders suffer the
same, which is why the guide asked for yields - but these two got commerce only. Every other AN wonder has food or
production. Fix: give both +1 production (the helper suggested the same; Perito's ice-dam meltwater or Sossusvlei's
tourism can carry 1/0/... equally - any food or production >= 1 protects them). AS wonders with 0/0/x are never near an
Earth start, so they are safe.

**AN-5. MINOR - food yield on a wonder switches off terrain damage on its plot.** `CvPlot::getTerrainTurnDamage`
returns 0 on any feature with food yield > 0 (`CvPlot.cpp` 13008-13012, meant for oasis / flood plains). With
MODDERGAMEOPTION_TERRAIN_DAMAGE, GIANT_SEQUOIAS (TAIGA -5), HEAVEN_LAKE (TUNDRA -15 / TAIGA) and AS's SHACKLETON
(LUNAR_* -15, `P2K_CIV4TerrainInfos.xml`) become safe harbours. Harmless; mention it in the notes or accept.

**AN-6. MINOR - `iTurnDamage 10` on MAELSTROM and DALLOL kills.** `CvUnit::doTurn` applies it to every unit with
combat strength on the plot each turn (`CvUnit.cpp` 1814-1818 -> `changeDamagePercent` -> `setDamage`, lethal at max),
no healing there (`CvSelectionGroup.cpp` 723). Pathing avoids it (`CvGameCoreUtils.cpp` 2180, 2839). Fine as designed
(Great Barrier has 15); the feature help shows it. No fix needed - noted because the guide asked who takes it.

Checked and fine: movement cost is ADDED to the terrain's (`CvPlot.cpp` 4449-4453), and `bCountsAsPeak` adds +3 and
PEAK_EXTRA_MOVEMENT (4466-4473) - the four peaks cost 8+ moves, as live Everest; `bCountsAsPeak` plots are impassable
and yield 0 for an owner without `bCanPassPeaks` (`isImpassable` 5600-5615, `calculateNatureYield` 8022-8034 uses the
OWNER's team) - r6a T3 confirms (MATTERHORN 0/0/0, canWork False); `iHealthPercent` reaches every city whose 37 plots
hold it, owned or not (`CvCity.cpp` 8131-8150); TERRAIN_SUN / TERRAIN_ORBIT listed nowhere; no peak `PlotExtraYields`
anywhere (AV leaves them out).

### AS - Solar System natural wonders

Checked and fine: one body per wonder; all 18 placed on a real Sol Duel map (r6a T2 line 40), with the authors' own
Duel risk for SHACKLETON / OLYMPUS_MONS (second wonder on a 21 / 25-plot body) correctly stated; no `bImpassable`
override problem (no SUN / ORBIT terrain); `bNoCoast` on SHANGRI_LA only matters beside Titan's methane seas (4-6
candidates on Duel, 14-16 on Standard). The helper's run of the real SolGeometry code matches the AS notes' counts;
its optional Duel hardening: SHACKLETON +LUNAR_MARE +LUNAR_RILLE, OLYMPUS_MONS +MARTIAN_PERMAFROST +MARTIAN_DESERT
(the Moon is ~2.8 plots in radius on Duel, so TYCHO's 5x5 square covers most of it).

**AS-1. MINOR - SHACKLETON's food yield removes lunar terrain damage on its plot** (see AN-5).

**AS-2. MINOR - `Horizons_AS_CIV4ArtDefines_Feature.xml` (art step): `bAnimated 1` on six wonders** where every live
wonder has 0 (the AS notes flag it). Not mine to judge visually; the bench should look at those six in r6a shots.

### AB - landmark buildings

Checked and fine: the 28 Earth "Wonder of Nature" buildings sit inside the live envelope on every axis I measured
(`reviewA\ab_dump.py`; aggregate score 29-46 against the live 25-66 - none stronger than the strongest live one); the
live common block (TECH_LANGUAGE, iCost 10, tourism property active at Exploration) is copied exactly; every
`PrereqOrFeature` names exactly its own feature; the five Earth generics list the 22 old + 28 new + the two reef
variants, the space pair 15 / 18 of the AS wonders (diff script `reviewA\xcheck.py`); all 61 techs exist and are enabled
(`reviewA\techs.py`); the five colony cores exist, are `bAutoBuild` and carry the matching map category
(`P2K_CIV4BuildingInfos.xml`); map-category gating is "city plot terrain shares one category with the building"
(`CvCity::isValidBuildingLocation` 18289-18320 -> `isMapCategory`, `CvGameCoreUtils.h` 385-404); r6a T3 confirms build /
no-build per body. Space numbers are ordinary-building sized (8-34 research, 8-24 culture) - small next to the live
Reconnection / Farside observatories.

**AB-1. MINOR - Rover Trail / Planetary Park also open to orbital cities beside Mars, Venus and Mercury.** Both list
MAPCATEGORY_SOLAR_SYSTEM (and need no colony core), and INNER_SOLAR_SYSTEM / OUTER_SOLAR_SYSTEM space carries
SOLAR_SYSTEM (`P2K_CIV4TerrainInfos.xml`). An open-space habitat whose radius reaches Olympus Mons or Maxwell Montes can
build a "Rover Trail" there; the notes' sentence "the four surface-colony bodies keep their landmarks to cities ON the
body" holds for the Wonder of Nature buildings only. Fix: either accept (it is a viewing trail) or require one of the
five colony cores in `PrereqInCityBuildings` (an OR is not available there - use `PrereqOrBuildings`).

**AB-2. MINOR - Scenic Railway obsolete at Skyroads (x107).** In any game that receives the wonders late (the Great
Survey in the player's Transhuman game) it is never buildable; r6a T3 lines 401-402 show exactly that failure (the
bench player knows every tech). Intentional per the notes; mention it in the pedia/strategy or drop the obsolescence
(a scenic railway is still a scenic railway).

**AB-3. MINOR - performance of the five 52-feature `PrereqOrFeature` lists.** `isValidTerrainForBuildings`
(`CvCity.cpp` 20296-20325) walks EVERY feature index and, for each
listed one, every plot of the city's radius - 52 x radius plots per call, for 5 buildings in every Earth city whenever
`canConstructInternal` runs with `!bTestVisible`. The can-construct cache absorbs most of it; I flag it only because the
player's game has 161 cities. No change proposed unless the bench shows it in a profile.

### AV - Earth stories

Checked and fine: every trigger is `bOwnPlot` + `iNumPlotsRequired 1` + exactly its own feature, no `bPickCity`,
not recurring; `canTrigger` tests the owner first (`CvPlot.cpp` 11996-12002); the event city is
`findCity(plot, owner, any area)` (`CvPlayer.cpp` 21104-21109); `%s1` is used only in world news, `%s2_city` in both
(as round 4 learned); effects used (gold with `bGameSpeedScale`, culture, `iHappy`, `iHealth`, `iHappyTurns`, free
specialists, `PlotExtraYields`) are all city-local, permanent ones replay correctly (`CvCity::applyEvent`, `CvCity.cpp`
18600-18710: happy 18604, health, free specialists 18708 are modifier effects; happy turns and anger are guarded by
`!adjustModifiersOnly`); positive culture never greys a choice except at the int32 ceiling (`CvCity::canApplyEvent`
`100 * culture + cultureTimes100 < 0`); 27 of 28 triggers have only free choices and TSINGY's one cost is 50 gold; no
`iFeatureChange`, no bonus / improvement / route change; peak wonders get no plot reward. r6a T4 fired all 28 for an
owner and none for a non-owner.

**AV-1. MAJOR - the weights (60 AV, 40 AW) were never set against the real event pool; most of the 46 stories may never
fire, and several have short windows.** How a story fires (`CvPlayer::doEvents`, `CvPlayer.cpp` 22614-22670): on
7-10 percent of turns (`EVENT_PROBABILITY_ROLL_SIDES` 100 vs `iEventChancePerTurn` 7-10 in `CIV4EraInfos.xml`) ONE
trigger is drawn, weighted, from every trigger currently possible for that player. The live mod has 670 positive-weight
triggers summing to 72,121 (`reviewA` count over `CIV4EventTriggerInfos.xml` + modules). If the pool possible for a
mid-game player is W, a weight-60 story's chance per turn is about 0.08 x 60 / W: W = 3,000 gives one fire in ~600
turns, W = 10,000 one in ~2,000. Round 4 chose 12-60 for stories that could fire in ANY city; here only ONE player can
ever qualify, and 12 AV stories expire after one or two eras. Nobody measured W. Fix: let the bench measure W (sum of
`iWeight` over triggers for which `initTriggeredData(i, False, ...)` returns data, on two saves: early Medieval and the
player's Transhuman copy), then size the weights so a story fires within ~20-40 turns of ownership (likely 300-1,000);
or, simpler and deterministic, give the 46 triggers `iWeight -1` (fires the first turn its owner has the tech - one
popup per wonder, which is what "the story of the place you now hold" means; acceptable because only an owner
qualifies; check the Survey case below).
Caveat for -1: after the Great Survey in a late game an owner could get several stories in one turn - acceptable (one
per wonder held), but say so.

**AV-2. MAJOR - `EVENTTRIGGER_HZ_AV_RICHAT`: window Flint Knapping (x8) to Bronze Working (x29).** The owner must hold a
flat DESERT / DUNES plot in mid-Prehistoric to early Ancient (borders of radius 1-2) and win the random draw in that
window. In practice the story is almost never seen, and never after the Great Survey. Fix: drop the ObsoleteTechs and
retell it as a story that ages well (Theodore Monod's documentation of the Guelb er Richat, 1974, already in the AV
notes; or the early astronauts who used it as a landmark from orbit - fact-check the mission before use) or as "the
old camps" found by archaeologists - keep the hand-axe facts as what the archaeologists find.

**AV-3. MINOR - AI owners take the gold choice** (`AI_eventValue` adds gold at face value, `CvPlayerAI.cpp` 20669-20670;
culture only /2, happy turns x10). Expected behaviour; r6a T4 shows the AI taking culture or gold. No fix.

**AV-4. MINOR - two choice texts promise empire-wide reach for a one-city effect:** MONUMENT_VALLEY_2 "Show the films in
every cinema." (+1,200 culture in one city), GRAND_CANYON_2 "Sell the expedition's photographs in every city." (gold -
harmless). Reword MONUMENT_VALLEY_2 to "Premiere the films in <%s2_city>." style or accept.

### AW - space stories

Checked and fine: same trigger pattern as AV, no ObsoleteTechs, one free choice in all 18 (choice 1: +5 permanent
happiness, sometimes +1 commerce on the plot); gold costs are speed-scaled; culture bursts 10,000-15,000; two Great
Scientists as permanent free specialists (`changeFreeSpecialistCount`, replays correctly). At the player's scale
(1.3 billion gold, 3.25M research per turn, ROUND3_GUIDE) every AW reward is small change, which is honest; for a
normal Nanotech player 50,000-90,000 gold (TYCHO_3, VALHALLA_3, GREAT_DARK_SPOT_3) is a large but one-off sum, in line
with round 3's OE events. Only humans own space plots (the AI never founds space cities).

**AW-1. MINOR - TYCHO_3 / VALHALLA_3 pair a gold windfall with `iHurryAnger 4`; the AI takes them and hurts its city**
(r6a T4 line 467: AI chose TYCHO_3, "Signia: happy -4"). Harmless for humans (they read the hover), but the text "Run a
railway along the bright rays for visitors" / "Build the first great port" says nothing about unrest. Fix: add "the
workers are driven hard" or drop the anger and halve the gold.

**AW-2. MINOR - facts told differently across batches.** SHACKLETON depth: AS deliberately says "several kilometres"
because sources disagree (3-4.2 km, notes_AS), AW says "more than 4 kilometers deep"; width 20 km (AS) vs 21 km (AB,
AW). Fix: AW "several kilometers deep", one width everywhere.

**AW-3. MINOR - spelling.** AW writes "kilometers", "meters", "center", "sterilized" (US); AN / AS / AB write
"kilometres", "metres", "centre" (British). Pick one (the pack so far uses British).

**AW-4. MINOR - all 18 AW triggers stay "possible" for every AI player for the rest of the game** (no AI ever owns the
plot, so they never fire and are never marked fired) and each scans the whole map on every eligible turn
(`initTriggeredData` loops `numPlots`, `CvPlayer.cpp` 21082-21093; cheap per plot because `canTrigger` tests the owner
first). With AV that is up to 46 x 23,104 plot tests per player per eligible turn on a Standard Sol map - a few
hundredths of a second per turn in total. No fix needed; noted for the performance log.

### AY - the Great Survey

Read as a hostile tester against `CyMap.cpp`, `CvPythonPlotLoader.cpp`, `CyGameInterface.cpp`,
`CvPythonGlobalContextLoader.cpp`, `CyInfoInterface2.cpp` and `CvUtil.sendMessage`: every call exists with the
signature used (`plots()` returns a list of CyPlot, `getBonusType(-1)` = real bonus, `canHaveFeature(int)`,
`setFeatureType(int, int)`, `isRevealed(team, bool)`, `GetWorldBuilderMode`, `getSorenRandNum`, `FeatureInfo.isTerrain`,
`getNumWorldInfos` / `getWorldInfo`). Python 2.4 safe (no conditional expressions, `set` builtin exists in 2.4). Every
entry point catches its own errors; the wrappers return the safe default if the import fails; the map-script hook falls
back to "no quota". The trigger is `bGlobal`, non-recurring, `iWeight -1`, `PythonCanDo`; fired is set only when a
choice is applied (`applyEvent`, `CvPlayer.cpp` 21743-21745) and choice 2 is always available, so no leak. Only humans
are asked; under AI autoplay the question waits (correct). Random numbers only in synchronised code
(`getSorenRandNum` in the map script and in the event callback); the help line uses none. The volcano guard sits in
front of the old list (`CvRandomEventInterface.py` 5986-5992 live) and covers every `_PLATY_` feature. The patch script
is idempotent, keeps line endings, backs up once, reverts byte-exactly; `integrate.py` knows HzAtlas.py (line 56).
r6a T6: 21/21 in the real game (decline, commission, quota 8 on Duel, spacing, no duplicates, help line, volcano guard).

**AY-1. MINOR (MAJOR if AN-1 is not fixed) - the map-script quota is drawn BEFORE placement, so a skipped slot is lost
when a chosen wonder finds no plot; small maps lose most.** The AY notes disclose this ("a skipped wonder does not take
a free place"); I rate it because AN-1's failure rates make it bite. `earthQuotaSkips()` (HzAtlas 159-174) picks the N wonders to keep up front; the patched
loop then simply `continue`s the others (`NaturalWonders.py` live 17-31). A kept wonder with no candidate (AN-1) leaves
its slot empty. r6a T2: Duel quota 8, placed 7 (line 36). With the AN-1 failure rates a Duel / Tiny map can lose 2-4 of
its 8-12. The survey path already refills (`_placeMissing` 353-361). Fix: in `placeNaturalWonders`, skip a Horizons
Earth wonder only once the quota of placed ones is reached, and visit the Horizons Earth wonders in a random order
drawn by HzAtlas (e.g. `HzAtlas.earthOrder()` returning a shuffled index list and a quota; the loop counts successful
placements). Keep "no random number on Huge" for the seed-identity test.

**AY-2. MINOR - multiplayer: `_noRoom` is per-machine session memory, so `PythonCanDo` can differ between machines.**
`_canDoSurvey` returns False for 10 turns after a scan found no room (HzAtlas 410-412); a machine that loaded the game
later (or after a crash/rejoin) has no `_noRoom` and scans; if the map changed in between (a road or improvement
removed), one machine fires the trigger and the other does not -> out of sync. Only on maps with no Horizons wonder and
no room, only in MP. Fix: drop the cache (one full scan every 10 turns is cheap, ~135k engine calls, TESTPLAN section 12)
or key it on something synchronised and saved (e.g. recompute every turn whose number is divisible by 10).

**AY-3. MINOR - a survey can drop a peak wonder or a damage wonder on a plot where units stand.** `_scan` (HzAtlas
255-274) checks bonus, route, city and `canHaveFeature`, not units. KAILASH / MATTERHORN / TORRES_DEL_PAINE / EREBUS
make the plot impassable for teams without Mountaineering (NPC animals, barbarians); MAELSTROM / DALLOL start damaging
whatever stands there. Fix: skip plots with `pPlot.getNumUnits() > 0` (bound in CyPlot) - candidates are plentiful.

**AY-4. MINOR - several human players: the first human in turn order decides for everybody** (bGlobal trigger and
events, `setTriggerFired` 20800-20811). Acceptable; say so in the trigger text ("for the whole world").

**AY-5. MINOR - the player's own game.** Their game is a WorldBuilder scenario (`SM - Snofru Large02_V3`, per
`R5_review.md`), Large, Transhuman: the survey will offer up to 24 Earth wonders and no space wonders (no space terrain
on that map), mostly on water and the few unimproved plots; 12 AV stories are already expired there and AW never
applies. Worth one line in the guide / release notes so the player knows what to expect.

### Across batches

Checked and fine: AB / AV / AW name exactly the 46 Types AN / AS define; AV / AW `EventArt` = `hz_av_<name>.dds` for every
trigger; art tables have no duplicate (id, kind) rows and every alias points at an existing `hz_nw_` id; no display name
of AN / AS / AB collides with `names_existing_r6.tsv` (exact and parenthesis-stripped match); heights / sizes / dates
agree across AN / AS / AB / AV / AW except AW-2 (my extraction: `reviewA\facts.txt`).

**X-1. MINOR - AW's triggers live in the AV namespace** (`EVENTTRIGGER_HZ_AV_TYCHO` ...), as the guide's naming row
says; just note that a future "AV" search hits both batches, and the uninstall-by-batch rule (`integrate.py`) must use
the file names, not the Type prefix.

---

## Not verifiable without the running game (for the bench owner)

1. The event pool weight W for a mid-game player (AV-1): sum of `iWeight` of triggers whose `initTriggeredData(i,
   False, ...)` returns data, in an early-Medieval save and in a copy of the player's Transhuman save. Then the real
   per-turn chance of a 60 / 40 story.
2. AN-1 terrain additions: rerun `atlas_check.py` T2 on Duel, Tiny and Small (temperate and cold) and count Earth
   wonders placed against the quota, before and after.
3. Whether a wonder on a SEA plot (AN-3) is inside a typical coastal city's radius early enough for the AB landmark and
   the AV story.
4. r6a T3 FAILs on my batches look like harness artefacts, not content: the six water wonders "not workable by the
   capital" (the test plot is a land plot given water terrain), HEAVEN_LAKE / SHANGRI_LA "refused" (the test plot has a
   water neighbour, so `bNoCoast` refuses it - correct behaviour), SCENIC_RAILWAY (obsolete: the bench player knows
   Skyroads). Please confirm.
5. The look of the six `bAnimated 1` space wonders and of the fallback models (AS art file).
6. The Great Survey in a copy of the player's save (TESTPLAN run D, with `setTestMode(True, 0)`): how many Earth wonders
   find room on a fully developed Large Transhuman map, and that the AV stories that can still fire do not arrive as a
   burst.
7. Whether a peak wonder dropped on a plot with an animal on it (AY-3) leaves the unit stuck or merely slow.
