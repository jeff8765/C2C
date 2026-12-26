# Wonder rebalance (2026-11-18)

**Request (user's words):** "increase the wonders to era equivalent in power for all eras" (after reporting that
Olduvai Gorge costs almost 15 x a Rock Gatherer but gives only 2 hammers). Language civics: keep as they are.

**What it does.** Every World Wonder of OUR content (Horizons + FutureBuildings; ordinary buildable wonders - not
culture-unit buildings, Wonder-of-Nature markers, event trophies or destiny / victory buildings) whose value per
1,000 hammers is below the MEDIAN of the core C2C World Wonders of its era is raised to that median. Costs are
unchanged (they follow the house cost rule). Wonders already at or above the median are untouched.
Result of the frozen plan: 200 of 444 wonders raised (`wonder_plan.tsv`), 960 values written.

**Files.**
- `tools/wonder_rebalance.py` - `plan` (refuses to overwrite the frozen plan; `--force` only against an
  un-rebalanced game), `apply <roots>` (idempotent: writes a value only where the file still holds the plan's
  "before" value), `check <roots>`.
- `era_targets.tsv` - core median / quartiles per era; `wonder_values.tsv` - every wonder's modelled value and its
  parts; `wonder_plan.json` / `.tsv` - the edits (tag, before, after).
- Backup of every touched file (staging, final, installed): `HorizonsDev/backups/wonder_rebalance_20261118`
  (`FILES.txt` lists them). Revert = copy them back, then `python tools/integrate.py install` (game closed).

**The model** (yield equivalents per turn, era-aware): flat yields / commerce at weights F 1.0, H 1.1, C 0.8 / gold
0.8, research 1.0, culture 0.6, espionage 0.4; percent modifiers against a typical city's base output of the era;
empire-wide effects x 10 cities x 0.7; happiness / health, great-people points, specialists, trade routes, defence,
properties, free buildings (clipped), per-citizen effects (at 300 citizens for space-only wonders). A screening
model, not a simulation: effects it cannot see (scripts, unit effects) count 0 on both sides.

**Scaling rules.** A wonder's own positive effects are multiplied by one factor (bisection, at most x6, rounded;
percentages to multiples of 5 and at most 3 x their old value; happiness / health / trade routes capped at +3 / +1
/ +2; food kept <= 50 %, worker speed <= 100 %); per-citizen effects are never raised. What the factor cannot reach
is filled with the wonder's main flat yield by advisor. Space-only wonders keep round 9's structural rules: no food,
percent <= 15 in the city / <= 3 empire-wide, trade routes <= +1. `tools/validate_r9.py` R9-E1 / E2: a World Wonder's
flat commerce / production may now reach 12 x an ordinary building (was 4 x).

**After regenerating a batch** whose generator rewrites building values: `python tools/wonder_rebalance.py apply
staging` before `assemble.py`.
