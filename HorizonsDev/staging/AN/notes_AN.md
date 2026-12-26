# Batch AN - Wonders of nature, Earth (round 6 "Atlas") - notes

Generator `_work\gen_an.py` (one table, SPEC) writes `Modules\Horizons\Horizons_AN_CIV4FeatureInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_AN_CIV4GameText.xml`, `art_AN.tsv` (84 rows) and `_work\table_AN.md`.
Checker `_work\verify_an.py`: 0 failures. `hz_validate.py staging\AN` (now reads FeatureInfos and the feature art
defines): 28 errors, all "<iAppearance> is forbidden" - the validator predates the iAppearance -1 rule below; 0 before
that change. Word counts use the validator's rule (`hz_validate._words`: "2,744" counts as two).
(`Modules\Horizons\Horizons_AN_CIV4ArtDefines_Feature.xml` and `Assets\art\Terrain\Horizons\hz_nw_*` are not mine -
written by the art step.)

## What was made (after review A, 2026-11-13)

All 28: `FEATURE_PLATY_HZ_NW_<NAME>`, `iSeeThrough 1`, `bNoCity`, `bNoImprovement`, `bNoBonus`, `bNukeImmune`,
`bIgnoreTerrainCulture`; ArtDefineTag `ART_DEF_FEATURE_HZ_NW_<NAME>`. Land wonders `bRequiresFlatlands 1` except the
four peaks and Heaven Lake. Every wonder gives at least 1 food or 1 production (see AN-7 below).

