# Replacement chains for our buildings (2026-11-18)

**Request (user's words):** "lots of buildings are eventually made obsolete and replaced by ancient customs and
similar buildings down the line. We should make sure our buildings are similarly replaced in the future. We'll need
to buff Ancient Customs and the other replacement buildings to incorporate their bonuses and effects to compensate."

**Engine (DLL source).** When a team learns a building's `ObsoleteTech`, every city loses that building and gets its
`ObsoletesToBuilding` free (CvTeam.cpp 4677). `ReplacementBuildings` switch a building off in a city that has the
replacement (CvCity.cpp 22319). Core replacement buildings carry about 1.32 x the SUM of what they absorb (median
over the 58 targets with >= 3 members; Ancient Customs 1.26), so our buildings' effects are added one to one.

**Steps.**
1. `python tools/replace_prep.py` -> `targets.tsv` (84 core replacement buildings: theme = sample members, the
   obsolete tech their members use) and `candidates.tsv` (our 535 Earth regular buildings with a technology; space-only
   buildings, wonders, national wonders and event / marker buildings are out).
2. `mapping.tsv` - one row per candidate: REPLACE (target + obsolete tech) / KEEP / EXISTING, method parent (the
   building retires with the core building it extends) or theme. Written by the design agent `replace-mapper`
   under the rules in its brief (KEEP anything a script, event, victory or religion checks; obsolete tech at least
   5 columns after the building's own tech; roughly core's replacement share per era).
3. `python tools/replace_apply.py plan` -> `plan.json` (our buildings: ObsoleteTech, ObsoletesToBuilding,
   ReplacementBuildings) and batch XR's file `staging/XR/Modules/Horizons/zDepend_Horizons_XR_CIV4BuildingInfos.xml`:
   complete `bForceOverwrite` definitions (precedent Pepper2000) of every target that absorbs something = the core
   entry + the module merge entries that load before it + the folded effects. `targets_report.tsv` lists value
   before / after per target.
4. `python tools/replace_apply.py apply staging final/Assets/Modules` (idempotent; `check` verifies), assemble or copy
   XR into final, `python tools/integrate.py install` (game closed).

**What is folded:** every numeric effect tag (yields, commerce, modifiers, happiness, health, great-people points,
specialists, keyed lists such as bonus happiness or unit experience, property sources). Not folded: identity, cost,
prerequisites, flags (`b*`), art, AI weights, limits, `FreeBuilding`, religion / corporation / victory tags,
`CommerceChangeDoubleTimes`; `iLineOfSight` takes the best value.

**Revert:** `python tools/integrate.py remove XR` takes the buffed definitions out (the core ones return); our
buildings' edits sit in their own batches' staging files - restore them from `HorizonsDev/backups/replace_20261118`.
