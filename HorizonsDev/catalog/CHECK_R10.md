# Horizons catalogue with round 10 "Strata" - checks (HorizonsDev\catalog\check_r10.py)

Result: ALL PASS

## 1. Counts (module files read from: final)

- PASS complementary types: XML 45, page 45, the game's log 45
- PASS the page lists exactly the XML's complementary types
- PASS families: page 34, the game's log 34
- PASS land-use marks: page 16, the game's log 16 (15 of them used in the XML)
- PASS 23 new + 22 existing re-tagged = 45
- PASS guide pages of GK: 7, hints 7 (notes_GK.md: 7 and 7)

## 2. The table against CONTENT_R10.tsv and LAYERS_R10.tsv

- PASS 39 rows of CONTENT_R10.tsv (layer C): yields built and with every technology, technology and its column, home, marks, edges
- PASS 22 live complementary rows of LAYERS_R10.tsv: home and marks
- PASS yields of the round's own improvements read again from the XML with lxml
  - families with more than one member: Solar Panels → Photovoltaic Park → Tandem-Cell Solar Park; Windmill → Wind Turbine; Watermill → Hydro Dam; Wooden Watchtower → Stone Watchtower → Steel Watchtower → Radar Tower; Sea Mill → Offshore Wind Farm; Tide Mill → Tidal Harness; Hedgerows → Shelterbelt; Pumpjack → Seismic Survey Station

## 3. Solar, the example tile and the measured results against the papers

- PASS rung 1 (Solar Panels): column 95, [0, 14, 12] built, [0, 16, 17] with every technology = the guide's ladder table
- PASS rung 2 (Photovoltaic Park): column 108, [0, 22, 18] built, [0, 24, 21] with every technology = the guide's ladder table
- PASS rung 3 (Tandem-Cell Solar Park): column 127, [0, 26, 20] built, [0, 30, 26] with every technology = the guide's ladder table
- PASS top rung 46 against 13 energy when it arrives, 56 against 18 at the end (guide section 3)
- PASS ratios on the page 2.0 / 3.5 / 3.1 (guide: "rung 1 is 2.0 turbines", "3.5 when it arrives", "3.1 with every technology")
- PASS example: Core Mine [0, 15, 2] + turbine + top rung = [0, 54, 37] (guide: "a 0 / 54 / 37 tile")
- PASS measure M1 figures (14771 -> 27874 production, 4600 -> 6946 commerce) = the bench's table in ENGINE_RC3_RUN.md
- PASS production gain computed on the page 88.7 % = decision 38's 88.7 %
- PASS soak: 751 stacked improvements after 300 turns, curve [0, 94, 171, 294, 422, 588, 751] (ENGINE_RC3_RUN.md F9b-2)
- PASS turn time 13.64 s against 11.14 s, +22 % (decisions 44-45)

## 4. Text keys and personal data

- PASS no text key in the round-10 data (156937 characters)
- PASS no user name, save name, city of the player's game, mail address or user path in the round-10 data
- PASS neither "jeffr" anywhere in the page nor "London" in its static text

## 5. Dry run of the page script (node dryrun.js)