| # | NAME | display | region | terrains | flags | F/P/C | move | words |
|---|---|---|---|---|---|---|---|---|
| 1 | GRAND_CANYON | Grand Canyon | N America (Arizona) | ROCKY BADLAND DESERT SCRUB | bRequiresFlatlands, iDefense 25 | 0/1/3 | 2 | 120 |
| 2 | MONUMENT_VALLEY | Monument Valley | N America (Utah / Arizona) | DESERT SCRUB BADLAND ROCKY DUNES | bRequiresFlatlands, iDefense 25 | 0/1/2 | 1 | 118 |
| 3 | BEAR_LODGE | Bear Lodge (Devils Tower) | N America (Wyoming) | PLAINS GRASSLAND | bRequiresFlatlands, iDefense 25 | 0/1/2 | 1 | 120 |
| 4 | GIANT_SEQUOIAS | Giant Sequoias | N America (California) | GRASSLAND TAIGA LUSH | bRequiresFlatlands, iHealthPercent 100 | 1/1/2 | 2 | 115 |
| 5 | GREAT_GEYSIR | Great Geysir | Iceland | TUNDRA TAIGA PERMAFROST ROCKY | bRequiresFlatlands | 0/2/2 | 1 | 112 |
| 6 | TORRES_DEL_PAINE | Torres del Paine | S America (Chile) | TUNDRA TAIGA PLAINS | bCountsAsPeak | 0/2/3 | 2 | 115 |
| 7 | SALAR_DE_UYUNI | Salar de Uyuni | S America (Bolivia) | SALT_FLATS DESERT BARREN | bRequiresFlatlands, bNoRiver | 0/1/2 | 1 | 117 |
| 8 | IGUAZU_FALLS | Iguazu Falls | S America (Argentina / Brazil) | LUSH GRASSLAND MUDDY | bRequiresFlatlands | 1/0/3 | 2 | 120 |
| 9 | PERITO_MORENO | Perito Moreno Glacier | S America (Argentina) | TUNDRA PERMAFROST ICE TAIGA | bRequiresFlatlands | 0/1/3 | 2 | 116 |
| 10 | GALAPAGOS | Galapagos Islands | S America (Ecuador), Pacific | COAST_TROPICAL SEA_TROPICAL | water | 2/0/2 | 2 | 118 |
| 11 | MATTERHORN | Matterhorn | Europe (Switzerland / Italy) | TUNDRA TAIGA PERMAFROST JAGGED ROCKY | bCountsAsPeak | 0/1/4 | 2 | 119 |
| 12 | MAELSTROM | Maelstrom (Moskstraumen) | Europe (Norway) | COAST_POLAR COAST | water; bCoastalOnly, iTurnDamage 10 | 2/0/2 | 2 | 117 |
| 13 | CAPPADOCIA | Fairy Chimneys of Cappadocia | Anatolia (Turkey) | ROCKY PLAINS BARREN SCRUB | bRequiresFlatlands, iDefense 25 | 1/1/2 | 1 | 106 |
| 14 | TSINGY | Tsingy de Bemaraha | Africa (Madagascar) | SCRUB PLAINS LUSH ROCKY GRASSLAND | bRequiresFlatlands, iDefense 25 | 0/1/2 | 2 | 101 |
| 15 | SOSSUSVLEI | Sossusvlei | Africa (Namibia) | DUNES DESERT BARREN SCRUB | bRequiresFlatlands | 0/1/3 | 2 | 108 |
| 16 | RICHAT | Richat Structure | Africa (Mauritania) | DESERT DUNES BARREN ROCKY BADLAND | bRequiresFlatlands | 0/1/2 | 1 | 107 |
| 17 | DALLOL | Dallol | Africa (Ethiopia) | SALT_FLATS DESERT BARREN BADLAND | bRequiresFlatlands, iTurnDamage 10 | 0/2/2 | 1 | 108 |
| 18 | BAOBABS | Avenue of the Baobabs | Africa (Madagascar) | SCRUB PLAINS GRASSLAND | bRequiresFlatlands | 1/0/2 | 1 | 112 |
| 19 | ZHANGJIAJIE | Zhangjiajie Pillars | Asia (China) | LUSH GRASSLAND MUDDY | bRequiresFlatlands, iDefense 25 | 0/1/3 | 2 | 100 |
| 20 | ZHANGYE_DANXIA | Zhangye Danxia | Asia (China) | ROCKY BADLAND BARREN DESERT SCRUB | bRequiresFlatlands | 0/1/2 | 1 | 102 |
| 21 | KAILASH | Mount Kailash | Asia (Tibet) | JAGGED PERMAFROST TUNDRA ROCKY | bCountsAsPeak | 0/1/4 | 2 | 118 |
| 22 | HA_LONG_BAY | Ha Long Bay | Asia (Vietnam) | COAST_TROPICAL COAST | water; iDefense 25 | 1/0/3 | 2 | 117 |
| 23 | CHOCOLATE_HILLS | Chocolate Hills | Asia (Philippines) | GRASSLAND LUSH | bRequiresFlatlands | 1/0/2 | 1 | 112 |
| 24 | HEAVEN_LAKE | Heaven Lake (Mount Paektu) | Asia (Korea / China) | TAIGA ROCKY TUNDRA PERMAFROST JAGGED | (hills allowed) | 1/0/2 | 1 | 120 |
| 25 | BUNGLE_BUNGLE | Bungle Bungle Range | Oceania (Australia) | SCRUB PLAINS BARREN DESERT ROCKY | bRequiresFlatlands, iDefense 25 | 0/1/2 | 2 | 116 |
| 26 | TWELVE_APOSTLES | Twelve Apostles | Oceania (Australia) | COAST | water; bCoastalOnly | 1/0/2 | 2 | 117 |
| 27 | EREBUS | Mount Erebus | Antarctica (Ross Island) | ICE PERMAFROST JAGGED TUNDRA | bCountsAsPeak | 0/2/3 | 2 | 113 |
| 28 | GREAT_BLUE_HOLE | Great Blue Hole | Caribbean (Belize) | COAST_TROPICAL | water; bCoastalOnly | 1/0/3 | 2 | 117 |

Soundscapes (live values defined in `Assets\XML\Audio\AudioSoundscapeScripts.xml`): DESERT, PLAINS, GRASSLAND, FOREST,
JUNGLE, TUNDRA, PEAK, COAST, OCEAN, chosen per place.

## Review A changes (applied 2026-11-13; backup of the pre-review generator in the AN scratch folder)

