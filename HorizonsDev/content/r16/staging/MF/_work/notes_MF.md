# Batch MF (round 16 "Sunward") - fields and mass: notes (r16-xml, 2026-12-07)

Generator `_work\gen_mf.py` (ONE table; never hand-edit the XML). Read-only helpers: `live_mf.py` (live features on the
quarry terrains, loss-prone unit tags, the Coordinator / capstone entries), `fetch_mf.py` (sources into `_work\web`).

## The list (Types are the plan's, `plan\items_r16.tsv`; all names free in `tools\names_existing_r16.tsv`)

| Type | name | kind | gate | effect |
|---|---|---|---|---|
| `UNIT_HZ_SW_COLLECTOR_COHORT` | Collector Cohort | work unit, consumed | Swarm Orchestration; Cislunar or Deep Space Docking Bay (Or) + `BUILDING_HZ_SW_FEEDSTOCK` (And) | lays one field (build bKill 1); 6,000 hammers, 24 moves, work 2,000 |
| `BUILD_HZ_SW_LAY_FIELD` | Lay a Collector Field | build | Swarm Orchestration; plot holds `FEATURE_HZ_SW_BERTH`; not in another team's land | places `FEATURE_HZ_SW_FILMS_NEW`; iTime 1000, no gold, unit used up |
| `BUILD_HZ_SW_OPEN_QUARRY` | Open a Mass Quarry | build | Mercury Disassembly; Mercury / Asteroid Surface; not on CUT_A/B/C or Caloris (their bNoImprovement); not in another team's land | places `FEATURE_HZ_SW_CUT_A`; iTime 4000, 1,000 gold, unit kept |
| `IMPROVEMENT_HZ_SW_FIELD_SITE` | Collector Field Site | placeholder (never on the map) | FeatureMakesValid BERTH only | decides where the field build is legal |
| `IMPROVEMENT_HZ_SW_QUARRY_SITE` | Mass Quarry Site | placeholder (never on the map) | TerrainMakesValid Mercury, Asteroid Surface | decides where the quarry build is legal |
| `FEATURE_HZ_SW_BERTH` | Collector Berth | feature, set by Python | Inner Solar System | marks a place; bNoImprovement (only the field site lists it) |
| `FEATURE_HZ_SW_FILMS_NEW` | Collector Field (unfurling) | feature, placed by the build | Inner Solar System | a field; bNoCity, bNoImprovement |
| `FEATURE_HZ_SW_FILMS_A/B/C` | Collector Field (glitter / arcs / bands) | features, set by Python | Inner Solar System | stage looks, 8 bearings each |
| `FEATURE_HZ_SW_VEIL_A/B` | Swarm Veil / Swarm Veil (closed) | features, set by Python | Sun | bImpassable; 3 pattern varieties |
| `FEATURE_HZ_SW_CUT_A/B/C` | Mass Quarry / Deep Quarry / Hollowed Crust | features (A by the build, B C by Python) | Mercury, Asteroid Surface | quarry stages, 2 varieties |
| `UNIT_HZ_SWARM_RIGGER`, `UNIT_HZ_ORBITAL_ASSEMBLY_SWARM`, `UNIT_HZ_BELT_PROSPECTOR` | (live) | sparse merge entries (zDepend) | - | + `BUILD_HZ_SW_OPEN_QUARRY` |
| `CONCEPT_HZ_SW_SWARM` | The Swarm around the Sun | Civilopedia concept + 6 hints | - | the whole system in one page |

## Decisions and deviations (where the plan left a tag open; each with the reason)

1. **Feature movement** `iMovement 0`: in this engine a feature's cost is ADDED to the terrain's (SRC CvPlot.cpp 5306-5310,
   `iRegularCost = terrain + feature`), so 0 = "the terrain's own" as the plan asks; a unit crossing the ring does not slow.
2. **No `MapCategoryTypes` on the placeholders or the features.** The engine reads them (CvImprovementInfo.cpp 768, used in
   CvPlot::canHaveImprovement; CvInfos.cpp 13568 for features), but no live improvement or feature uses the tag
   (`grep` over Assets: none), and it would add nothing: the field site is valid only by the berth (set by Python on
   Inner Solar System plots only), the quarry site only by its two terrains (both carry SOLAR_SYSTEM + JOVIAN). PRIMER
   4.0: only tags live content uses.
