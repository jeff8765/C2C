# Review of batch WM (round 11) - reviewer r11-rev-m1, 2026-11-28

Rulings: DECISIONS_R11 16 (WM accepted; LG places the resources on the running map; the validator gets WM the
exemption round 9 gave BR). `TECH_PLAN_R11.final` did not exist. Changes only through `_work\wm_table.py` (texts)
and `_work\gen_wm.py` (prospect estimate), both marked or listed here; XML regenerated.

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| `validate_r11.py staging\WM` | `ERRORS: 76  WARNINGS: 7` (author's `validate_last.txt`: all "manufactured bonuses must not have any" - the missing WM exemption) | first run during the review: 77 (the same 76 + a passing `TOOL FAULT ... NameError: global_techs` while the tools engineer edited); second run, exemption in: **7 x R11-FONT** (cells -75 ... -69 hold live glyphs, see 2); after moving the glyphs: **`ERRORS: 0  WARNINGS: 7`** (the 7 C2 warnings of round 10's own complementaries). |
| `names_r11.py --batch WM` | 0 clashes | 0 clashes |
| `_work\verify_wm.py` | `ERRORS 0, WARNINGS 0` | `ERRORS 0, WARNINGS 0` (after two text extensions, see 3) |

## 2. Crash and load checks (my own script, `scratchpad\wm_check.py`, read-only)

- Every one of the 14 bonuses names its OWN art define `ART_DEF_BONUS_HZ_<KEY>`, each define used by exactly one
  bonus; none is missing (a bonus without a define crashes at start).
- Each define's model tags (NIF, KFM, SHADERNIF, fScale) equal the named live donor's (each donor defined once,
  each used by a live placed bonus: PRIME_TIMBER, OIL, SPICES, PISTACHIO, FLAX, MUREX, FISH, FIG, HZ_CORK_OAK, CLAM,
  POULTRY, PRICKLY_PEAR, COCONUT, TITANIUM_ORE). Every NIF / KFM / SHADERNIF path was looked up in a fresh catalogue
  of the mod's FPKs + loose art + the base game's FPKs / loose art (the `tools\build_artcat.py` method, rebuilt in
  memory, nothing written): all 14 NIFs, 7 KFMs and the Fish SHADERNIF resolve. No missing model.