* **AN-1 terrain / flatland** (union of the reviewer's table and the placement helper's list, each true to the place):
  MONUMENT_VALLEY +ROCKY +DUNES; SALAR_DE_UYUNI +BARREN (altiplano); CAPPADOCIA +SCRUB (steppe; DESERT not added - central
  Anatolia is not desert); TSINGY +ROCKY +GRASSLAND; SOSSUSVLEI +BARREN +SCRUB (gravel plains of the Namib edge); RICHAT
  +BARREN +ROCKY +BADLAND (Adrar plateau); DALLOL +BADLAND; BAOBABS +GRASSLAND (Menabe savanna; the third terrain);
  ZHANGYE_DANXIA +DESERT +SCRUB (arid Hexi corridor); HEAVEN_LAKE +PERMAFROST +JAGGED, `bNoCoast` and `bRequiresFlatlands`
  dropped (a summit crater: hills are its natural ground); BUNGLE_BUNGLE +DESERT +ROCKY; EREBUS +TUNDRA; KAILASH,
  MATTERHORN, TORRES_DEL_PAINE, EREBUS: `bRequiresFlatlands` dropped (they count as peaks anyway). SOSSUSVLEI moved before
  RICHAT in the file (feature index = placement order). At most five terrains per wonder.
* **AN-7 start clean-up**: confirmed in `HZ\engine\c2c\Sources\CvGame.cpp` 1569-1617, `CvGame::normalizeRemoveBadFeatures`:
  for every living PC player's starting plot it removes the feature from EVERY plot of the 21-plot city radius
  (`NUM_CITY_PLOTS` via `plotCity`) whose FeatureInfo has `getYieldChange(FOOD) <= 0` AND `getYieldChange(PRODUCTION) <= 0`;
  then, out to `CITY_PLOTS_RADIUS + 2`, such a feature is removed always on water next to land, on other water with
  1/2 chance inside the outer ring, on land with 1/2 chance (1/4 with a bonus) inside the outer ring. It reads the
  feature's own yields, not the plot's, so a peak wonder's 0 plot yield does not matter. Fix: PERITO_MORENO 0/0/3 ->
  0/1/3 (meltwater, ice quarrying of old) and SOSSUSVLEI 0/0/3 -> 0/1/3. Every AN wonder now has food or production >= 1;
  the checker enforces it. (The 21 yield-less OLD wonders are still deleted near starts - pre-existing, not AN.)
* **AN-2**: `bAddsFreshWater` removed from IGUAZU_FALLS, PERITO_MORENO, HEAVEN_LAKE (in this DLL it only makes the
  wonder's own plot fresh; the real fresh water is in batch AB's landmarks). The checker now forbids the tag.
* **AN-3**: `bCoastalOnly 1` on MAELSTROM and GREAT_BLUE_HOLE (a land neighbour), as TWELVE_APOSTLES. Their SEA
  terrains (SEA_POLAR + SEA, SEA_TROPICAL, and SEA on the Apostles) were dropped: SEA plots never touch land
  (`CvMapGeneratorUtil.py` 1655-1662), so with `bCoastalOnly` they were dead entries that only misled readers of the
  file. GALAPAGOS keeps SEA_TROPICAL and may lie offshore (an ocean archipelago).
* **AN-5 (note only)**: a wonder with food yield > 0 cancels terrain damage on its own plot (`CvPlot::getTerrainTurnDamage`),
  so with terrain damage on, GIANT_SEQUOIAS (taiga) and HEAVEN_LAKE (tundra / permafrost) are safe plots. Accepted.
* **AN-6 (note only)**: `iTurnDamage 10` on MAELSTROM and DALLOL hits every unit with strength standing there each turn,
  no healing on the plot, and can kill one that stays; pathing avoids it. As designed (Great Barrier 15).

### Candidate plots after the fix (model, not the game)

The review helper's model of the C2C terrain pipeline (`simearth.py`, copied to the AN scratch `sim\` folder, run with
the new file; `raw.py` there). "raw" = plots that pass `canHaveFeature` with no other natural wonder on the map
(mean over the maps); "quota hit" = share of games in which the wonder, once drawn by the AY quota, found a plot with the
old 22 wonders placed first.

