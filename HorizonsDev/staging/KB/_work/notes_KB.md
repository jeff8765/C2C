# Batch KB - great works of the land (round 12 "Worldwright", Act I) - author r12-kb, 2026-12-01

Staged files only; nothing under `Assets` touched, the game not started. Generator `_work\gen_kb.py` (ONE data block;
`--check` writes nothing). Model: `staging\PA` (round 11) for the wonders, round 8's marker pattern
(`content\r8\ENGINE_FACTS_R8_ENDGAME.md` 8b, `staging\DF`) for the markers.

## 1. What was made

| file | content |
|---|---|
| `Modules\Horizons\Horizons_KB_CIV4BuildingInfos.xml` | 24 World Wonders, 6 National Wonders, 17 hidden markers (47 entries) |
| `XML\GameText\Modules\Horizons\Horizons_KB_CIV4GameText.xml` | 188 keys: name, `_PEDIA`, `_STRATEGY`, `_HELP` of every entry |
| `art_KB.tsv` (= `_work\art_KB.tsv`) | 30 icons + 30 splashes (720 x 480), 17 marker icons, each its own picture (emblem per counter + pips / gold ring and diamonds; art review, decision 17; painter `art\icons_r12_kb4.py`, ids checked by `--check`) |
| `_work\table_KB.tsv` | the final table: Type, technology, column, cost column, era, iCost, plan iCost, gates, model value, ratio, effect |
| `_work\markers_for_KP.tsv` | per marker: Type, scope, counter, threshold, play-term name, counting rule, feeds with counts (all 40 feed Types verified live), wonders that need it |
| `_work\model_flags_KB.tsv` | the 10 flagged wonders: lot, shape and colours, photograph / plan source |
| `_work\factcheck_KB.md` | every claim of the 30 texts against a page I fetched (`_work\sources\`, `fetch_kb.py`) |
| `_work\dupcheck_kb.txt` | the duplicate search (`wwsearch_kb.py subjects`): live names AND pedia texts of 7,760 buildings + 39,855 short texts |

Technologies, columns, costs (house rule at the cost column of `content\r12\TECH_PLAN_R12.tsv` / `content\r7\
cost_columns.tsv`) and model values are printed by `python gen_kb.py --check` and stand in `table_KB.tsv`. Every item
is at column 27 or later (Canal Inspectorate at Writing, 29, is the earliest; checked by the generator).

## 2. Engine facts read for this batch (source `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14\Sources`)

**A marker is safe when Python grants it.** `iCost -1`: `CvPlayer::canConstruct` refuses it (CvPlayer.cpp 6812), the
city AI never values it (CvCityAI.cpp 12002, cost <= 0), a spy cannot destroy it (`canSpyDestroyBuilding`,
CvPlayer.cpp 24596, needs cost > 0); `bNeverCapture 1`: dropped when the city changes hands by conquest or trade
(`acquireCity`, CvPlayer.cpp 2534) - the new owner's counters decide again; `bNukeImmune 1` (CvPlot.cpp 1585);
`iAsset 0`; no yield, commerce, upkeep or gate. No PrereqTech, ObsoleteTech, ReplacementBuildings or
ObsoletesToBuilding on any marker, and nothing names a marker as a replacement (checked by `--check`).

**The prerequisite rule.** `CvCity::canConstructInternal` (CvCity.cpp 2902-2916 for PrereqInCityBuildings, 2932-2953
for PrereqOrBuildings) waives a prerequisite that is OBSOLETE for the team and otherwise wants it ACTIVE
(`isActiveBuilding` = has it and not disabled, 14283). The markers can never become obsolete, replaced or disabled
(no tech, no replacement, no continuous gate), so the waiver trap of PRIMER 4.1 cannot fire: a wonder is buildable
exactly while its markers stand. Thresholds are CUMULATIVE (a city with 6 reclaimed plots holds RC3 and RC6), so the
wonders ask for the lowest marker they need.

**What the player sees of a hidden prerequisite - the game DOES name it.** `CvGameTextMgr::setBuildingHelp`
(CvGameTextMgr.cpp 23723-23730) prints `TXT_KEY_REQUIRES_LINK` = "Requires <Description>" as a Pedia link for each
missing PrereqInCityBuildings entry, also with no city (the Pedia); 24000-24029 prints "Requires A or B" for
PrereqOrBuildings. Round 8 never had a building that requires a marker (scan of every staged batch: 0 of 148
markers is a prerequisite), only the rule "put the real rule in the marker's name / Help or the pedia"
(ENGINE_FACTS_R8_ENDGAME 1f). **Fix used here (no engine or Python change):** each marker's Description IS the
requirement in play terms - "3 channel segments in this city's radius", "12 channel segments in your empire" - so the
engine's own line reads "Requires 3 channel segments in this city's radius"; each wonder's `_HELP` says the same with
the work that makes it and the live wonders that count ("Requires 3 reclaimed plots in this city's radius (Empolder
or Land Fill; works of the sea already in the city, such as the Afsluitdijk, count as several)"). In the Pedia the
requirement therefore shows twice (engine line + Help) - accepted. The link opens the marker's Pedia page, which
explains the count (60-110 words, generated).

**Where else a marker shows.** City screen: `CvMainInterface.py` 322-323 files every building with cost < 1 into the
third building list ("special": cultures, palace, round 8's markers) and shows it by name when the city has it
(3065-3117) - the play-term names read well there. Pedia lists: shown like round 8's 148 markers; `bGraphicalOnly 1`
would hide them (read for every info by `CvInfoBase::read`, CvInfos.cpp 174, through `CvBuildingInfo::read` 2010 ->
`CvHotkeyInfo::read` 291; filtered by `Screens\Pedia\Pedia.py` 961) but no live BuildingInfo uses the tag and the
validator refuses it, so it is OFF (`HIDE_IN_PEDIA` in the generator). **Decision wanted (coordinator):** keep them in
the Pedia (round 8 consistency, my recommendation: the page explains the count) or switch on with an ENGINE_OK line in
the validator.

**Build list.** CvCity.cpp 2893-2899: a building with no `TechTypes` and no `ObsoleteTech` checks its in-city
prerequisites even in the "visible" test, and the build list's basic filter calls `canConstruct(..., bTestVisible)`
(CvBuildingFilters.cpp 54-60, filter 300). So the 27 AND-gated wonders appear in a city's list only once the city
holds the markers; the 3 OR-gated ones (Dike of Nezahualcoyotl, Thames Barrier, MOSE) are listed greyed with the
"Requires ... or ..." line (CvCity.cpp 2920: the OR list is tested only outside the visibility test). Both are ordinary C2C behaviour.

**Python call.** The brief's `setNumRealBuilding` does not exist in this engine: the binding is
`CyCity.changeHasBuilding(iBuilding, bNewValue)` (CvPythonCityLoader.cpp 340 -> CvCity::changeHasBuilding 14295, the
AX-proven round-8 route); `CyCity.hasBuilding` reads it. KP's `HzWorldwright.py` (692) already uses it.

## 3. Costs and the round-balance check

Costs follow the house rule at the technology's cost column. Seven differ from `plan\wonders.tsv` because `r12-kt`
placed the technologies in other columns than the plan (`plan\tech_types_KT.tsv`, `TECH_PLAN_R12.tsv`):

| item | technology: plan column / cost col -> KT | plan iCost -> iCost | era change |
|---|---|---|---|
| Naviglio Grande | Flash Locks 54 / 47 -> 59 / 49 | 2136 -> 2280 | - |
| Beemster Polder | Windmill Drainage 65 / 53 -> 60 / 49 | 2640 -> 2280 | Renaissance -> Medieval |
| Aswan High Dam | Soil Mechanics 98 / 73 -> 101 / 76 | 5940 -> 6780 | - |
| Hydraulics Laboratory (NW) | Soil Mechanics, as above | 1980 -> 2260 | - |
| Grand Coulee Dam | River Basin Planning 102 / 76 -> 103 / 77 | 6780 -> 7080 | - |
| River Basin Authority (NW) | River Basin Planning, as above | 2260 -> 2360 | - |
| The Sand Motor | Building with Nature 126 / 90 -> 117 / 85 | 12630 -> 10110 | Information -> Atomic |

Perennial Irrigation moved 91 -> 95 with the same cost column (70). All 24 World Wonders lie at 1.00-1.34 x the core
era median per 1,000 hammers by `tools\wonder_rebalance.py`'s model (`value()`, imported read-only); the 14 with a
"high" marker aim at the plan's 1.25 and reach 1.05-1.34. `wonder_rebalance.py` raises only wonders below 0.97 x the
median: **it would change none of the 24** (no edit after a later `apply`). National Wonders aim at 2 x the median
(plan); the model reads Tribunal of Waters 3.1, Canal Commission 3.2, River Basin Authority 2.8 because each names a
building AND its successor in `GlobalBuildingExtraCommerces` (Irrigation Canals / Canal Basin -> River Administration;
Hydro Plant -> Renewable Megacomplex), two that never stand together in one city; counting one of each pair gives
1.97, 1.94 and 2.05.

## 4. Deviations

- **Costs and eras** of seven items (section 3): the plan's numbers follow the plan's columns; KT's columns win.
- **Effects in the plan's tags, sized to the model** (plan C: "the author sizes them"). Added beyond the plan's tag
  list, where the plan's tags alone would have needed outsized numbers: a Great People line on Westfriese Omringdijk,
  Gezira, Aswan High Dam, Grand Coulee, All-American Canal, Flevoland, Sand Motor, Chek Lap Kok, Rhine-Main-Danube,
  Canal Inspectorate, Water Board; gold on the Rhine-Main-Danube Canal; production on the Westfriese Marsh line.
- **Hohokam / All-American "+1 more with a river":** `RiverPlotYieldChanges` raises every river plot of the city, not
  only desert ones (no XML tag joins terrain and river).
- **Marib Dam:** Lake Shore +2 food, Lake +1 (not +2 on both: the model counts four plots per terrain).
- **Global bonuses also name the successor building** (Tribunal of Waters, Canal Commission, River Basin Authority)
  so that the bonus survives the live replacement chains; Canal Commission +1 (not +2) gold per Canal Basin, River
  Basin Authority +2 (not +3) per Hydro Plant (section 3).
- **Thames Barrier:** the plan's "coast or river" gate is not in the XML (no OR between `bWater` and `bRiver`); its
  marker (3 reclaimed plots or 6 channel segments) already ties it to water. The optional event immunity is not done
  (DECISIONS_R12 11.4).
- **Wonders carry `<Help>`** (round 11's wonders have none): the brief wants the requirement in play terms.
- **Markers in all eight map categories** (round 8's list) while the wonders are Earth-only: a Python grant never
  meets a category refusal, and an empire marker in a space city is harmless.
- **Texts follow the fetched sources, not the plan's lines** where they differ (factcheck: Bedford Level, Manchester,
  Chek Lap Kok, Zhengguo, Canal Inspectorate, Tribunal of Waters, Canal Commission and others).

## 5. What other batches must provide

- **KP (`HzWorldwright.py`):** grant / withdraw every marker with `CyCity.changeHasBuilding` exactly as
  `markers_for_KP.tsv` says: city markers by the count in the city's radius (+ that city's feeds), cumulative (all
  thresholds at or below the count); empire markers in EVERY city of the player while the empire total holds (and in
  a newly founded or captured city at once - `bNeverCapture` strips them on capture); recount after capture, after a
  work is lost, on load. The Types are the plan's (KP's `HzWorldwrightData.py` 22-38 already has them).
- **KT:** the 15 round-12 technologies used here exist in `tech_types_KT.tsv` (all found). **KA:** the works Dig
  Channel, Flood Reservoir, Barge / Ship Canal, Empolder, Land Fill, Cut and Fill (the names the help texts use).
- **Art:** 60 wonder pictures + 17 marker icons (`art_KB.tsv`, no alias rows since the art review)
- **Act II:** the 10 models of `model_flags_KB.tsv`.

## 6. Validator (`tools\validate_r12.py staging\KB`): ERRORS 4, WARNINGS 18 - not cleared, and why

- 4 ERRORS "iCost cannot be checked: TECH_HZ_ARTIFICIAL_HARBORS / FRONTIER_SETTLEMENT / NEW_TOWNS / SUPPLY_CHAINS has
  no row in content/r7/cost_columns.tsv": a tool gap - these are round-11 pack technologies whose cost column stands
  in `TECH_PLAN_R12.tsv` (40 / 49 / 85 / 98); the costs are the house rule there (1680 / 2280 / 10110 / 17910). For
  the tools agent (`build_cost_columns.py` or the validator should read the round-11/12 plans).
- 17 WARN "no PrereqTech" on the markers: by design (round 8 pattern, never built).
- 1 WARN R11-WORDS on the levelled-hills marker's Pedia (70 words; the PRIMER's 90-160 is for buildings; the author
  brief asks 60-120).
- `names_r12.py --batch KB`: 0 clashes (no-duplicates list included). `gen_kb.py --check`: ERRORS 0, 1 WARNING (MOSE
  pedia 121 words: inside the KB brief's 80-140, one over the general 120).

## 7. No-duplicates check

`research\earthworks_buildings.tsv` (146 rows) holds none of the 30 names (`names_r12.py`). The fresh search of live
names and pedia texts (`_work\dupcheck_kb.txt`) found no live building of any of the 30 subjects. Related live items,
kept apart on purpose: the ordinary Storm Surge Barrier (Coastal Engineering) mentions the Thames Barrier in its
pedia (a generic building, not the wonder); the Afsluitdijk's pedia mentions the Flevoland polders (the dam, not the
polders: Flevoland counts the Afsluitdijk as a reclamation feed); the Aswan Low Dam is a separate live wonder (a feed
of the High Dam's marker); Dujiangyan and the Lingqu Canal are the two other Qin works (feeds).

## 8. UNVERIFIED (game tests that would settle them)

- How the "Requires <marker name>" line, the wonder Help and the marker's Pedia page look (Pedia and city hover,
  bench picture run); that the markers sit in the city screen's special list as read from CvMainInterface.py.
- That AND-gated wonders appear in the build list on the turn after KP grants the marker (code reading + PRIMER 8.2
  stale can-construct cache).
- `TerrainYieldChanges` in the schema's slot (the singular `TerrainYieldChange`, C2C_CIV4BuildingsSchema.xml 932):
  live files put the list elsewhere and load, so the loader reads it by name; untested in this slot. One test load
  with `xml.log` would settle it.
- The AI: it values the wonders like any other once a marker stands; whether AIs ever reach the empire thresholds
  (plan "numbers I am least sure of" 2).
