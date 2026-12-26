# Round 17 "Mosaic" - brief for the tools agent (`r17-tools`)

`<mod>` = `C:\Users\jeffr\Downloads\Caveman2Cosmos`, `HZ` = `<mod>\HorizonsDev`, `R17` = `HZ\content\r17`,
`T17` = `R17\tools`. Read `R17\AGENT_RULES_R17.md`, `R17\DECISIONS_R17.md`, `R17\AUTHOR_BRIEF_R17.md`,
`R17\BATCHES_R17.tsv`, `R17\research\thin_techs_r17.tsv` first; then `HZ\content\r14\R14_TOOLS.md` and
`HZ\content\r16\R16_TOOLS.md` (how the two earlier rounds built their tool copies), `HZ\content\r14\INSTALL_R14.md`
(Stage B of the round that is this round's model).

Seven authors are writing while you work: **Stage A is urgent** - they wait for the heading
"## A. Author tools ready" in `R17\R17_TOOLS.md`.

## Stage A - author tools (now; no game, nothing outside `R17`)

Copies of the newest round's tools (round 16's `HZ\content\r16\tools`, with the infill / wonder rules of round
14's `validate_r14.py` where round 16 dropped them) under `T17`, with round 17's facts in `T17\hz_r17.py`:

1. **Names** `names_r17.py` (search, `--mine <B>` claim, `--batch <B>`, `--release`, `--claims`): judged against
   every Type and display name of the game AS INSTALLED TODAY (rebuild `names_existing_r17.tsv`), the other
   round-17 batches and `claims_r17.tsv` (lock).
2. **Validator** `validate_r17.py <folder>` (last line `ERRORS: n  WARNINGS: m`; `--rules`): judging base
   `hz_refs_r17.json` rebuilt from the game as installed today (rounds 1-16 + the raise; engine rebuilt21).
   Round-17 rules on top of the stack:
   - R17-KIND: a batch holds BuildingInfo, its BuildingArtInfo and GameText only;
   - R17-HOME: every building's `PrereqTech` is a plan technology OF ITS BATCH (`thin_techs_r17.tsv`), further
     `TechTypes` of an earlier live column (decision 4.1); R17-NEED (warning until met): each plan row of the
     batch has at least `need` buildings; a batch within `need` + 15 %;
   - R17-GENERAL: no religion / corporation / civic gate, no culture-unit building (decision 4.6);
   - R17-LIFE: `ObsoleteTech` (if alive) at least 12 columns after the building's column (decision 4.7);
   - R17-PREFIX: new Types `BUILDING_HZ_...`; everything round 14's validator checked for an infill building or
     a dated World Wonder (texts, art defines, costs, space rules R11-SPACE for space-only items in FS).
3. **Cost** `cost_r17.py <TECH>` / `cost_r17.py check <folder>`: the house cost rule at any LIVE technology of
   any era (round 14's tool began at column 40; this round begins at column 1 - check the frozen cost columns
   cover Prehistoric and Ancient, and say in the paper what the rule gives there against three live core
   buildings per era; if the rule is off for the early eras, propose the fix in the paper under
   "COORDINATOR" and use the median iCost of the live core ordinary buildings of the same column meanwhile).
4. **Value** `value_r17.py <folder>` - NEW, the heart of this round (decision 4.4, 4.5): IMPORT (do not copy)
   the balance audit's model `HZ\content\audit\balance\_work\audit_values.py` (+ `load.py`, the caches; read
   `HZ\content\audit\balance\BALANCE_AUDIT.md` "Method") and score every staged building of the folder as if
   it were installed: class, era, value per turn, value per 1,000 iCost, the core peers' p25 / median / p75 /
   p95 (`core_baseline.tsv`), the flags FOR-SHOW, NET-NEGATIVE, OVERPOWERED, DOMINATED, NEAR-DUPLICATE (against
   the live game AND the other staged round-17 batches), SHORT-LIVED, plus two round-17 lines: BELOW-MEDIAN /
   ABOVE-P75 for ordinary + NW, BELOW-MEDIAN / ABOVE-1.6 for World Wonders, and `production: yes / no` per
   building with the batch's share. One line per building, a summary line last
   (`VALUE: n buildings, f flagged, production share x`), exit 1 when anything is flagged. It must run in under
   a minute from the caches and must not write outside `R17` (keep its own cache under `T17\_cache`). Prove it:
   the installed batch ZL (`HZ\staging\ZL`) scored through your tool gives the audit's own numbers for the same
   buildings (`building_values.tsv`) - say how close.
5. **Count** `hz_r17.py`: registry, per batch plan rows / items staged / rows met.
6. **Proof** as round 16's `prove_r16.py`: a clean probe batch passes, a faulted copy is caught rule by rule;
   then delete the probe. Write `R17\R17_TOOLS.md` section A: where authors write, the commands, the rules
   table, the cost lookup for the early eras, the model batches (round 14: ZL for ordinary buildings, ZP for
   dated wonders; name a Prehistoric / Ancient live neighbour set too), then the heading line
   `## A. Author tools ready` exactly, and END YOUR TURN with a report.

## Stage B - later, on the coordinator's word only

Registry and install unit "round 17" in `tools\integrate.py` / `assemble.py` / `test_stage.py` (through patch
scripts under `T17\_stageb`, as rounds 14-16 did), mirror of `R17\staging` in `HZ\staging`, art promote + art
defines, guide pages FG, sandbox proof (install, remove, byte identity), decision 6 (the round-10 engine record),
paper `R17\INSTALL_R17.md`. Do NOT start any of it now.
