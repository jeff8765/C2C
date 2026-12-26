# Round 17 "Mosaic" - the tools (tools agent `r17-tools`, 2026-12-19)

`HZ` = `<mod>\HorizonsDev`, `R17` = `HZ\content\r17`, `T17` = `R17\tools`. Python 3.11, always `python -B`. Every
tool here reads the live game, `HZ\tools` and the balance audit READ ONLY and writes only inside `R17` (checked after
the proof: no file under `HZ\tools`, `HZ\staging`, `content\audit`, `content\r7..r16` changed). They are copies of
round 16's tools (`HZ\content\r16\tools`) with round 17's facts in `T17\hz_r17.py`, round 16's Sunward rules
(markers, stories, features, overrides) taken out and round 14's infill / wonder checks kept (they live in the base
stack: house cost table, wonder conventions, texts, R11-SPACE).

## A. Author tools ready

Proven 2026-12-19 on the throw-away probe ZZ: `python -B T17\prove_r17.py` -> `T17\_proof\prove_r17.txt`, last line
`PROOF: PASS` (about 1 min). Clean probe (an ordinary building at Trails, a World Wonder at Candle Making, a National
Wonder at Philosophy, each with art define and texts): validator `ERRORS: 0  WARNINGS: 0`, cost check 0 PRICE / WEAK
lines, value tool `VALUE: 3 buildings, 0 flagged`. Faulted copy: 21 validator faults (F1-F16) and 9 value faults
(V1-V7) each caught by its own rule / flag; names: claim, clash with another batch's claim, clash with a live name,
release. Value tool against the audit: the installed batch ZL (39 buildings) scored through `value_r17.py` gives the
audit's `building_values.tsv` numbers EXACTLY - value per turn, value per 1,000, percentile and flags equal for 39 of
39 (also ZP: 7 of 7). The probe folders are deleted again; the claims file keeps no ZZ row. Also checked by hand: a
space-only (LUNAR) item in a staged folder gets round 9's R11-SPACE rules (R9-C1, S1, S2, S5, E6, E8) and is valued at
300 citizens.

### Where you write

