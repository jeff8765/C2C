# Batch IB - the civic category Urbanism (round 11 "Grandeur"): notes

Author `r11-ib`, 2026-11-28. Plan: rows `batch` = IB of `content\r11\civics\CIVICS_PLAN_R11.tsv`, the Urbanism paragraphs of
`civics\CIVICS_NOTES_R11.md`, DECISIONS_R11 6 (display name "Urbanism", Type `CIVICOPTION_HZ_CITIES`, anarchy 1).

## 1. The list (written first; every name passed through `names_r11.py --mine IB`: all free)

| order | Type | name | era | planned tech (fallback) | upkeep | one-line effect |
|---|---|---|---|---|---|---|
| 0 | CIVIC_HZ_ORGANIC_GROWTH | Organic Growth | Prehistoric | none (default) | - | nothing (the default of the new category) |
| 1 | CIVIC_HZ_TEMPLE_CITIES | Temple Cities | Ancient | TECH_HZ_CENSUS | LOW | +1 percent every yield, culture, cheaper cities |
| 2 | CIVIC_HZ_HIPPODAMIAN_PLAN | Hippodamian Plan | Classical | TECH_CITY_PLANNING | LOW | the grid: production and commerce, +1 health |
| 3 | CIVIC_HZ_CHARTERED_TOWNS | Chartered Towns | Medieval | TECH_HZ_PLANNED_TOWNS (TECH_CHARTERS) | MEDIUM | gold, yields, cheaper cities |
| 4 | CIVIC_HZ_GRAND_MANNER | Grand Manner | Renaissance | TECH_DIVINE_RIGHT | MEDIUM | avenues: culture, a cultured capital |
| 5 | CIVIC_HZ_GRAND_BOULEVARDS | Grand Boulevards | Industrial | TECH_HZ_BOULEVARD_PLANNING (TECH_MODERN_SANITATION) | HIGH | the city rebuilt: health, happiness, production |
| 6 | CIVIC_HZ_TOWN_AND_COUNTRY_PLANNING | Town and Country Planning | Atomic | TECH_HZ_NEW_TOWNS (TECH_NEW_URBANISM) | HIGH | every city planned: cheaper provinces |
| 7 | CIVIC_HZ_COMPACT_CITY | Compact City | Information | TECH_MEGACITIES | HIGH | dense and mixed: the largest cities gain |
| 8a | CIVIC_HZ_ARCOLOGICAL_PLANNING | Arcological Planning | Nanotech | TECH_HZ_ARCOLOGY_THEORY (TECH_AUTOMATED_URBANIZATION) | HIGH | Earth sidegrade: strongest yields, Skyscrapers content |
| 8b | CIVIC_HZ_HABITAT_ZONING | Habitat Zoning | Nanotech | TECH_HZ_SPACE_SETTLEMENT_DESIGN (TECH_HZ_SPIN_GRAVITY) | HIGH | orbital sidegrade: specialists pay, less anger |
| 9 | CIVIC_HZ_HABITAT_CLUSTERS | Habitat Clusters | Stellar | TECH_COLONY_ARCOLOGY | EXTREME | the top: every line at least as good as both Nanotech rungs |

Option: `CIVICOPTION_HZ_CITIES`, displayed "Urbanism", abbreviation "Urb." (Foreign Advisor title). The table is the plan
order; the generator orders the XML by the column of the technology it uses (`_work\table_IB.txt`).

## 2. Files and tools

