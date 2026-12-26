# Building raise (2026-12-13)

**Decision (user, 2026-12-13):** "buff the weak buildings and keep an eye on the strong ones but not change them absent
a compelling reason" - after the balance audit of 2026-12-12 (`content\audit\balance\BALANCE_AUDIT.md`).
Strong buildings: not changed, listed in `WATCHLIST.md` with what a playtest should look at.

**What it does.** 223 weak buildings of OUR content (Horizons + FutureBuildings) are raised to the MEDIAN value per
1,000 iCost of the core C2C buildings of their class and era (the audit's value model, which extends the wonder
rebalance's). Costs are unchanged (house cost rule). 468 values in 223 buildings; plan frozen in `raise_plan.json` /
`raise_plan.tsv` (one row per building: rule, value before / target / after, per 1000 before / after, the edits).

| rule (from the audit's fix proposal) | buildings | what |
|---|---|---|
| RAISE (FOR-SHOW) | 146 (89 ordinary, 35 WW, 22 NW) | own positive effects scaled (wonder_rebalance.scale rules: one factor, at most x6; percent to multiples of 5 and at most 3 x / +10; happiness / health / trade routes +3 / +3 / +2 at most; food kept <= 50, worker speed <= 100; per-citizen tags never raised), the rest filled with the main flat yield |
| FIX-NEGATIVE (NET-NEGATIVE) | 16 (14 ordinary, 2 WW) | first halved, toward zero, at least 1 left: positive crime / disease / air / water pollution sources, static flammability, unhealth below -1 (25 property values, 3 health values); then as RAISE |
| RETIRE-OR-MERGE (FOR-SHOW + DOMINATED) | 61 (59 ordinary, 1 NW, 1 WW) | the user chose to keep and buff them: raised as RAISE, then no raised building may stay DOMINATED (see below) |

Targets: `targets.tsv` = the 201 of the audit's `fix_proposal.tsv` of 2026-12-12 (frozen copy
`targets_audit_20261212.tsv`) plus 22 more that the audit of 2026-12-13 flags (its property model now samples the
operating window at 200 points instead of 10, which moved some buildings across the 25th percentile; 9 of the 201 are
no longer below it and are raised to the median anyway). Per building the rule of the newer audit wins.

**Fill (AI audit, content fix 16 - the AI's decisive build call sees production):** production when the building
already has production or is an industrial workplace by name (works, mill, factory, forge, plant, refinery, kiln,
mine, yard, ...; never for culture / religion buildings); otherwise by advisor as the wonder tool does (growth food,
science research, culture / religion culture, economy / military production, others gold). Result: 60 buildings got
production fill, 16 gold, 7 food, 4 culture, 1 research; 50 had their own effects scaled to the x6 limit first.

**Dominance.** After the raise every target is compared with every building of its class (the audit's DOMINATED
test: same or earlier column, no more requirements, cost <=, every benefit >= and total value >=) using the RAISED
values of the other targets. Where one still dominates, one flat yield / commerce is set one point above the
dominator's: the cheapest such step in value, first among the yields the building already has (and its fill yield),
a yield it lacks only when that costs more than 30 % of the target; never a new espionage. 13 buildings needed it (most
raised an own yield; 6 got culture they did not have). The installed game's audit shows 0 of the 223 dominated.

**Space-only buildings** keep round 9's rules (validate_r9.py R9-E1/E2/E3/E6, applied by round 11+ as R11-SPACE): no
food, flat commerce 40 / 60 / 90 and production 10 / 15 / 25 by era (Nanotech / Transhuman / Stellar; NW x2, World
Wonders x12 as the wonder rebalance set), happiness + health 4 / 5 / 5, percent modifiers 3 / 8 / 15 - never above
max(cap, what the building already had). 4 buildings stop at the caps below the median: Antimatter Bunkerage Depot
(68 %), Annihilation Safety Office (68 %), Habitat Cipher Bureau (74 %), Orbital Heritage Trust (65 %).

**Obsolete-on-arrival check (task item 4): no change.** The audit's two "likely" cases - Electric Bus Depot
(ObsoleteTech TECH_WORMHOLE_HIVEMIND) and Replicator Containment Facility (TECH_OMEGA_POINT) - name DISABLED
technologies (bDisable 1, removed by the Sol endgame redesign), which can never be researched: the buildings never go
obsolete. Core does the same (Bus Station names TECH_WORMHOLE_HIVEMIND). The audit now ignores disabled ObsoleteTechs
(all 71 core "likely" cases were the same false positive).

**Loaded state.** No target has a module merge entry or a bForceOverwrite entry (checked by `plan`), so each value is
written where it is defined: `staging\<B>\Modules\Horizons\Horizons_<B>_CIV4BuildingInfos.xml`, the same file in
`final\Assets\Modules\Horizons`, the round-14 mirror `content\r14\staging\<B>` (60 buildings; HZ\staging is synced
from it by `content\r14\tools\sync_staging_r14.py`) and, for the 13 FutureBuildings targets, the installed
`Assets\Modules\FutureBuildings\FutureBuildings*_CIV4BuildingInfos.xml` (none of them is in the three FutureBuildings
files that `final\` carries).

## Files and commands
    python tools\building_raise.py plan              refuses: the plan is frozen
    python tools\building_raise.py plan --force --revert   re-plan from the installed (raised) game: the old plan's
                                                     "before" values are put back in memory first (verified: same
                                                     before values and targets)
    python tools\building_raise.py apply <root> ...  staging / final / content\r14\staging / ..\Assets\Modules\FutureBuildings
    python tools\building_raise.py check <root> ...  exit 0 = every planned value is in place
- Backups of every touched file (originals): `HorizonsDev\backups\raise_20261213` (`FILES.txt`, 173 files). Revert =
  copy them back, then `python tools\integrate.py install` (game closed). A git snapshot of the whole mod was taken
  before the first edit: `C:\Users\jeffr\C2C-Backup`, commit f461262 "before building raise 2026-12-13".
- After regenerating a batch whose generator rewrites building values: `python tools\wonder_rebalance.py apply staging`
  first, then `python tools\building_raise.py apply staging` (+ `apply content\r14\staging` for round 14), before
  `assemble.py` (HorizonsDev README, "Rebuild after editing content"). 7 raised buildings are World Wonders of the
  wonder plan: `wonder_rebalance.py` reads raise_plan.json and accepts the raised values (superseded(), 2026-12-14),
  and `assemble.py` applies `building_raise.py` to final/ after the other balance plans.
- Uninstall note: the three FutureBuildings files that install replaces (3, 6, 10) are untouched; the 13 raised
  FutureBuildings buildings sit in files install does not manage, so an uninstall keeps them raised.

## Verification (2026-12-13)
- `check` on all four roots and on the installed `Assets\Modules`: 223 of 223 found, every value in place.
- Validators, touched batches before vs after (before = the backed-up files in a scratch copy): hz_validate (only
  reference-resolution errors of running the round-1-6 base outside its rounds, none about values), validate_r8 0 / 0,
  validate_r9 (BM, BI) no R9-E* line, validate_r11 74 + 40 errors before = after (identical sets, pre-existing),
  validate_r12 0, validate_r13 0, validate_r14 0.
- `integrate.py install` (7,828 files byte for byte) and `integrate.py check --deep`: exit 0.
- Audit of the installed game (`content\audit\balance\_work\audit_values.py --reload`), ours (2,963 buildable):
  FOR-SHOW 208 -> 0, NET-NEGATIVE 23 -> 0, DOMINATED 412 -> 355 (none of them raised), OVERPOWERED 79 -> 79,
  NEAR-DUPLICATE 87 -> 87; our median percentile among core peers 54 -> 55; the raised buildings sit at the 36th-100th
  percentile (median 52nd).
- In-game read-back (2026-12-13 10:15-10:22): bench run `raisecheck` (`bench\out\raisecheck`; a quickstart game,
  C2C_Sol Giant, no save loaded), scenario `bench\scenarios\raise_check.py` with `raise_check_plan.tsv`: **486 of 486
  planned values equal in the engine**, 223 buildings, 8,449 building infos loaded; the 25 property amounts have no
  Python getter (checked by `check` in the files instead). xml.log without errors or warnings, PythonErr.log empty
  (PythonErr2.log holds only the usual converter warnings), no fresh Xml_MissingTypes.log. Run from the Steam Mods
  path (bench.py finds the exe from its own path); settings restored, `bench.py finish` clean, the player's autosaves
  that the engine rotated were put back (11 present).
