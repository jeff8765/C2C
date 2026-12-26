# Round 14 "Cavalcade" - the tools (r14-tools)

Started 2026-12-05. Everything lives in `HZ\content\r14\tools\` (`T` below): copies and wrappers of the round 11-13
tools, imported READ-ONLY from `HZ\tools`. Nothing under `HZ\tools`, `HZ\staging`, `HZ\final` or the game was
changed or written by these tools (no bytecode either: every script sets `sys.dont_write_bytecode`; checked: no new
file in `HZ\tools\__pycache__`).

## A. Author tools ready

Proven 2026-12-05 21:50-21:57 on a throw-away batch `content\r14\staging\_probe\ZZ` (deleted afterwards, its claims
released). Results at the end of this section.

### Commands (type them as written; the quotes are needed - the path has spaces and an apostrophe)

Set once per shell (PowerShell): `$T = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r14\tools"`
and `$S = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r14\staging"`.
(Bash tool: the same paths with forward slashes, `C:/Program Files (x86)/...`, in double quotes.)

| what | command |
|---|---|
| name / Type search | `python "$T\names_r14.py" "Armillary Workshop" BUILDING_HZ_ARMILLARY_WORKSHOP="Armillary Workshop"` |
| search AND claim for your batch | `python "$T\names_r14.py" --mine ZI BUILDING_HZ_X="Name" CIVIC_HZ_Y="Other Name" ...` |
| your staged batch against everything | `python "$T\names_r14.py" --batch ZI` |
| list / drop claims | `python "$T\names_r14.py" --claims [ZI]`, `python "$T\names_r14.py" --release ZI "Name" BUILDING_HZ_X` |
| validator | `python "$T\validate_r14.py" "$S\ZI"` (last line `ERRORS: n  WARNINGS: m`, exit 1 on an error; about 20 s) |
| rule table | `python "$T\validate_r14.py" --rules` |
| price table of a technology | `python "$T\cost_r14.py" TECH_PHILOSOPHY [TECH_HZ_...]` |
| one price | `python "$T\cost_r14.py" WW TECH_PHILOSOPHY` -> `1512` (kinds `REG`, `NW`, `WW`, `CAPSTONE`) |
| prices and wonder strength of a batch | `python "$T\cost_r14.py" check "$S\ZI"` (`PRICE` / `WEAK` lines; exit 1 if any) |
| round state | `python "$T\hz_r14.py"` (registry, planned techs, staged folders, reference files) |

`names_r14.py` keeps the command form of `names_r11.py` (`--mine <B> "<name>" ...`, `--batch <B>`, `--all`,
`--exact`); exit 1 on an EXACT clash, 2 on a refused code. It searches: every Type and display name of the game as
installed (`T\names_existing_r14.tsv`, rounds 1-12, 24,674 rows) + every city name; round 13's staged batches
(`HZ\staging\DT DM FD DX YA`); every round-14 batch in `content\r14\staging\<B>`; the claims; the round-14 planned
technologies. Picks of the plan tables of ANOTHER batch (`plan\wonders_r14.tsv`, `infill_r14.tsv`,
`civics_r14.tsv`) print as `PLANNED` lines - not a clash (decision 10 says who keeps a name; thread wonders win).

**Claims file**: `T\claims_r14.tsv` (`batch type name key when`). `--mine <B>` claims every query that is free;
a query that clashes is never claimed. Writes go under a lock file (`claims_r14.tsv.lock`, a crashed run's lock
is cleared after 60 s) and are re-checked under the lock, so 15 authors can claim at once: proven with 8 parallel
claims of one name by 8 batches - exactly one won, 7 got `CLASH (claimed meanwhile)`. Claim a name before you
write it; release names you drop. Batch codes: decision 10's ZI..ZN, ZP..ZU, ZV..ZX are registered; a thread code
is accepted once `content\r14\BATCHES_R14.tsv` lists it - until that file exists any code that decision 8 leaves
free is accepted with a NOTE (validator: `R14-F1` WARNING); codes of earlier rounds / `HZ\staging` folders /
`research\pack_batches_r14.tsv` are REFUSED. `ZZ` is the tools' probe code.