| wonder | Duel 48x32 temperate (30 maps, quota 8): raw old -> new, quota hit | Standard 96x64 cold (10 maps, quota 20): raw old -> new |
|---|---|---|
| MONUMENT_VALLEY | 14 -> 27, 0.88 | 25 -> 54 |
| TORRES_DEL_PAINE | 22 -> 27, 1.00 | 124 -> 144 |
| SALAR_DE_UYUNI | 13 -> 17, 0.88 | 17 -> 29 |
| PERITO_MORENO | 66 -> 66 (yield change only), 1.00 | 387 -> 387 |
| MATTERHORN | 38 -> 45, 1.00 | 239 -> 290 |
| MAELSTROM | 283 -> 128 (coast only now), 1.00 | 655 -> 282 |
| CAPPADOCIA | 18 -> 24, 1.00 | 61 -> 73 |
| TSINGY | 16 -> 58, 1.00 | 46 -> 208 |
| SOSSUSVLEI | 14 -> 26, 0.67 | 23 -> 54 |
| RICHAT | 14 -> 26, 0.83 | 23 -> 61 |
| DALLOL | 24 -> 25, 1.00 | 43 -> 46 |
| BAOBABS | 14 -> 51, 1.00 | 39 -> 184 |
| ZHANGYE_DANXIA | 12 -> 25, 0.78 | 38 -> 59 |
| KAILASH | 30 -> 36, 1.00 | 190 -> 234 |
| HEAVEN_LAKE | 11 -> 45, 1.00 | 80 -> 290 |
| BUNGLE_BUNGLE | 19 -> 30, 0.77 | 58 -> 83 |
| EREBUS | 53 -> 74, 0.93 | 302 -> 427 |
| TWELVE_APOSTLES | 97 -> 97 (dead SEA entry removed), 1.00 | 228 -> 228 |
| GREAT_BLUE_HOLE | 85 -> 39 (coast only now), 1.00 | 195 -> 97 |

Without the AY quota a Duel map cannot hold all 50 Earth wonders (25-plot exclusion squares), so the full-list model
still starves the end of the list (that is a capacity limit, not a terrain one: review A, measured addendum).

## iAppearance -1 (bench run B, 2026-11-13: seventeen Maelstroms on a Continents map)

Every wonder now carries `<iAppearance>-1</iAppearance>` (this reverses the guide's old "never iAppearance"; the default
0 was the bug). Read in `HZ\engine\c2c\Sources`:
* `CvGame::normalizeAddExtras` - both feature loops (`CvGame.cpp` 1912 and 2050) give an empty, bonus-less plot of a
  start's radius the FIRST FeatureInfo with `getAppearanceProbability() > -1` AND food + production > 0 AND
  `canHaveFeature`. With the default 0 every AN wonder qualified (all have food or production since AN-7), the Maelstrom
  first wherever coast came up. -1 fails `> -1`: the wonder is out of both loops.
* Every other reader only compares, so -1 cannot misbehave: `CvMapGenerator::addFeatures` (`CvMapGenerator.cpp` 554,
  `getMapRandNum(10000) < value` - never true for -1); `CvGame.cpp` 1478 (`== 10000`, river features); Python
  `CvMapGeneratorUtil.py` 1220-1222 (`> -1` and `rand(10000) < value`); map scripts C2C_World 4623, C2C_World_Remixed
  4590, C2C_Arboria 182, C2C_PerfectMongoose 5408, C2C_PerfectWorld2f 5852, C2C_Planet_Generator 3174 (`random < value`),
  C2C_Tectonics 2140 (`== 10000`). No modulo, no index. `CvFeatureInfo::copyNonDefaults` (`CvInfos.cpp` 13618) only
  matters for a same-Type merge entry (none). The live features that are never placed at random use -1 too (the reef
  Beacon / Lighthouse variants).
* The "food or production >= 1" rule stays (AN-7, `normalizeRemoveBadFeatures`). The checker requires both.
* Until the tools engineer updates `hz_validate.py`, it reports 28 errors "<iAppearance> is forbidden on a natural
  wonder" - expected, not worked around.

## Earlier decisions (still valid)

* **Yield tag**: `YieldChanges` children are `<iYieldChange>` (the live core name, 66 uses), read by position.
* **Four peaks**: Torres del Paine, Matterhorn, Kailash and Erebus (the guide marks three; rule 1 allows four). Erebus
  is a 3,794 m volcano and the live volcano wonders all count as peaks. Peaks yield 5 (others 3-4) because they are
  yield-less and closed until Mountaineering.
