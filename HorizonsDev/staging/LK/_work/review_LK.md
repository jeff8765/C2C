# Review of batch LK (48 stage markers) - r15-rev-xml, 2026-12-06

## 1. Rebuild and checks

| check | before | after |
|---|---|---|
| `gen_lk.py` | 0 files written (output reproduces byte for byte) | GameText and `art_LK.tsv` rewritten; module XML unchanged |
| `validate_r15.py staging\LK` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `names_r15.py --batch LK` | 0 clashes | 0 clashes |

## 2. Against the plan

48 Types exactly `BUILDING_HZ_LV_<STAR>_S1..S4` for the 12 keys of `plan\ships_r15.tsv` (the generator stops on
any mismatch with `items_r15.tsv`); names = the plan's. Values printed from the XML (Alpha Centauri S3: culture 240,
research 160, global culture 2 research 1, happiness 1, Great Artist 1) = plan section B, cumulative. Great people
points 1 / 1 / 1 / 4 = decision 9.

## 3. Facts (pages fetched by me, Wikipedia API, revisions of 2026-08 to 2026-12; scratch copies only)

| star | finding | change |
|---|---|---|
| Lalande 21185 (decision 9) | page: "two known exoplanets and one candidate exoplanet", 8.304 ly, red dwarf | none; source comment added |
| Wolf 1061 (decision 9) | page: Dec 2015 "two definite planets ... and a very likely third"; c "near the inner edge of the star's habitable zone" (2017 re-analysis: closer to the inner edge) | "three planets reported (2015), one of them, Wolf 1061 c, near the inner edge of the temperate zone" (was "confirmed", "in the temperate zone") |
| Luyten's Star | page: "The OUTER planet, GJ 273b ... on the innermost edge of the ... habitable zone"; c is the inner one (4.7 days) | "the outer of them" (was "the inner of them" - wrong planet) |
| TRAPPIST-1 | star page: "no evidence of an atmosphere on any of the planets", b's atmosphere ruled out; planet page: b "either airless or hazy CO2" | "the first JWST measurements found no clear sign of an atmosphere on the inner ones (2023-24)" (was "still being measured", which undersold the result) |
| Alpha Centauri, Barnard's Star, Epsilon Eridani, Ross 128, Tau Ceti, Teegarden's Star, Gliese 1061, Gliese 1002 | lines agree with the pages (candidate at A = candidate; Proxima b, d confirmed, c disputed; four Barnard planets confirmed March 2025; Eps Eri b "most astronomers now regard ... as confirmed"; Ross 128 b confirmed Nov 2017; Tau Ceti "more than ten times as much dust", no unambiguous planet; Teegarden b, c 2019 + third 2024; GJ 1061 d in the conservative zone; GJ 1002 two planets 2022 in the zone) | none |
| stage text, worldship landfall | "Its people, the grandchildren of those who sailed" - the crossings are 250-440 years, ten or more generations | "born on board many generations after those who sailed" |

No discovery invented, no life, no planet named as the colony's home, no living person.

## 4. Text rules

ASCII, no percent sign, no colon in a name (generator assert + validator). Strategy texts in words.

## 5. Engine: one stage standing at a time, and a recalculation

- Never built: `iCost -1` -> `CvPlayer::canConstruct` returns false (`CvPlayer.cpp` 6813, `getProductionCost() == -1`).
- Given and taken by Python only: `CyCity::changeHasBuilding` (`CyCity.cpp` 507) -> `CvCity::changeHasBuilding`
  (`CvCity.cpp` 14295) -> `setHasBuilding`, which on a real change runs `processBuilding(+1)` / `(-1)` (14334, 14348).
- `HzVoyages._setMarker` (staged LV, lines 673-690) removes every other marker of the star from every city and gives
  the stage's marker to the capital, removing any second copy; `_keep` (826-851) repeats it every KEEP_PERIOD turns
  (capital moved / captured). So at most one marker per colony stands, in the capital; the values are totals.
- Recalculation: `CvCity::recalculateModifiers` (`CvCity.cpp` 22336-22428) re-runs `processBuilding(eType, 1)` for every
  building the city HAS, unless obsolete, an orphaned extension, or replaced. Markers have no ObsoleteTech, no
  ExtendsBuilding, no ReplacementBuildings -> each present marker is re-processed once: same totals, nothing doubled,
  nothing lost (no tag of the "+N from every X" kind; validator R15-EVERY).
- Capture: `bNeverCapture` -> not transferred (`CvPlayer.cpp` 2533-2535); the keep step re-gives it to the new capital.
- Shape beside the live Departure Hall (`HZ\staging\AX`, BUILDING_HZ_DEPARTURE_ALPHA_CENTAURI): same tag set
  (CommerceChanges, GlobalCommerceModifiers, iGlobalHappiness, GreatPeopleUnitType + rate, bNeverCapture, bNukeImmune,
  iCost -1); the markers carry all eight map categories like round 8's DV marker (they live in the capital, Earth or
  space), the hall only the two space ones. GP units UNIT_ARTIST / UNIT_SCIENTIST exist (names registry).

## 6. Art

8 briefs (`art_LK.tsv`), each a shape, material and colour; no text, flags or faces; two silhouettes per stage pair.
**Changed ids (for the painter's fix pass, decision 14): `hz_lv_seed_s1`, `hz_lv_seed_s2`, `hz_lv_seed_s3`,
`hz_lv_seed_s4`.** The briefs themselves asked for red-orange / dusk light (= an invented atmosphere), a seedling in
the open and, at S4, two unsuited figures standing on a ridge outdoors. Now: black star sky over bare ground with a
dim red sun (S1, S3), the seedling under a small glass dome indoors (S2), two figures in pressure suits (S4). The
worldship briefs stand (space or habitat interiors).

## Open

- The 8 stage buttons: Stage B must pack `hz_lv_world_s1..4`, `hz_lv_seed_s1..4` as buttons (R15_TOOLS B7).
