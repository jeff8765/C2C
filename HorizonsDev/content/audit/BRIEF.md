# AI + balance audit (started 2026-12-12) - shared brief

## The request (user, 2026-12-12)
"Let's do an AI audit and a balance audit at the same time. To make sure most of the buildings are actually worth
building rather than just being for show."

Background the coordinator gave the user the day before: Horizons (rounds 1-16, module `Assets\Modules\Horizons`,
toolchain `HorizonsDev`) added ~660 technologies and ~3,250 building types (~38 % of ~8,500 in the game). Round papers
repeatedly note mechanics the AI never uses. Earlier balance passes covered only World Wonders (`content\balance\README.md`,
`tools\wonder_rebalance.py`), capstones (`tools\capstone_plan.py`) and replacement chains (`content\balance\replace\`).
Ordinary buildings and national wonders were never audited.

## This is an AUDIT: findings and proposals, no changes to the game
- Do NOT edit anything under `Assets\`, `PrivateMaps\`, `HorizonsDev\staging\`, `HorizonsDev\final\`, and do not run
  `integrate.py install/remove/uninstall`, `dllswap.py use`, `assemble.py`, or any `apply` step.
- Write only into your own folder: `HorizonsDev\content\audit\ai\` or `HorizonsDev\content\audit\balance\`.
  Scratch scripts go there too (`_work\`).
- `HorizonsDev` must stay a HIDDEN folder (the game's startup scans the mod folder; never change its attributes).
- Fixes are proposed, not applied. The coordinator and the user decide afterwards.

## Two agents, one join
- `ai` agent: (1) mechanics inventory of rounds 1-16 and whether the AI uses each; (2) which building XML tags the
  live engine's `CvCityAI::AI_buildingValue` (and the production-choice path that calls it) scores, partly scores or
  ignores -> `ai\ai_tag_coverage.tsv`; (3) evidence already recorded by earlier bench runs (BENCH_*.md, *_TESTS.md,
  BBAI.log copies under `bench\out\*\logs` and `%USERPROFILE%\HorizonsStore`).
- **NO GAME RUNS in this audit.** As of 2026-12-12 the mod folder is no longer in the game's `Mods` folder (it lives
  only at `C:\Users\jeffr\Downloads\Caveman2Cosmos`), so the bench cannot start it. Do not move, copy or link the mod
  back; do not start Civ4. List what a later bench run should measure instead.
- `balance` agent: value model for every building -> `balance\building_values.tsv` with the value split by XML tag,
  so the coordinator can join it with `ai_tag_coverage.tsv` ("worth building" x "the AI can see why").
- Shared key: the building `Type` string (e.g. `BUILDING_HZ_...`). Use the same tag names as the XML.
- Era of a building = era of its `PrereqTech` (largest-column tech among its tech requirements if several).
- Content groups (column `origin` in every table): `core` (C2C itself), `FutureBuildings` (Assets\Modules\FutureBuildings*,
  ours from July-Aug 2026), `Horizons-rNN-<BATCH>` (batch code -> round: `HorizonsDev\tools\integrate.py` BATCHES and the
  README of `HorizonsDev`; Horizons files are named `Horizons_<BATCH>_...`).

## Known facts (verified earlier - do not re-derive, but do cite)
- Memory notes of this project: `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`
  (index MEMORY.md). Especially: `firmament-bench-findings.md` (how to measure the AI's building values from BBAI.log;
  production-focus calls dominate; `GlobalBuildingExtraCommerces` never scored; limited wonders rarely get a value line),
  `c2c-outcome-mission-python.md` (AI never uses outcome missions), `c2c-ai-civic-value-rules.md`,
  `c2c-merge-entry-losses.md`, `c2c-megacity-engine-facts.md`, `wonder-rebalance.md`, `capstone-buff.md`,
  `replacement-chains.md`, `space-production-gap.md` (flat building yields are NOT multiplied by % modifiers).
- Engine source: `HorizonsDev\engine\c2c\Sources` (tag v44.BETA.8419 + our patches). The live engine is `rebuilt19b`
  (round 16 patch 16.1); later patch scripts live in `HorizonsDev\engine\apply_patches*.py` and
  `content\r1x\engine\`. Check whether a patch touched AI building valuation before relying on the base source.
- Round papers: `HorizonsDev\content\ROUNDnn_GUIDE.md`, `content\rNN\DECISIONS_*.md`, `BENCH_*.md`.
- The user starts a NEW game once the mod is done; old-save compatibility is secondary.

## Rules
- Do not send messages to the coordinator (`main`) while working; end your turn with a short final text (what you
  wrote, the headline numbers). Watch your own background jobs' end markers (`[exited with code N]`) instead of
  waiting for a notice.
- Every claim about the engine cites file + line. Every number in a report is reproducible from a script in `_work\`.
- Python 3.11 is on PATH (`python`). Paths with `Sid Meier's` break in Bash arguments; the mod is also at
  `C:\Users\jeffr\Downloads\Caveman2Cosmos` - use that.