* Hazards `iTurnDamage 10`: MAELSTROM, DALLOL. `iDefense 25` where the ground is a natural fortress (live value of Uluru /
  Devil's Table / Shark Bay). `iHealthPercent 100` only on GIANT_SEQUOIAS. `bNoRiver` on SALAR_DE_UYUNI (as the Dead
  Sea). `bCoastalOnly` on the three shore-bound water wonders.
* Display names follow the guide table exactly. "Tse Bii' Ndzisgaii" is written in three words (fact-check).
* No `PropertyManipulators`.
* File header: XML declaration + the A2 root element, plus one generated-file comment line.

## Sources (every number in the texts was checked; two independent fact-check passes, 2026-11-13)

| wonder | checked against |
|---|---|
| Grand Canyon | nps.gov/grca (explorers; sacred-canyon page for Hopi Ongtupqa / Sipapuni / spirits of the dead): 446 km, 29 km, >1,800 m, 5-6 Ma incision (debated), Havasupai, Hopi-guided Cardenas party 1540 |
| Monument Valley | Wikipedia Monument Valley + Navajo Parks: ~300 m buttes, Mittens, de Chelly sandstone over Organ Rock Shale, Tse Bii' Ndzisgaii "valley of the rocks", tribal park 1958 |
| Bear Lodge | nps.gov/deto (formation: ~50 Ma park service, ~40 Ma USGS; first stories; >20 affiliated tribes; first national monument 1906); 265 m (867 ft) base to summit |
| Giant Sequoias | nps.gov/seki/learn/nature/sherman.htm (83.8 m, 1,487 m3); Wikipedia Sequoiadendron giganteum (bark ~90 cm, 70-81 groves, >3,000 years, cones opened by fire) |
| Great Geysir | Wikipedia Geysir: geysa "to gush", Haukadalur, eruptions 60 m and more, Strokkur every few minutes, 1294 earthquakes |
| Torres del Paine | Michel et al. 2008, Geology (laccolith 12.59-12.50 Ma, archive-ouverte.unige.ch/unige:21547); paine = blue (Aonikenk); national park 1959 |
| Salar de Uyuni | Wikipedia Salar de Uyuni: 10,582 km2, 3,656 m, relief under 1 m, Incahuasi cacti, Tunupa legend |
| Iguazu Falls | Wikipedia Iguazu Falls: 2.7 km, 150-300 falls with water level, Devil's Throat ~80 m, basalt, y guasu "big water", Cabeza de Vaca 1541 |
| Perito Moreno | Wikipedia Perito Moreno Glacier: ~5 km front, ~74 m above water, Southern Patagonian Ice Field, long equilibrium then recent retreat, irregular ice-dam ruptures, named after Francisco Moreno |
| Galapagos | Wikipedia Galapagos Islands: 906 km to the mainland, hotspot, Berlanga 1535, Darwin 1835, endemic fauna |
| Matterhorn | Wikipedia Matterhorn: 4,478 m, Cervino, first ascent 14 July 1865, four of seven died; summit rocks of Adriatic (African-side) origin |
| Maelstrom | Wikipedia Moskstraumen: between Lofotodden (Moskenesoya) and Mosken, Dutch "grinding stream", Olaus Magnus Carta Marina 1539, Poe 1841, Verne, cod grounds |
| Cappadocia | whc.unesco.org/en/list/357: tuff from Erciyes / Hasan, fairy chimneys, rock-cut Byzantine churches, underground cities |
| Tsingy | Wikipedia Tsingy de Bemaraha Strict Nature Reserve + UNESCO: WHS 1990, Decken's sifaka, name "where one cannot walk barefoot" (hedged) |
| Richat | Wikipedia Richat Structure (Matton et al. 2005): ~40 km, eroded dome, ~100 Ma magmatism, Guelb er Richat |
| Dallol | Wikipedia Dallol (Ethiopia) / Guinness: 1960-66 mean 34.4-34.6 C, pH below 0, Afar (and Tigrayan) salt miners |
| Sossusvlei | Wikipedia Sossusvlei / Deadvlei: star dunes >300 m, iron oxide, Tsauchab, dead camel thorn, Nama "dead end" + Afrikaans vlei |
| Baobabs | Wikipedia Avenue of the Baobabs: 20-25 Adansonia grandidieri, ~30 m, renala, temporary protection 2007, natural monument 2015 |
| Zhangjiajie | whc.unesco.org (Wulingyuan): >3,000 pillars, many >200 m, WHS 1992; China's first national forest park 1982 |
| Zhangye Danxia | Wikipedia Zhangye National Geopark: layered sandstone / siltstone, tilted by the Himalayan mountain-building; Danxia "rosy clouds" |
| Kailash | Wikipedia Mount Kailash: ~6,638 m (written "over 6,600"), four religions, Gang Rinpoche, kora 52-53 km, four rivers, no recorded ascent |
| Ha Long Bay | whc.unesco.org/en/list/672: ~1,600 islands and islets, WHS 1994, "descending dragon" legend |
| Chocolate Hills | Wikipedia Chocolate Hills: at least 1,260, >50 km2, 30-50 m, legends of the giants |
| Heaven Lake | Wikipedia Paektu Mountain / Heaven Lake: 2,744 m, lake 2,189 m, 384 m deep, eruption of 946 (ash in Japan), Cheonji / Tianchi / Changbai, Korean and Manchu origin myths |
| Bungle Bungle | exploreparks.dbca.wa.gov.au (Purnululu): ~350 Ma sandstone, banding, Livistona palms, WHS 2003; outsiders' knowledge from 1982-83 |
| Twelve Apostles | Wikipedia Twelve Apostles; Univ. Melbourne Pursuit (limestone ~14-8.6 Ma): up to ~50 m, Sow and Piglets, collapse 2005, Eastern Maar |
| Erebus | Smithsonian GVP: 3,794 m, southernmost active volcano, persistent lava lake, ice towers; Ross 1841 saw it erupting; Nimrod party first ascent 1908 |
| Great Blue Hole | Wikipedia Great Blue Hole: ~318 m, ~125 m, collapsed karst cave, stalactites on ledges, Cousteau 1971, Belize Barrier Reef Reserve System WHS 1996 |

