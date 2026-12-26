ACCEPTED (after fixes, 2026-11-15) - 5 fixes applied by the reviewer through `_work\gen_cc.py` (numbers, one effect made local, two population gates, matching texts and hint)

# Review of batch CC (the Cloud: 7 technologies, 10 ordinary buildings incl. 3 space, 4 World Wonders, capstone)

Reviewer: r8-rev-threads-4, 2026-11-15 (lean rules of `DECISIONS_R8.md`). Read: `notes_CC.md`, the generator's table,
the generated XML, `rehome_CC.tsv`, `staging\YP\preparedness_block.md`; DLL `CvPlayer.cpp` 7540-7555 (area effects).
Generator re-run against the final plan (Climatology in the Renaissance, cost column 60: author had followed).
Tools at the end: `verify_cc.py` 0 problems; `validate_r8.py` 0 errors / 0 warnings; `names_r8.py --batch CC` 0
clashes. Scratch: `content\r8\review\_work\r8-rev-threads-4\peers_CC.txt`.

## Findings

1. FIX (applied) - `BUILDING_HZ_NANOROD_WARMING_PLANT` (ordinary, every Martian city may build one) had `iAreaHealth 3`
   and `iAreaHappiness 2`. `CvPlayer::processBuilding` adds them to the area once PER BUILDING (CvPlayer.cpp 7540,
   7554), so twenty plants on Mars would give every Martian city +60 health and +40 happiness; the live game uses area
   health on one ordinary building only. Now local `iHealth 3`, `iHappiness 2`; pedia, strategy and hint 2 say "its
   city" / "its own city's stretch of Mars, a first step towards warming the whole world".
2. FIX (applied) - capstone `BUILDING_HZ_CAPSTONE_CLOUD` paid up to +5 research in a city with all three stations
   (Rain Gauge +1, Climatological +2, Radiosonde +2) - above the +3 per city that live National Wonders and the
   corrected round-7 capstones keep to, and the Joseon network hands out the Rain Gauge Stations for free. Now +1 each
   (+3 per city); summary changed, the strategy text says only "earns more research".
3. FIX (applied, round-7 finding 2) - `BUILDING_HZ_RAIN_GAUGE_STATION` had +5 percent gold; live ordinary Earth
   buildings give at most +1 percent, and the station is handed to every city by the Joseon network's FreeBuilding.
   Now +1 gold flat (no percent). With the free copies this stays a modest network effect (+1 food, +1 gold,
   Preparedness 2 per city where metal wares are at hand).
4. FIX (applied, round-7 finding 9) - Joseon Rain Gauge Network (its FreeBuilding would switch off for every city if
   the host city dipped below 5) and Cloud-Brightening Fleet (global health +2) carried a continuous
   `iPrereqPopulation`; now the one-time `ConstructCondition` Greater ATTRIBUTE_POPULATION 4 / 11. Palatina and Mauna
   Loa keep theirs (research only).
5. NOTE - engine: capstone (Bergen Geophysical Institute, a university institute of 1917: a public body of long
   standing) has `bNeverCapture`, no ObsoleteTech, no replacement, the tradition block directly before
   `<MapCategoryTypes>`, never-obsolete count buildings; it is on Upper-Air Soundings (5th of 7) and can be built in
   any later era, as the Garden's first station requires. Preparedness: 5 sources [Rain Gauge 2, Climatological 2,
   Forecast Office 5, Planetary Climate Office 10 (Moon / Mars / Venus / Titan), capstone 10] in the prescribed block;
   two large, one with space categories.
6. NOTE - play: ordinary buildings inside their envelopes (peers file; Cloud Brightening Station +6 food +3 health at
   c107 is below live Nanotech farms; Aerogel Warming Canopy +25 food at c120 sits between the live Martian Farm 15 and
   the Sunlight Bureau 50). Two whitelist effects (Wind Rose goody hut, Atmospheric Chemistry iHealth 1).
7. NOTE - re-homes: Tower of the Winds c39 -> c36 and Climate Geoengineering c109 -> c107 are earlier (nothing to
   strand; the Tower's free Weather Vanes would arrive three columns before Weather Lore - a round-1 wonder, coordinator's
   call). Martian CFC Generator and Martian Albedo Reduction move LATER, c116 -> c120: checked by hand - the only live
   entry naming either is P2K's Terraformed Mars (Planetary Terraforming, c125, needs the CFC Generator); no Python names
   them; copies already built in old games stay. Accepted.
8. NOTE - quotations genuine and correctly attributed: Vitruvius I.6.4 (Morgan), Arthashastra II.24 (Shamasastry),
   Halley's title of 1686 (spelling modernised: the original prints "Phisical"), Revelle and Suess 1957, Richardson 1922
   preface, Crutzen 2006 abstract, Ansari et al. 2024 abstract. The arrow rule holds: neither Upper-Air Soundings nor
   Atmospheric Chemistry is said to grow out of its arrow source; the crown prince's rain (story ZG E03) and Foote
   (ZG E05) are not told.