`R17\staging\<B>\` (never `HZ\staging`), laid out as PRIMER section 1:

| what | path under `R17\staging\<B>\` |
|---|---|
| buildings | `Modules\Horizons\Horizons_<B>_CIV4BuildingInfos.xml` (new Types only - no `zDepend_` file) |
| art defines (buttons) | `Modules\Horizons\Horizons_<B>_CIV4ArtDefines_Building.xml`, one `ART_DEF_<building Type>` per building, form of `Assets\Modules\Horizons\Horizons_ST_CIV4ArtDefines_Building.xml` (`<NIF/>`, `<KFM/>`, `<Button>Art/Interface/Buttons/Horizons/hz_<name>.dds</Button>`) - the buttons themselves come from the painters |
| texts | `XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml` |
| generator, notes, art requests, sources | `_work\gen_<b>.py`, `_work\notes_<B>.md`, `_work\art_<B>.tsv`, `_work\src\...` (anything under a `_` folder is never installed or validated) |

World Wonders name `<MovieDefineTag>ART_DEF_MOVIE_<Type without BUILDING_></MovieDefineTag>` (as ZP); the movie define
itself is generated in Stage B - do not stage a MovieArtInfo.

### The commands (from `HZ\content\r17`; or full paths `C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/r17/...`)

    python -B tools\names_r17.py "Some Name" BUILDING_HZ_X="Some Name"      search (exit 1 on an exact clash)
    python -B tools\names_r17.py --mine FP BUILDING_HZ_X="Some Name" ...    search + CLAIM the free ones for FP
    python -B tools\names_r17.py --batch FP                                 your staged names against everything
    python -B tools\names_r17.py --release FP BUILDING_HZ_X | "Name"        drop a claim;  --claims [FP] lists them
    python -B tools\validate_r17.py staging\FP                              last line "ERRORS: n  WARNINGS: m" (~10 s)
    python -B tools\validate_r17.py --rules                                 every rule (R11-*, R13-*, R17-*)
    python -B tools\cost_r17.py TECH_LANGUAGE [TECH_...]                    house prices + live core neighbours of the column
    python -B tools\cost_r17.py WW TECH_SLAVERY                             one price (REG | NW | WW)
    python -B tools\cost_r17.py check staging\FP                            every building priced (PRICE / WEAK lines, exit 1)
    python -B tools\value_r17.py staging\FP                                 worth + flags per building (~15 s, exit 1 if flagged)
    python -B tools\value_r17.py --tsv staging\FP\_work\value_FP.tsv staging\FP     the same as a table (inside R17 only)
    python -B tools\hz_r17.py [FP]                                          registry; per batch plan rows / staged / rows met

- **Names** are judged against every Type and display name of the game AS INSTALLED TODAY (`T17\names_existing_r17.tsv`,
  rebuilt 2026-12-19 from the live game, rounds 1-16: 25,935 rows + city names), every round-17 staged batch and the
  claims (`T17\claims_r17.tsv`, written under a lock; a query that clashes is never claimed). Round 17's plan names
  technologies only: no PLANNED lines.
- **Validator** = round 13's stack (via round 16's) with round 17's facts (`T17\r17_as_r11.py`): registry
  `BATCHES_R17.tsv`, NO cut-off (every era), no planned technology, judging base `T17\hz_refs_r17.json` (rebuilt
  2026-12-19 from the live game: rounds 1-16 + the building raise, engine rebuilt21) + the other round-17 batches + the
  claims. The base keeps checking everything round 14 checked for an infill building or a dated World Wonder: tag paths,
  identifiers, text keys and their house names, `ArtDefineTag` = `ART_DEF_<Type>`, `MovieDefineTag` form, the house cost
  table (exact), World Wonder `iConquestProb` 100 and movie tag, National Wonder `bNeverCapture`, R11-TEXT / R11-WORDS /
  R13-COLON, R11-NAME, R11-GLOBAL, R11-SPACE for space-only buildings. Round-17 rules on top:

| rule | level | what |
|---|---|---|
| R17-KIND | E | BuildingInfo (new Types; a `zDepend_` merge file is an error), the BuildingArtInfo of the batch's OWN buildings, GameText - nothing else; no `.py` outside `_` folders |
| R17-HOME | E | `PrereqTech` is a plan technology OF THE BATCH (`thin_techs_r17.tsv`); every `TechTypes` entry at an EARLIER live column than the PrereqTech; no disabled or bGlobal technology anywhere |
| R17-NEED | W / E | each plan row has at least `need` buildings homed on it (WARNING until met); a row above need + 1 (WARNING); the batch above floor(need x 1.15) (ERROR). R17-MIX (W): under a quarter wonders |
| R17-GENERAL | E (W) | no religion / corporation / civic gate, no `_CULTURE_` building; a resource gate (Bonus, PrereqBonuses, (Raw)VicinityBonus(es)) only on a bonus whose TechCityTrade is at or before the building's column; more than a third of the batch resource-gated (WARNING); `MapCategoryTypes` = MAPCATEGORY_EARTH alone in every batch but FS |
| R17-LIFE | E | an (enabled) `ObsoleteTech` at least 12 live columns after the building's column |
| R17-PREFIX | E | Type `BUILDING_HZ_...`, `ArtDefineTag` `ART_DEF_<Type>` |
| R17-EVERY | E | no `GlobalBuildingExtraCommerces` (doubles on a recalculation) |
| R17-ASCII | E | ASCII bytes only in staged XML |
| R17-PROBE | E | ZZ only under `staging\_probe` |

- **Value** (`value_r17.py`, decisions 4.4 / 4.5) IMPORTS the balance audit's model (`content\audit\balance\_work\
  audit_values.py` + `load.py`, `refs.py`, `tools\wonder_rebalance.py`) and runs it from the audit's caches (the game
  as installed 2026-12-13 after the raise) read-only; it never rebuilds them (stops if one is missing). Per building:
  class, era, live column, iCost, value per turn, value per 1,000 iCost, the core peers' p25 / median / p75 / p95
  (the audit's `core_baseline.tsv`; World Wonders also 1.6 x median), percentile, `prod yes/no`, flags. Flags (each
  one is a failure of decision 4.4; exit 1): FOR-SHOW (below p25 or <= 5 % of a worked tile; `FOR-SHOW(UNMODELLED)` when
  the model cannot see the worth), NET-NEGATIVE, OVERPOWERED (> p95), DOMINATED (the audit's test against the live game
  AND the other staged round-17 batches), NEAR-DUPLICATE (same class / era / requirements / value parts, each part and
  the cost within 10 %, against every live building - core and pack - and the other staged batches), SHORT-LIVED
  (< 12 columns, decision 4.7; OBSOLETE-ON-ARRIVAL as the audit), BELOW-MEDIAN, ABOVE-P75 (ordinary, NW), ABOVE-1.6
  (WW). A batch line gives kinds, wonder share and production share; last line
  `VALUE: n buildings, f flagged, production share x` (ordinary buildings with production / ordinary buildings).
  "Production" = a positive hammer entry in any yield tag (YieldChanges, YieldModifiers, PowerYieldModifiers,
  bonus / terrain / plot / river / sea / specialist yield tags). Targets per 1,000 iCost (core peers, ordinary):
  PRE 49.5-92.7, ANC 20.0-32.5, CLA 17.7-27.4, MED 14.2-28.0, REN 13.1-30.3, IND 10.0-20.4, ATO 6.8-15.6, INF 6.4-13.0,
  NAN 5.5-14.8, TRA 5.0-17.0, GAL 8.7-27.7 (median-p75; NW and WW: the tool prints them, peers pooled under 8).
- **Texts**: ASCII only, no percent sign, no ":" in a Description (R13-COLON), PRIMER 5 word windows (pedia 90-160;
  space-only 60-110).
- **Art requests**: `_work\art_<B>.tsv`, columns `id kind subject brief` (round 14's form); ids `hz_<name>`.

### Costs - the house rule in the early eras

`iCost` = `cost_base[cost_col]` x 1 / 2 (NW) / 6 (WW); cost_col = the FROZEN column (`content\r7\cost_columns.tsv`, in
the refs), not the live column. Every one of the 263 plan technologies has a cost_col (Prehistoric / Ancient: cost
columns 1-31). The rule holds in the early eras: the live core buildings sit on it (audit, `cost_vs_house` median
1.00 for PRE and ANC ordinary, NW and WW). Examples (iCost = house, value per turn, per 1,000, percentile):

| era | live core building | tech (live col) | iCost = house | v/turn | per 1,000 | pct |
|---|---|---|---|---|---|---|
| PRE | Community Discussions | Language (1) | 10 | 1.76 | 175.9 | 92 |
| PRE | Rock Gatherer | Gathering (2) | 15 | 1.10 | 73.3 | 70 |
| PRE | Fire Pit | Controlled Fire (3) | 20 | 1.59 | 79.5 | 72 |
| PRE | Stoneworker | Hard-Hammer Percussion (4) | 25 | 1.80 | 72.0 | 67 |
| ANC | Bakery | Bread Making (21) | 125 | 8.82 | 70.5 | 95 |
| ANC | Market | Trade (25) | 153 | 8.78 | 57.4 | 90 |
| ANC | Augur | Divination (28) | 168 | 2.56 | 15.2 | 40 |

So no column-median fallback is needed (the brief's "meanwhile" case does not arise). `cost_r17.py <TECH>` prints,
next to the house prices, the live core neighbours of the technology's live column (count, median iCost, ratio to the
rule, three examples) - the scale check for Prehistoric / Ancient authors. One known exception, for information: the
six Prehistoric "PC" cave wonders at Language cost 40 against the rule's 60 (core data; round 17 follows the rule).
`cost_r17.py check` still prints round 14's wonder_rebalance bar (WEAK) for World Wonders; round 17's worth bar is
the value tool's (median .. 1.6 x median).

### Model batches (read the generator; SHAPE from the staged XML, NUMBERS from the rules and the value tool)

| kind | model | note |
|---|---|---|
| ordinary infill buildings | `HZ\staging\ZL` (`_work\gen_zl.py`, `verify_zl.py`, `notes_ZL.md`; round 14 F4 Atomic) | ZL's values equal the audit's (proof above) |
| dated World Wonders | `HZ\content\r14\staging\ZP\_work\gen_zp.py` (XML `HZ\staging\ZP`) | splash + button rows in `art_ZP.tsv` |
| button art define form | `Assets\Modules\Horizons\Horizons_ST_CIV4ArtDefines_Building.xml` | round 14's defines were generated; round 17 stages them |
| Prehistoric / Ancient scale | `cost_r17.py <TECH>` neighbours + the table above; live core sets by live column: Prehistoric column 1 (Community Discussions 10), column 3 (Fire Pit, Creation Myth, Exile Practices 20); Ancient column 21 (Bakery, Dance Hall 125), column 28 (Augur, Butterfly Sanctuary 168; World Wonders Hammurabi Stele of Laws, Brazen Bull 1008) | those eras are cheap and small: 1-2 yields per building |

### COORDINATOR - choices the tools made (confirm or overrule in DECISIONS_R17)

1. Cost rule: holds in Prehistoric / Ancient - no fix proposed.
2. Levels: batch above need + 15 % = ERROR; a row above need + 1, under a quarter wonders, more than a third
   resource-gated, a gate bonus without TechCityTrade = WARNING.
3. NEAR-DUPLICATE is judged against every live building (core and pack), stricter than the audit (pack only);
   SHORT-LIVED uses decision 4.7's 12 columns (the audit used 4); FOR-SHOW(UNMODELLED) counts as a flag.

### Leftovers and limits

- `T17\_cache` (the validator's merge-entry cache), `T17\_proof` (the proof log), `T17\_make` (the probe maker) are the
  tools' own. Judging base rebuilt 2026-12-19: `python -B ..\r14\tools\run_guarded.py "<R17>" build_refs_r17.py` and
  the same with `build_names_r17.py` (about a minute each; logs `T17\_build_*.log`). Rebuild only after an install.
- The value tool sees the game as cached by the audit on 2026-12-13 (after the raise; nothing building-related was
  installed since). Python / event effects and help-only effects are not modelled (audit "Blind spots").
- Not enforced by a tool (reviewers): decision 4.2 theme, 4.3 "one ordinary + one wonder" per need-2 row, 4.5
  "workplaces carry production", 4.6 "FS items go where the technology's own buildings go", the notes' live precedent
  for a strong empire-wide effect, facts and sources.