## Doubts

* **C2C_Sol (review A AN-4, not fixable in AN)**: Sol places the wonders before `fixEarthClimate`, when all of Earth's
  water is tropical, so MAELSTROM (COAST_POLAR COAST) and TWELVE_APOSTLES (COAST) find no plot there, and GALAPAGOS /
  GREAT_BLUE_HOLE / HA_LONG_BAY can land in polar rows. The fix belongs to the map script / AY (place after
  `fixEarthClimate`). Adding COAST_TROPICAL to the two would be untrue to both places.
* **Thin even after the fix** (Duel model, quota drawn): SOSSUSVLEI (0.67), ZHANGYE_DANXIA (0.78), BUNGLE_BUNGLE (0.77),
  GRAND_CANYON (0.80), RICHAT (0.83) - the dry belt is small on a Duel map and the old desert wonders (Uluru, Sinai,
  Barringer, Devil's Table, Dead Sea) take it first. AY-1 (redraw a skipped quota slot) is the real remedy. Scripts that
  never make BADLAND / JAGGED / PERMAFROST (Totestra, PerfectMongoose, Tectonics, PlanetGenerator) still leave each of these
  a DESERT / SCRUB / ROCKY / BARREN fallback; Arboria / Donut (latitude 0) still cannot hold EREBUS or PERITO_MORENO.
* The quota-hit column rests on few draws per wonder (about 9 on Duel); read it as a rough ranking.
* **Erebus as the fourth peak** is my call; remove `bCountsAsPeak` and set 0/1/3 if three are preferred.
* MAELSTROM and GREAT_BLUE_HOLE with `bCoastalOnly` halve their candidate pools; both stay ample (39-128 on Duel).
* Softened figures where sources disagree: Bear Lodge "40 to 50 million", Iguazu "150 to 300 falls", Kailash "over
  6,600 metres", Twelve Apostles "45 to 50 metres"; the Apostles' 14-9 Ma age rests on a 2026 study.
* Kiowa story told as "one Kiowa telling" (Momaday's version ends with the Big Dipper); Purnululu etymology hedged.
* Three model briefs ask for optional animation (geyser, whirlpool, Erebus plume); each still reads as a static model.
* ENGINE_FACTS_R6 A2 still calls `bAddsFreshWater` "fresh water for neighbours" (wrong per review A AN-2) - for the
  facts author.
