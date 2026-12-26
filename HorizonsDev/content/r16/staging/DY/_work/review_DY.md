# Review of batch DY (round 16 "Sunward") - r16-rev-x, 2026-12-08

Validator before `ERRORS: 0  WARNINGS: 0`, after the same (nothing changed in DY).

## The Keystone and the victory threshold

| claim | verdict | source (rebuilt18) |
|---|---|---|
| the win needs the Coordinator AND the Keystone | PROVEN: `CvGame::isVictoryValid`-path loops over EVERY building and refuses the victory while any building's threshold for it exceeds the team's count (`getVictoryThreshold(eVictory) > GET_TEAM(eTeam).getBuildingCount(..)`) | CvGame.cpp 7500-7510 |
| the tag is read as written | PROVEN: `SetVariableListTagPair(&m_piVictoryThreshold, L"VictoryThresholds", ..)`; same shape as the live round-8 Concord markers (Horizons_DC, played) | CvBuildingInfo.cpp 3314 |
| the team count follows a given building | PROVEN: `handleBuildingCounts` changes the team count with every set-up / recalculation of a city building | CvCity.cpp 14401-14405 |
| "a threshold everyone meets at once" | NO: the Keystone is iCost -1 (never constructible), given once by Python to one human capital. Its holder still needs the Coordinator | XML + PYTHON_SPEC (Python side is r16-rev-py's) |
| nothing in live Python grants VICTORY_DYSON_SWARM by itself | PROVEN by grep: only HzCrescendoData names it (destiny report, EXTRA_DESTINIES) - the engine decides the win | Assets\Python |
| Keystone can stand in any capital | YES: Earth + seven space map categories (`isValidBuildingLocation` checks them, CvCity.cpp) | |

## The two sparse cost entries

Spot-checked R16_TOOLS section C in the source: tech `iCost` read default 0 (CvInfos.cpp 1421), copied only when 0
(1590); building `iCost` read default -1 (CvBuildingInfo.cpp 2234), copied only when -1 (3474); the Coordinator's
VictoryThresholds are copied while the merge entry has none (4353-4359). Files are `zDepend_` (load after Pepper2000 /
core). Nothing lost. Removal = delete the two files.

## Texts

Pedia: Kardashev 1964 Type II; "more than two billion times the sunlight that falls on the Earth" = 1 / 4.5e-10 =
2.2e9 (checked). Strategy names nine tenths / a quarter (from constants). Sound.

## Open

- Design only, not a fault: the Strategy text omits "once no berth is open, the largest share is enough" (the page
  and hint carry it). Left.
- Bench: Coordinator alone does not win; Keystone alone does not win; both win (plan M).