- **Glyph cells MOVED: -75 ... -62 -> -68 ... -55.** The indexes were unique and unused by any bonus define (live or
  staged; the only negative indexes in use are BR's -100 ... -87), but the tools engineer's new rule R11-FONT reads
  the ORIGINAL font textures and finds a live glyph in row 14 columns 0-6 (-75 ... -69) - painting WM's glyphs there
  would have replaced it. PRIMER 4.10 (and decision 16, which repeats it) was wrong for those seven cells. The empty
  cells of row 14 are -68 ... -51; WM now takes -68 ... -55 in table order (`wm_table.FIRST_GLYPH`, the batch's own
  `verify_wm` V2 changed to match), consecutive and unique; `glyphs_WM.tsv` and the art defines follow. Row 14 (code
  8900 + i) is not a corporation cell (JC's TGA 31-39 = codes 8712-8728, rows 9-10) nor a religion or property cell.
  **Follow-up for the art lead / painter (not my file):** `art\icons_r11_wm.py` hard-codes the old indexes in its
  `GLYPHS` table (-75 for Cedar ... -62 for Monazite): it must take -68 ... -55 (or read `glyphs_WM.tsv`) before the
  glyphs are painted. Painting the cells is the install path's step (decision 16).

## 3. Facts - the helper report `factfetch\fetch_040_ade01bdb65.md` and the author's raw checks

WRONG in the report, each now right in the text: Guatemala is NOT the largest grower (2022: India 41,000 t,
Indonesia 40,565 t, Guatemala 36,407 t) - "nearly as much as India and Indonesia, the two largest producers"; shea
first fruit at 10-15 years (not later); Saouga by the 14th century (not AD 100), no Ibn Battuta, Mungo Park only as
the namesake of subsp. parkii; Palermo Stone: forty ships with timber and boats of cedar (not "laden with cedar");
"the hardest natural wax" -> "one of the hardest". Found by me, also wrong: cowries "paid for goods in China for some
three thousand years" (the page: used in China more than three thousand years AGO) -> fixed.

Corrected or removed because no fetched page carried them (the author's own "not checked" list and the report):
- Cardamom: "Cardamom Hills" and "Arab coffee / Scandinavian bread" removed; now "the monsoon forests of the Malabar
  Coast of India; the plant is native to the Indian subcontinent and Indonesia" (both on the Cardamom page).
- Shea: "much of the trade is in the hands of women" removed. Shea Butter Press: the step-by-step process
  (cracking, pounding, kneading, boiling) and "groups of women who own the tools" (flagged by the author) replaced
  by the page's "dried, roasted and pressed"; "harmattan / soothes babies" trimmed.
- Alfalfa: "from the uplands of Iran and Central Asia" removed (the Median-grass sentence carries the origin).
- Cowrie: "to Bengal and beyond" (not on History of the Maldives) -> "traded their shells for rice"; "European ships
  carried billions" -> "at least thirty billion cowries were shipped to the Bight of Benin alone" (Shell money page).
- Herring: "fed medieval Europe through its many fast days" -> "were traded across medieval Europe" (Scania).
  Smokehouse: "each autumn" and "turns a herring red" removed; the kipper "which tradition credits to John Woodger"
  (the Kipper page calls the origin a legend).
- Tamarind: "curries, chutneys ... across southern Asia and the Middle East" -> "sauces and sweets"; Confectioners:
  the drink sentence removed.
- Lignum vitae: "Its name dates from the sixteenth century, when ..." -> "In the sixteenth century its resin won a
  reputation in Europe as a cure for syphilis" (Guaiacum page; Hutten 1519).
- Eider: the range "Norway and Iceland to Greenland and Canada", "the lightest and warmest natural insulation known"
  and "the islands of Iceland and Norway" removed (Iceland not on the pages); harvest after the ducklings leave kept.
  Quilters: the rake-and-sieve process and "a few handfuls fill a whole quilt" removed; Vega eider houses added.
- Sisal: "Richard" Hindorf -> "a German botanist, Hindorf" (only the surname is on the page); "binder twine for
  the reaping machines" -> "rope and twine". Mill: the roller-and-drum process, "light railways", "tied the sheaves
  of the world's grain fields" removed; origin and Brazil (page) added.
- Carnauba works: "graded by colour from pale yellow to dark grey", "in the nineteenth century" and "the hardest
  months of the year" removed.
- Gas mantles: "monazite from Brazil and India" -> "from Brazil and, later, India" (Welsbach's Brazilian monazite in
  the 1880s; Indian dominance before WWII).
- Cedar: "fetched it by sea from Byblos for ships, coffins and temple doors" -> "from the Lebanese coast" (+ the
  Khufu ship, confirmed).
Kept from primary texts, not from a fetched page (reviewer's reading, flagged here): Gilgamesh and the Cedar Forest of
Humbaba (Epic, tablet V); 1 Kings 5 (Hiram sends cedar by sea "in floats"); Ezekiel 27:5 (fir of Senir, cedars of
Lebanon for masts); Genesis 11:3 ("slime had they for morter"); Makassan trepang sold to the Chinese market (the
trade's purpose; the raw check did not see the sentence in its excerpt). Two page-fetch helpers of mine were asked
about these; neither report reached me, so nothing in the texts rests on them.

## 4. Placement rules against live neighbours (same recipe as round 7's TR: class MISC / SEAFOOD, order 9,
iConstAppearance 100, unique range 4 land / 3 sea)

| WM | rule | live neighbours compared |
|---|---|---|
| Cedar | forest / ancient forest on grass, plains, rocky; lat >= 4; tp 25 | Ginseng (TR, forest, lat 5+), Tea (forest on rocky / grass, lat 3-9), Prime Timber |
| Bitumen | flat desert, salt flats, marsh, scrub, badland; tp 40 | Oil (flat, desert ... marsh), Guano (TR, desert ... salt flats), Nitre (TR) |
| Cardamom | jungle on lush, muddy, grass; tp 18 | Cocoa (jungle on grass / muddy), Betel (TR, jungle), Vanilla |
| Shea | savanna on grass, plains; flat; tp 20 | Sandalwood (TR, savanna), Pistachio (savanna), Cotton |
| Alfalfa | flat plains, grass, scrub; lat >= 3; tp 190 | Flax, Hemp (plains / scrub), Deer (lat 3+) |
| Cowrie | coast (3 kinds), lat <= 3; tp 110 | Murex (coast, lat <= 4), Red Coral (TR, lat 3-7), Pearls |
| Herring | coast + sea, lat 7-11; tp 110 | Sturgeon (TR, lat 6-11), Crab (lat 5+), Fish |
| Tamarind | savanna / flood plains on scrub, rocky, desert; tp 10 | Fig (savanna, flood plains on desert / scrub), Pistachio, Cork Oak (TR) |
| Lignum Vitae | jungle on grass, plains, scrub; flat; tp 14 | Cinchona (TR, jungle), Yerba Mate (TR), Banana (jungle) |
| Trepang | coast (3 kinds), lat <= 3; tp 110 | Murex, Oysters (TR), Clam |
| Eider | tundra, taiga, rocky, permafrost; coastal only; lat >= 8; tp 20 | Mica (TR, tundra / taiga), Beavers (lat 8+), Crab |
| Sisal | scrub, rocky; tp 35 | Prickly Pear (scrub), Alabaster (TR, scrub / rocky), Hemp |
| Carnauba | flood plains on desert, scrub, plains, grass; tp 9 | Fig, Cotton (flood plains), Coconut |
| Monazite | flat dunes, desert, scrub, plains, grass; coastal only; tp 50 | Opals (TR, desert / dunes), Titanium Ore, Malachite (TR) |

All honest and in the live pattern. Every reveal / trade technology is at live column 25 or later (Bitumen at Lime
Mortar = 25, the earliest allowed). Health / happiness at most 1, never both; plot yields sum to 3.

## 5. Buildings - the continuous gate

All 14 use `RawVicinityBonus` = their resource: read in `CvCity.cpp` 20493-20549 (`bNeedsRawVicinityBonus &&
!bHasRawVicinityBonus` -> `bDisableBuilding`), so the building switches OFF when the resource is gone (continuous),
and `canConstruct` (2872) refuses it before. Coastal ones add `bWater` (construction-only, as live). No food, no
population. Effects against live resource buildings of their era as the notes table. Remark (accepted, not changed):
the Gas Mantle Works provides BONUS_RARE_EARTH_MINERALS at Incandescent Lighting, earlier than the live providers
(Rare Earth Mineral Mine at Modern Seismology, Bayan Obo at Rare Earth Processing) - honest history (monazite WAS the
rare-earth source) and it needs a monazite plot in the city's radius; nothing that uses the resource opens earlier
than its own technology.

## 6. prospect_WM.tsv against the simulation (164 x 164 Giant = C2C_Sol size 6 = 41 cells, checked in the map script)

`own_range_player_map` ((iUniqueRange + 6) // 2 = 5 / 4) and `eligible_giant_sim` / `copies_new_giant_sim` match
`_work\sim\sim_giant4_check.txt`. `target_player_map` was too high: it fed the simulation's STATIC eligible count into
the engine formula, but `CvPlot::canHaveBonus` refuses any plot that already holds a resource (CvPlot.cpp 2780), on a
new map at placement time and on the player's finished map alike (that is why the simulation's own engine count,
"wanted", is lower: Cedar 5.5 against a static-count 7-8). `gen_wm.py` now derives the density term from the
simulated engine count (`dynamic_term`, random part at its mean) and applies the same formula with More Resources:
Cedar 6-8, Bitumen 3-4, Cardamom 7-8, Shea 6-7, Alfalfa 5-6, Cowrie 3-4, Herring 3-4, Tamarind 3-4, Lignum Vitae 8-9,
Trepang 3-4, Eider 4-5, Sisal 3-4, Carnauba 5-6, Monazite 6-7 (about 70, was about 90). Format unchanged (the cell is
still "a-b (...)"); LG reads only `type` and the guarantee columns. LG's runtime formula (`HzTapestry._target`
pattern, checked against `CvMapGenerator::calculateNumBonusesToAdd`, CvMapGenerator.cpp 1003-1037, More Resources
define 25) is correct. notes_WM.md section 3 carries a reviewer line with the new figures.

## 7. Text rules, art

ASCII, no percent sign, no raw markup (the `[COLOR_...]` link markup is the game's own), pedias 84-124 words
(bonuses) and 95-123 (buildings, window 90-160). No era name for a technology. Art briefs: 42 rows (14 icons, 14
glyphs, 14 buildings), each one line with shape, material, setting - kept.

## 8. To re-run after `TECH_PLAN_R11.final`

`python _work\gen_wm.py` (five buildings sit on round-11 technologies: Artificial Harbors, Market Wardens, Gymnasia,
Herring Fishery, Carnival Season - a FALLBACK line means the plan dropped one), `python _work\verify_wm.py` (V6: no
building before its resource's reveal), `names_r11.py --batch WM`, `validate_r11.py staging\WM` (0 errors at the end of this review).

## 9. Open

- Decision 16 names "glyph indexes -75 to -62": now -68 to -55 (coordinator to note); `art\icons_r11_wm.py` GLYPHS
  table to be changed by its owner.
- Bench: G1-G7 of the notes (load, glyphs in row 14 at both sizes, new Sol maps, donor pictures, merges, gate off
  after `setBonusType(-1)`, the player's save with LG's question).