- PASS OK: no undefined / NaN / [object tokens, balanced tags and no dead jumps in any view
  - tiles: all 23 round-10 improvement boxes present
  - strata: 45 improvement rows for 45, 16 marks, 8 energy layers, 10 sheet pictures, 45 links to rows; 14 filter and search tests, 0 failed
  - tiles: all 23 round-10 improvement boxes present
  - strata: 45 improvement rows for 45, 16 marks, 8 energy layers, 10 sheet pictures, 45 links to rows; 14 filter and search tests, 0 failed
  - note: Showing round 10 only: 45 complementary improvements (23 new, 22 existing ones re-tagged), the solar ladder, the land-use marks, the guide pages and hints.
  - tabs with everything shown: Overview Buildings and wonders 1720 Legacy sets 13 Trade goods 21 Tile improvements 38 Events 414 Epics 20 Atlas 46 Tapestry 141 Crescendo 175 Destinies 17 Firmament 374 Strata 45 Units 226 Promotions 101 Faith and society 26 Animals and cultures 40 Leaders 29 Projects and people 39 Sol map Guide 192 Artwork Performance Notes

## 6. Rounds 1-9

strip_r10.py (the data without round 10 against the data inside the published page, version 1 of the live artifact):
```
whole-page value set back for the comparison: textKeys 13726 -> 12855
whole-page value set back for the comparison: installed "17 November 2026" -> "16 November 2026"
the data without round 10 equals the published data in every key
round-10 sheets taken out: ['ig3', 'bt0']
```
- PASS the data without round 10 equals the published data
- PASS both dry runs without error (the published page; the new script on the data without round 10)
- PASS 216 renders compared (24 views under 9 round settings, plus the round note): all identical

## 7. Pictures, sizes, publish plan, the two variants

- PASS the 52 published picture files are byte for byte as published (sha256 of published.sha256, marked after the last publish); new: none
- PASS img/ig/3.webp: all 10 cells match their sources (largest mean difference 4.59 of 255)
- PASS img/bt/0.webp: all 31 cells match their sources (largest mean difference 0.00 of 255)
- PASS every complementary improvement has its button in img/bt/0.webp (31 distinct buttons, from the game's own art: FPK archives or loose files)
- PASS publish\call_r10.json uploads exactly the new files (0 bytes)
- PASS page variants under 16 MB: horizons-catalogue.pending.html 8,017,752 bytes, horizons-catalogue.installed.html 8,017,766 bytes
- PASS the variants differ in "strata.installed" only (pending: null; installed: "17 November 2026")
- PASS round 9 keeps its published status ("16 November 2026")

## 8. The game's own help text against the files; what the page does not word; renders

merge_dump_r10.py (help_dump_r10.tsv from bench\out\r10_dump\help_dump_more_r10.tsv, the INSTALLED game):
```
help_dump_r10.tsv: 181 rows (87 improvement, 93 build, 1 option) from bench\out\r10_dump\help_dump_more_r10.tsv
help_dump.tsv and help_dump_more.tsv: unchanged (rows of rounds 1-9 as published)
11 of these Types already had a row in the published dumps; 0 read the same, 11 read differently with round 10 in the game (kept as published there, shown as the game reads now on the Strata tab only): IMPROVEMENT_HZ_MIRROR_SWARM (help_dump_more.tsv): name 'Statite Mirror Swarm' -> 'Statite Mirror Swarm'; text 32 -> 304 characters; IMPROVEMENT_HZ_TIDE_MILL (help_dump_more.tsv): name 'Tide Mill' -> 'Tide Mill'; text 54 -> 370 characters; IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY (help_dump_more.tsv): name 'Solar Fuel Array' -> 'Solar Fuel Array'; text 65 -> 137 characters; IMPROVEMENT_HZ_GEOSTATIONARY_PLATFORM (help_dump_more.tsv): name 'Geostationary Platform' -> 'Geostationary Platform'; text 32 -> 59 characters; IMPROVEMENT_HZ_REGOLITH_BRICKWORKS (help_dump_more.tsv): name 'Regolith Brickworks' -> 'Regolith Brickworks'; text 66 -> 86 characters; IMPROVEMENT_HZ_REPLICATOR_MINE (help_dump_more.tsv): name 'Replicator Mine' -> 'Replicator Mine'; text 33 -> 51 characters; IMPROVEMENT_HZ_ICE_BOREHOLE (help_dump_more.tsv): name 'Ice-Shell Borehole' -> 'Ice-Shell Borehole'; text 33 -> 51 characters; IMPROVEMENT_HZ_DUNE_QUARRY (help_dump_more.tsv): name 'Organic Dune Quarry' -> 'Organic Dune Quarry'; text 33 -> 51 characters; IMPROVEMENT_HZ_PIONEER_CRUST (help_dump_more.tsv): name 'Pioneer Soil Crust' -> 'Pioneer Soil Crust'; text 153 -> 172 characters; IMPROVEMENT_HZ_CRATER_LAKE (help_dump_more.tsv): name 'Crater Lake' -> 'Crater Lake'; text 91 -> 116 characters; IMPROVEMENT_HZ_SALT_PANS (help_dump_more.tsv): name 'Salt Pans' -> 'Salt Pans'; text 54 -> 79 characters
build rows with an empty help text: 92 of 93 (CvBuildInfo.getHelp has nothing to add for them)
```
- PASS every one of the 45 complementary improvements shows the game's own help text (1 with a non-empty build help)
- PASS the game option's box uses the option row: "Map - Several Improvements per Tile"
**Where the game's help text and the files disagree** (build_r10.py compares pillage gold, upgrade target and time, distance to the next of its kind, tile defence, vision range and height, culture and its range, health, land use carried and refused, the complementary line, pollution per turn, river / flatland / peak / fresh-water / irrigation / bombard rules; r10_game_vs_files.txt):
```
Tide Mill (IMPROVEMENT_HZ_TIDE_MILL): upgrade time - the game says 21 turns, the files 20 turns (iUpgradeTime)
Hedgerows (IMPROVEMENT_HZ_HEDGEROWS): upgrade time - the game says 26 turns, the files 25 turns (iUpgradeTime)
Sea Mill (IMPROVEMENT_SEA_MILL): upgrade time - the game says 21 turns, the files 20 turns (iUpgradeTime)
Solar Panels (IMPROVEMENT_SOLAR_PANELS): upgrade time - the game says 21 turns, the files 20 turns (iUpgradeTime)
Photovoltaic Park (IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK): upgrade time - the game says 31 turns, the files 30 turns (iUpgradeTime)
```
- upgrade times, files -> game: Wooden Watchtower 5 -> 5; Stone Watchtower 10 -> 10; Watermill 15 -> 15; Tide Mill 20 -> 21; Hedgerows 25 -> 26; Windmill 15 -> 15; Steel Watchtower 15 -> 15; Sea Mill 20 -> 21; Solar Panels 20 -> 21; Seismic Survey Station 5 -> 5; Photovoltaic Park 30 -> 31
- FITS: every upgrade time the game prints is the files' iUpgradeTime x 1.05, rounded down (11 improvements, 5 of them visibly different). The game ran at GAMESPEED_NORMAL (bench\out\r10_dump\bench.log), so the factor is not the game speed of the page's "(at Normal speed)" wording; the page now shows the game's figure and leaves the files' out.
r10_findings.txt (names and tags):
```
the game names IMPROVEMENT_MODERN_WINDMILL "Wind Turbine"; the text lookup of the files gave "Modern Windmill" (the page uses the game's name)
```
- Not in the game's text and so still worded from the files on the page: the yields (built and with every technology), terrains and features, route yields, the odds of finding resources, connected resources, builders and build work, the pillage target, the home on the tile, the model. No plot hover text was dumped (the DLL gives Python no call for it).
Rendered with `render_r10.py` (headless Edge) on 2026-11-17 and looked at: `render\strata_desktop.png` (1280 wide, light),
`render\strata_desktop_dark.png` (1280, dark theme), `render\strata_phone.png` (390 wide, light), `render\strata_tiles_phone.png`.
- Desktop: header with the round-10 switch and status line, six number tiles, the tile diagram beside the rules, ten game
  frames in two rows of five, the 45-row table (7 columns, no sideways scroll at 1280), solar table, marks table,
  measured tiles, pillage / option / engine, known gaps, the remove command. Fixed after the first look: the table had
  9 columns and was cut at the right (yields and marks merged into two columns); "complementarys"; ratios now with one
  decimal; the first cells of the stacked rows on a phone were pushed right by an empty label (now unlabeled cells);
  the marks table's first column was right-aligned.
- Dark theme: every colour follows the page's tokens (diagram, chips, table, captions readable).
- Phone (390): no sideways scroll; chips wrap; the diagram shrinks to the column; each table row stacks as label / value
  pairs with the improvement's button and name heading it; game frames one per row.
- Not looked at: hover and lightbox behaviour (a click on a game frame opens the shared lightbox, as on the other tabs).
- Second pass (17:xx, with the game's help text): the status line reads "Round 10 installed 17 November 2026 ... round 10
  included"; the tab's note says the game's text is under More; the Tiles view's 23 round-10 boxes show "In the game" with
  the game's lines (the resources a survey or reef can find are named, the Rectenna's Beamed Power line in the game's
  warning colour), then the numbers of the files. Desktop and phone looked at again; no layout change from the first pass.