- `Modules\Horizons\Horizons_IB_CIV4CivicOptionInfos.xml` (root `Civ4CivicOptionInfos`, VP's shape: `Type` + `Description`),
  `Modules\Horizons\Horizons_IB_CIV4CivicInfos.xml` (11 civics), `XML\GameText\Modules\Horizons\Horizons_IB_CIV4GameText.xml`
  (35 keys: option "Urbanism", `TXT_KEY_CIVICOPTION_ABBR_HZ_CITIES` "Urb.", name / pedia / strategy per civic), `art_IB.tsv`
  (11 icon rows `hz_civic_<key>`).
- `_work\gen_ib.py` (THE table), `verify_ib.py` (+ `verify_out.txt`), `compare_ib.py` (-> `compare_IB.md`), helpers `civ_ib.py`
  (live civics, summaries, AI estimate; cache `_live_civics_cache.pkl` - delete it after an install), `grid_ib.py` (new-grid
  columns), `look_ib.py` (live building lookup, cache `_live_cache.pkl`), `live_types.py` (copied from VP), `factcheck_IB.md`.

## 3. Technologies (read at generation time)

`gen_ib.py` uses the PLANNED technology when it is live or placed in `TECH_PLAN_R11.tsv` (new-grid column from
`weave\grid_after.tsv` / the plan's `x_new`), else the plan's FALLBACK, prints which, and orders the civics by that column.
Run of 2026-11-28 (plan not final): Census 33, City Planning 38, Planned Towns 59 (placed), Divine Right 64, FALLBACKS
Modern Sanitation 83 (Boulevard Planning unplaced), New Urbanism 110 (New Towns), Megacities 132, Automated Urbanization 143
(Arcology Theory), Spin Gravity 144 (Space Settlement Design), Colony Arcology 170. The draft's own prerequisites keep the
order once the four are placed (Arcology Theory needs Megacities, Space Settlement Design needs Spin Gravity, Boulevard
Planning needs Modern Sanitation, New Towns leads to Megacities); `verify_ib.py` re-checks the ladder by column on every run.
All columns >= 25 (cut-off). **Re-run `gen_ib.py` + `verify_ib.py` once `TECH_PLAN_R11.final` exists.**

## 4. Numbers - the ladder

House rule (decision 6, planner): every later rung is at least as good in EVERY effect line as every rung of an earlier
column and better in at least two; the Nanotech pair (Arcological Planning = Earth, Habitat Zoning = orbital) are
sidegrades of each other; Habitat Clusters beats both in every line. Upkeep (an AI lever: 691-5,404 gold a turn at the
player's scale against a 1.3-billion treasury) and flavours are not effect lines. `verify_ib.py` checks it line by line.

Changes against the plan's effect column (to make the ladder hold line by line or to stay inside live values):
- Chartered Towns +1 health (Hippodamian Plan before it has +1 health).
- Grand Manner's capital culture +5 is carried by every later rung (else every later rung would lose it).
- Habitat Clusters commerce yield 6 -> 5: no live civic has more than +5 commerce yield.
- Arcological Planning: the plan's `BH[ARCOLOGY:2]` names the Arcology, which arrives at Megastructure Engineering (new
  column 155), after the civic (143 fallback; Arcology Theory draft window 125-136): not alive in its era. Replaced by
  **+2 happy on the Skyscraper** (Elevators, column 83, never obsolete, Earth: the tower city in small). Habitat Clusters
  (170) keeps the Arcology +2 (alive from 155; its obsolete technology Interstellar Colonization is disabled) and adds the
  Skyscraper +2 so that it beats Arcological Planning.
- AI weights: Grand Boulevards 2 (the MEDIUM -> HIGH upkeep step made it rate below Grand Manner), Arcological Planning 2,
  Habitat Zoning 2 (other-area maintenance is invisible to the AI), Habitat Clusters 4 (EXTREME upkeep: on the Stellar model
  empire it rated just below Habitat Zoning). The validator asks for 2-10 whenever a weight is set.
- No Street (RY) building is named: their technologies are unplaced draft techs and the Types belong to another batch
  (R11-F4); live buildings keep IB independent. Candidates for the reviewer if wanted: Bastide Square on Chartered Towns,
  Grand Boulevard on Grand Boulevards, Habitat Planning Office on Habitat Zoning (each +1 happy; then the ladder rule
  needs them carried upward or exempted).

Every line against the LIVE maximum of all 301 live civics (`verify_ib.py`): nothing above it (capital culture +5 =
Theocracy's, per-specialist +1 = Democracy / Technocracy, largest-city happiness +2 = Organic Farming, anger -10 against
Phronesis -25, city-count maintenance -20 against Polystate -50, other-area -10 against The High Frontier -15). Per era the
yield / commerce lines stay far below the era's largest live line (`compare_IB.md`, last table). Unlike most live civics
the rungs carry no trade-off lines: the category is meant to be "a win".

## 5. Megacities (340 citizens, 300 specialists; 160 cities) - from `verify_out.txt`

| civic | happy in one megacity | health | specialist base commerce G / R | maintenance CM / DM / OAM | upkeep at player scale |
|---|---|---|---|---|---|
| Temple Cities - Grand Manner | 0 | +0..+1 | 0 | -5..-10 / 0 / 0 | 691-1,383 |
| Grand Boulevards - Compact City | +1..+2 | +2 | 0 | -10..-15 / 0..-10 / 0 | 2,734 |
| Arcological Planning | +3 (+2 more with a Skyscraper) | +3 | 0 | -15 / -10 / 0 | 2,734 |
| Habitat Zoning | +21 (17 of it the -5 percent anger) | +2 | 300 / 0 | -15 / -10 / -10 | 2,734 |
| Habitat Clusters | +39 (34 of it the -10 percent anger) | +3 | 300 / 300 | -20 / -10 / -10 | 5,404 |

Scale: a cislunar city carries about 1.09 unhappiness per citizen (RY notes), ~370 at 340 citizens: the top rung covers
about a tenth. Live references in the same terms: Phronesis / Eco-Friendly anger -25 percent = 85 faces; Sol Federation +8
happy; Gerontocracy +5 culture per specialist = 1,500 base; Technocracy / Gestalt Mind +1 research per specialist = 300.
A yield percent hardly reaches an orbital city (it multiplies only the base, CvCity.cpp 11128-11131, planner's note), so the
late rungs carry what scales with citizens: per-specialist commerce (CvPlayerAI.cpp 14310 values it x total population /
15), percent anger (CvCity.cpp 5732: anger percent x population / 1000; CvPlayer.cpp 8682 multiplies the XML value by 10),
largest-city happiness. Nothing adds population or food; no growth line (that is Family's lever).

## 6. AI (estimate, `civ_ib.ai_estimate`: my arithmetic on CvPlayerAI::AI_civicValue, not a game run)

Every rung rates above every earlier rung on its era's model empire, in surplus and at the cap (table in `verify_out.txt`);
the sidegrade pair is near-equal on purpose (Habitat Zoning 441, Arcological Planning 420; anarchy 1 brakes switching).
No property lines. Happiness / health / anger lines count only where cities lack them, so a large AI at its caps values the
late rungs far more (3,208 at the cap for the top). No leader favours an Urbanism civic. One "new civic" popup per
technology (CvTeam.cpp 5576-5590): shared technologies only change which civic the popup offers (cosmetic).

## 7. What an old save receives

On load every player gets Organic Growth (the first tech-less civic of the new category; `CvPlayer::read` repair,
ENGINE_FACTS_R7_CIVIC 6c): no effect and no upkeep, so the recalculation popup changes nothing. The first rung opens at
Census (column 33), beyond the player's frontier (column 24).

## 8. Doubts and open points

- Four technologies are fallbacks until the plan places them: re-run before the install.
- "Grand Boulevards" (civic) vs RY's building "Grand Boulevard", "Habitat Clusters" vs the round-3 improvement "Habitat
  Cluster": no exact clash (`names_r11.py --batch IB`: 0 clashes), but singular / plural twins may confuse in the pedia.
- Capital culture +5 on every rung from Grand Manner on is my addition (ladder); the alternative is dropping the capital
  line and +1 culture on every later rung.
- AI weights are estimates (decision 6.5: the reviewer and the AI soak decide).
- Kept from general reference, not second-sourced (factcheck_IB.md "UNCHECKED"): Fez medina, Bau archive's century, the
  locators of the Ostsiedlung, Vallingby's station and London's green belts.

## Sources

Fact check `_work\factcheck_IB.md` (helper report `content\r11\research\factfetch\fetch_048_ab559ca20f.md`; RY's
`_work\factcheck_RY.md` for Monpazier, Ringstrasse, Stevenage, Tapiola, Vallingby, SP-413, Soleri). Pages: Wikipedia
"Catalhoyuk", "Proto-cuneiform", "Lagash", "Girsu", "Hippodamus of Miletus", "Timgad", "Freiburg im Breisgau", "Bastide",
"Pope Sixtus V", "Domenico Fontana", "Palace of Versailles", "L'Enfant Plan", "Haussmann's renovation of Paris", "Eixample",
"Town and Country Planning Act 1947", "New Towns Act 1946", "Milton Keynes", "Compact city", "Rede Integrada de Transporte",
"Arcology", "Arcosanti", "Shimizu Mega-City Pyramid", "Stanford torus", "O'Neill cylinder", "Space settlement" (Kalpana One),
"The Death and Life of Great American Cities". Engine: CvCity.cpp 5698-5756 (anger), CvPlayer.cpp 8677-8685, CvPlayerAI.cpp
14296-14325 and 14440-14456; ENGINE_FACTS_R7_CIVIC (whitelist, AI terms, upkeep table).