3. **The Cohort's own unit art define** `ART_DEF_UNIT_HZ_SW_COLLECTOR_COHORT` = a copy of `ART_DEF_UNIT_HZ_SWARM_RIGGER`
   (same NIF / KFM / shader / sounds, fScale 0.4) with its OWN button `hz_sw_collector_cohort` (decision 12.2, FIXLIST X1;
   switch `OWN_UNIT_ART` in gen_mf.py); the button of a unit is its mesh group 0's early define (PRIMER 4.4).
4. **Cohort `iAdvancedStartCost -1`** (Rigger: 100): an advanced-start Cohort would bypass the mass gate.
5. **Builds share their feature's button** (round 12 KS pattern): MF asks for 5 buttons (unit, berth, field, veil, quarry);
   `BATCHES_R16.tsv` allows 6.
6. **Feature pedias are shared** by the looks of one thing: FILMS_NEW/A/B/C -> `TXT_KEY_FEATURE_HZ_SW_FILMS_PEDIA`, VEIL_A/B
   -> `TXT_KEY_FEATURE_HZ_SW_VEIL_PEDIA`, CUT_A/B/C -> `TXT_KEY_FEATURE_HZ_SW_CUT_PEDIA` (one text per thing, not ten).
7. **Placeholders**: shape of the live `IMPROVEMENT_HZ_THAW_WORKS` (Horizons_KS) but with NO PrereqTech (the plan; the build
   carries the technology), live art define `ART_DEF_IMPROVEMENT_TERRAFORM_GRASS`, live pedia key
   `TXT_KEY_IMPROVEMENT_LAND_WORKED_PEDIA` (as KS).
8. **iPopDestroys 0** on BERTH and CUT_* (a city founded there clears the feature: CvCity.cpp 324-329); FILMS have bNoCity
   (CvPlayer.cpp 6359); VEIL none (no city stands on the Sun). iDisappearance / iGrowth not written (default 0; the
   round-6 validator refuses the tags on features - KS note).
9. **Features on the quarry terrains** (`live_mf.py features`): only `FEATURE_PLATY_HZ_NW_CALORIS` (Mercury; bNoImprovement 1,
   so the placeholder is refused there anyway). DEVIATION from the plan's TECH_DUMMY FeatureStructs: the round validator
   calls TECH_DUMMY dead content (3 errors), so CUT_A, CUT_B, CUT_C carry bNoImprovement 1 instead; the quarry site lists
   none of them in FeatureMakesValid, so the build is refused on any quarry and on Caloris (CvPlot.cpp 3693) - same
   effect, and it also closes the build on CUT_A (the help says "not where a quarry already is"). Side effect: no other
   improvement can stand on a quarry. No other live
   feature lists Mercury or Asteroid Surface. (FEATURE_ASTEROIDS lists Inner Solar System: the berth is never seeded on a
   plot with a feature.)
10. **Merge entries** (`live_mf.py units`): each of the three units has exactly one loss-prone tag, FormationType =
    FORMATION_TYPE_DEFAULT, restated; none has CivilizationNames, ExtraHoverText or combat modifiers. No other file
    patches them.
11. **Numbers in texts come from `plan\constants_r16.tsv`** at generation time (MASS_PER_FIELD, QUARRY_RATE, QUARRY_TURNS,
    STAGE_PCT, STAGE_MULT, KEYSTONE_FLOOR, AI shares, beam units): when the bench retunes a constant, re-run gen_mf.py.