### What the validator judges

`validate_r14.py` = `HZ\tools\validate_r13.py` -> `validate_r11.py` -> the stack of rounds 1-10, run in-process with
round 14's facts (`T\r14_as_r11.py`), so everything round 13 checks: well-formed XML, root / list / entry names, tag
paths against the live corpus per kind, every identifier, technology, text key and art path, Types new and unique,
GameText schema, the house cost table (Earth buildings: `iCost` = base x1 / x2 / x6 at the technology's cost_col -
the base's ERROR), names against every kind (R11-NAME, with claims), R11-TEXT / R11-WORDS, R11-GLOBAL, R11-SPACE
(round 9's space caps), R13-COLON (no ":" in a Description). Judging base: `T\hz_refs_r14.json` (built here by
`T\build_refs_r14.py`, a copy of `build_refs_r11.py`: the game as installed, identical in size to the round-12
cache) + round 13 staged (`HZ\staging`) + the other round-14 batches (`content\r14\staging`) + the claims.
Round-14 rules (all proven by a deliberate fault each, below):

| rule | level | what |
|---|---|---|
| R14-CUTOFF | E | building `PrereqTech` / civic `TechPrereq` at column 40 or later (live iGridX, or the planned column of `plan\techs_r14.tsv`); round 11's R11-CUT with cut-off 39, relabelled; a planned tech without a column = WARN |
| R14-KIND | E | only BuildingInfo, CivicInfo (TechInfo: R11-F3 WARN) - no unit, promotion, event, project, resource, improvement / build / route, civic category, art define; no `.py` outside `_` folders |
| R14-HOME | E | no `PrereqTech` / `TechTypes` / `TechPrereq` on a disabled technology; no bGlobal tech in `TechTypes` (main tech: R11-GLOBAL) |
| R14-CIVIC | E | civic = a new Type in `Horizons_<B>_CIV4CivicInfos.xml` (no zDepend merge, no live Type), CivicOptionType an existing category; WARN `iAIWeight` > 10, `iInflation` not 0 |
| R14-RUNGS | E | no category beyond 21: live civics + every staged round-14 civic batch + this run; the counts print as `round 14 note: R14-RUNGS` lines |
| R14-LANG | W | a new language rung (round 11's R11-LANG table does not know it; was an ERROR there): the coordinator extends the ladder table |
| R14-PROBE | E | `ZZ` only under `staging\_probe` |
| R14-F1 | W | an unregistered code while `BATCHES_R14.tsv` does not exist, free by decision 8 |

Live civic categories today (core + modules): **full at 21: Society, Government, Rule, Power, Military, Economy**;
Education 20; Religion, Welfare, Currency 19; Workforce, Agriculture, Language 18; Garbage 17; Immigration 16;
HZ Purpose 15; HZ Foreign, HZ Justice 14; HZ Family, HZ Cities, HZ Doctrine 11.

### Costs (one command: `cost_r14.py`; where the rule comes from)

* **iCost** = `cost_base[cost_col]` x 1 (ordinary) / 2 (National Wonder, capstone) / 6 (World Wonder). Table:
  `HZ\survey\house_cost_rule.txt` (the mod's own TestCode.py table; = `rule_REG/NW/WW` of
  `content\r8\cost_levels_r8.tsv`), read through the refs. cost_col of a live tech: `content\r7\cost_columns.tsv`
  (frozen, never the live column); of a round-14 planned tech: its `cost_col` in `plan\techs_r14.tsv`.
  PRIMER_R11 3 "Costs", 4.1-4.3. Example: TECH_PHILOSOPHY (live column 41, cost_col 37) = 252 / 504 / 1512.
* **World Wonder strength**: `tools\wonder_rebalance.py` `value()` >= era core median per 1,000 hammers
  (`content\balance\era_targets.tsv`: Classical 7.97, Medieval 6.71, Renaissance 4.07, Industrial 5.63, Atomic 5.24,
  Information 3.49, Nanotech 1.64, Transhuman 5.50, Stellar 6.15) x iCost / 1000 (the author brief caps it at about
  1.6 x). Costs never rise to meet it; effects do.
* **Capstone strength**: `tools\capstone_plan.py` (FACTOR 1.5): value >= 1.5 x era target x investment / 1000;
  investment = own iCost + iCost of each prerequisite wonder (`tools\capstone_scan.py`'s definition: PrereqAmount
  x iNumBuildingNeeded, PrereqInCity, cheapest wonder of PrereqOr). `cost_r14.py check` prints both per building
  (proven on `HZ\staging\RK`: 14 buildings, prices and both wonders' strength match).
* **Inclusive capstone bar (DECISIONS_R14 23 + 25)**: for each National Wonder with a `PrereqAmountBuildings` gate, `check`
  adds a line: "counting copies" bar = 1.5 x era target x (own iCost + sum of gate iCost x iNumBuildingNeeded) / 1000,
  value, ratio; `CAPSTONE-LOW` below 1.00, `CAPSTONE-HIGH` above 1.15, `capstone-ok` between (warnings; exit code
  unchanged; the old line stays; the distinct-only figure follows for reference). 2026-12-06: all 26 at 1.02-1.14.

### Model batches (read the generator; take SHAPE from the staged XML, NUMBERS from the rules above)

| kind | model | why |
|---|---|---|
| thread (techs_<B>.tsv, ordinary chain, 2+ World Wonders, capstone NW with `PrereqAmountBuildings` + `bForceNoPrereqScaling`) | `HZ\staging\RK` (the Kiln; `_work\gen_rk.py`, `verify_rk.py`, `techs_RK.tsv`) | no units (RN, RG, RW carry units round 14 must not have) |
| ordinary infill buildings | the ordinary entries of `HZ\staging\RK` (same generator) | Earth buildings with chains in `PrereqOrBuildings` |
| World Wonders | `HZ\staging\PA` .. `PG` by region (`_work\gen_pa.py`, `table_pa.md`); `PH` for Solar-System wonders | 24 wonders each, splash requests in `art_<B>.tsv` |
| civics | `HZ\staging\ID` (new civics in LIVE categories; `_work\gen_id.py`, `verify_id.py`), `HZ\staging\IE` (live categories + language rungs, `gen_ie.py`, `ladder_IE.txt`) | NOT IA..IC: they create categories, which round 14 must not |

Staged XML changed by LATER tools (do not copy numbers from these): `tools\wonder_rebalance.py apply` raised the
effects of 200 World Wonders of rounds 1-8 (HP HA HC HI HN HR HT FW BQ BY, the C? D? T? batches, QC QF OW WT XA);
`tools\capstone_plan.py apply` 15 capstones (HL DG DS DV QC); `tools\replace_apply.py` (XR) wrote
`ObsoletesToBuilding` into 50+ batches of rounds 1-8; re-home marks `<!-- hz-rehome ... -->` sit in 22 files of
rounds 1-8; `tools\colon_fix.py` changed GameText of AA AO AY DC DF DV EA KE KX OE OG QH QZ SA SB SR ZB ZD ZE ZF.
The round-11 models above (RK, PA-PH, ID, IE) carry none of these (checked 2026-12-05).

### Proof on the probe (2026-12-05)

* `names_r14.py --exact --mine ZZ` with 3 Type=name pairs: free, CLAIMED (exit 0); `--mine ZI "Probe Weigh House"`
  then = CLASH against ZZ's claim (exit 1); `--mine RK` / `--mine DT` REFUSED (exit 2); 8 parallel claims: 1 winner.
* Probe ZZ = one building on a live tech (TECH_PHILOSOPHY, column 41, iCost 252), one on a planned tech (probe plan
  file: column 45, cost_col 40, iCost 280), one civic: `ERRORS: 0  WARNINGS: 1` (R11-C1: a civic outside ZV-ZX).
  First run with the civic in Government: R14-RUNGS ERROR (live 21 + 1) - a real fault, kept as the rung proof.
* Faulted copy `_probe\bad\ZZ`, every new rule caught: R14-PROBE (folder), R14-CUTOFF (live TECH_SPICE_TRADE column
  39; planned tech column 38), R14-HOME (TechTypes disabled TECH_INTERSTELLAR_TRAVEL; bGlobal TECH_CONFUCIANISM),
  R14-CIVIC (unknown category; zDepend merge of CIVIC_DESPOTISM), R14-RUNGS (Government 22), R14-KIND (ProjectInfo;
  a `.py` file). 29 errors, no TOOL FAULT.

### Known limits

* `plan\techs_r14.tsv` does not exist yet: until it does, a building on a planned `TECH_HZ_*` is the base's
  "unknown tech" ERROR and has no price. The reader takes columns `type` (or `tech`), `name`, `era`, the column from
  the first of `x_new` / `col` / `column` / `x` / `tech_col`, and `cost_col`; rows with status `dropped` are skipped.
  The planned column is used AS GIVEN for the cut-off (it must be the column after the weave, as the live columns are).
* Plan-table picks are only `PLANNED` lines: who keeps a contested name is decision 10's and the first claim's.
* The judging base is the game of today. After the round-13 install: `python "$T\build_refs_r14.py"` and
  `python "$T\build_names_r14.py"` (1-2 min each) - the validator says when the Horizons module is newer.
* Plan check for the coordinator: `plan\civics_r14.tsv` has 2 Military rows - Military is full (21): R14-RUNGS will
  refuse them (decision 10: drop the weakest). Its one Language row gets R14-LANG (ladder table owed).
* R11-C1 warns for any civic outside ZV ZW ZX (threads carry no civics in the guide).
* The base's "Type defined twice in staging" and R11-F4 cross-batch warnings now span round-14 batches: two batches
  naming each other's NEW Types must be installed together (say so in notes).

## B. Notes for stage B (not started)

* 2026-12-06: the preparation is in `content\r14\STAGE_B_PREP.md`: whole-round check (clean), weave dry run with its
  candidate in `content\r14\weave_out\`, art completeness, patches 5a / 5b, and the numbered runbook "Stage B proper".
  The judging base was rebuilt after round 13's install (`hz_refs_r14.json`, `names_existing_r14.tsv`; old copies
  `*.pre_r13_install`).

* Staging root: `integrate.py`, `assemble.py`, `test_stage.py`, `hz_validate.STAGING`, `hz_r7/r8/r9.STAGING`,
  `rehome_model.STAGING` read `HZ\staging` (or `HZ_STAGING` at import). Round 14 lives in `content\r14\staging`:
  either move the batches to `HZ\staging\<B>` when round 13 is closed (then `T\hz_r14.STAGING14` and
  `validate_r14.external_defs` must point there - one constant each) or teach the tools a second root.
* Registry: `integrate.BATCHES` / `R14_BATCHES`, `hz_r14.py` is the place for round 14's `NEEDS` / `REMOVE_ORDER`
  (none needed today: no Python, no core patches). Capstone fixed Types (`BUILDING_HZ_CAPSTONE_<W>`, R11-F4) come
  from thread rows of `BATCHES_R14.tsv` with group `thread` and a title "the X" - the plan should keep that form.
* Weave generation r14 on round 12's (`content\r14\plan\_work\wv\r12x` is the planner's copy): the validator's
  `global_techs()` reads `content\r11\weave\out` only - a round-14 tech file with a bGlobal tech must be added;
  R11-LANG's `new_grid()` reads `content\r11\weave\grid_after.tsv` (round 14's grid shifts columns); the cost view
  (`hz_r11.patch_cost_view` / `hz_r12.patch_cost_view`) must learn the round-14 techs before `build_refs_r14.py` is
  re-run after the round-14 install; `hz_r11.CUTOFF` semantics stay "live column".
* Hard-coded round numbers met: `validate_r11.main` prints "round 11" (relabelled in `validate_r14._print`);
  `hz_r13.py` cut-off 34 and NEEDS; `hz_validate_r8.live_model` caches into `content\r8\tools_wip` (redirected here
  to `T\_cache`); `names_r8` reads `hz_r8.NAMES/STAGING/R8_BATCHES` (a namespace in `names_r14.py`).
* Art: `art\build_art.py` rows for round 14 (`R14_BATCHES`, painter modules) - authors write `_work\art_<B>.tsv`
  in the model batches' form; nothing here reads them yet.