12. **Model folder**: `models_r16.tsv` names the files but not the folder (MODEL_BRIEF: `Art\Terrain\Horizons\<folder>\`).
    The generator uses the folder in which `r16-look` staged `hz_sw_berth.nif`, else `hz_sw`. r16-look's line in
    `R16\INTERFACE_CHANGES_R16.md` fixes `hz_sw` (all 38 files there, names unchanged); no line from this batch needed.

## Sources (fetched 2026-12-07 by fetch_mf.py into `_work\web`; facts used in texts)

| fact | source |
|---|---|
| Dyson 1960, Science 131, 1667-1668, "Search for Artificial Stellar Sources of Infrared Radiation"; a loose swarm of objects on independent orbits; starlight turned into infrared, so a search for infrared sources | Crossref 10.1126/science.131.3414.1667; en.wikipedia Dyson sphere |
| infrared candidates, dust as an ordinary explanation | en.wikipedia Dyson sphere ("dust-obscured galaxies") |
| Mercury as the swarm's source; 70 percent metal, 30 silicate; films of order 0.001 mm on rigid struts; collectors power faster mining (feedback loop); mass drivers | the 2013 paper itself, Acta Astronautica 89, 1-13 (Crossref 10.1016/j.actaastro.2013.04.002; text from the web.archive.org copy of the authors' PDF, `web\eternity_in_six_hours.txt`) - cited by journal, authors living |
| mass driver proposed by O'Neill 1974; first prototype 1976 (MIT, with Henry Kolm); ore launched from the Moon; O'Neill 1927-1992 | en.wikipedia Gerard K. O'Neill, Mass driver |
| statite: Forward's term; US patent 5,183,225, granted 2 February 1993; held by light pressure, not in orbit; Forward 1932-2002 | patents.google.com US5183225A; en.wikipedia Statite, Robert L. Forward |
| IKAROS launched 20 May 2010, first solar sail demonstrated in interplanetary space, passed Venus 8 December 2010 | en.wikipedia IKAROS |
| geostationary slots limited, allocated through the International Telecommunication Union | en.wikipedia Geostationary orbit |
| Kardashev 1964, Type II uses a star's energy; Kardashev 1932-2019 | en.wikipedia Kardashev scale, Nikolai Kardashev |
| Caloris Basin about 1,550 km | en.wikipedia Caloris Planitia |
| Not used (could not confirm in a fetched page): Dyson's "10 micron" figure - the veil text says "infrared" only |  |

## Status (2026-12-07, after the fix list)

- X1 DONE: the Cohort's own art define + button (`art_MF.tsv`: 5 buttons). Validator MF `ERRORS: 0  WARNINGS: 7` after
  the tools agent's T1 / T2 (the veil errors are gone); the 7 warnings are part B's whole-game layer pairs, not MF's.
  `names_r16.py --batch MF`: 0 clashes. Unit merge entries match R16_TOOLS section C (Type + new BuildType + FormationType).

## Status (2026-12-07, first hand-back; superseded where the block above says otherwise)


- Staged by `gen_mf.py`: 8 module files (unit, builds, improvements, features, feature art defines with 38 varieties
  pointing at `Art/Terrain/Horizons/hz_sw/`, concept, hints, zDepend unit merges), 1 GameText file (31 keys),
  `art_MF.tsv` (4 buttons). 16 names claimed for MF; `names_r16.py --batch MF`: 0 clashes. `gen_mf --check`: 0 problems.
- `validate_r16.py staging\MF`: `ERRORS: 4  WARNINGS: 10` (log `_workalidate_last.txt`). The 4 errors are on the two
  Sun veils and are, as far as I can read the source, validator gaps, not faults:
  * `tag path <bImpassable> is not used by any live FeatureInfo (uses: 1)`: one live use (core FEATURE_ICE) is under the
    base's MINCOUNT; the engine reads it (CvInfos.cpp 13540) and CvPlot::isImpassable takes the FEATURE's value instead
    of the terrain's when a feature stands on the plot (CvPlot.cpp 6480). Without it a veil would OPEN the Sun.
  * `TERRAIN_SUN is impassable terrain: a feature without bImpassable would open the plot`: the round-6 natural-wonder
    rule fires on the terrain alone, even though the veils carry bImpassable 1; R16-FEAT does not drop it because the
    message names no wonder. Fix for the tools agent: add bImpassable to ENGINE_OK['FeatureInfo'] and drop this line
    under R16-FEAT when the feature has bImpassable 1.
  Warnings: 7 are part B's whole-game layer pairs (not MF's), 2 the "Earth wonder yield 2-5" line on the veils (plan:
  no yields), 1 R11-FIX for ST's `BUILDING_HZ_SW_FEEDSTOCK` (until ST stages it).
- Fixed on the way: YieldChanges stated (0 0 0) on every feature (normalizeRemoveBadFeatures rule, as KS); TECH_DUMMY
  replaced (item 9); the Cohort's own art define dropped (item 3; R16-KIND).
