# Review of batch JC (round 11) - reviewer r11-rev-m1, 2026-11-28

Rulings: DECISIONS_R11 15 (JC accepted; headquarters keep `iCost -1`, founded by a Great Person as round 8).
`TECH_PLAN_R11.final` did not exist; the plan now places Postal Reform (x92) and Submarine Cables (x93), so all nine
firms price from plan / live columns (no PROVISIONAL line left). All changes in `_work\gen_jc.py`, marked.

## 1. Rebuild and re-check (last lines)

| check | before (author's notes) | after |
|---|---|---|
| `validate_r11.py staging\JC` | `ERRORS: 5  WARNINGS: 13` (5 x "iCost -1 breaks the mod cost table" on HQs) | `ERRORS: 0  WARNINGS: 7` - the tools engineer has added the never-built suppression; the 7 warnings are "World Wonder without MovieDefineTag" on HQs (live HQs have no splash either; round 8's `no_movie_ok`) |
| `names_r11.py --batch JC` | 0 clashes | 0 clashes (the two new display names checked free) |
| `_work\verify_jc.py` | 0 errors | `9 corporations, 18 buildings, 9 units, 5 merge entries, 99 texts - 0 errors` |

## 2. The resource table, re-derived from the XML (my script `scratchpad\jc_res.py`)

Read with ElementTree every `*CorporationInfo*.xml` under `Assets\XML`, `Assets\Modules` and every `staging\*`
(core 23, FC 8 installed + its staged copy, JC 9 = 40 Types; FC's staged copies are the same Types as installed):

| JC firm | TGA | PrereqBonuses | shared with any other corporation |
|---|---|---|---|
| Peruzzi Company | 31 | Wool, Grains | none |
| Levant Company | 32 | Dried Fruit, Silk Fibers, Cotton Fibers | none (raw Silk / Cotton are EmpCloth's, EWTrade's, Fashion's - different Types) |
| Canton Cohong | 33 | Porcelain, Silver Ingots | none (Silver ORE is Mining Inc's / Jewelers') |
| Regie des Poudres | 34 | Nitre (TR), Charcoal | none (Sulphur is Ultimate Soldiers') |
| Russell, Majors and Waddell | 35 | Saddles, Paper | none (Horse is MileHigh's / Adventure's) |
| Atlantic Telegraph Company | 36 | Copper Wires, Newspapers | none (Copper ORE is Construction's / Mining Inc's) |
| Geostationary Relay Company | 37 | Transistors, Geostationary Arc | none |
| Asteroid Prospecting Company | 38 | Metallic Asteroid, Carbonaceous Asteroid, Minimoon | none |
| Cycler Lines | 39 | Low-Energy Corridor, Lagrange Point | none |

No JC resource is used by any live or other staged corporation, and no two JC firms share one - the author's claim
holds. `iTGAIndex`: 0-30 used by core + FC, JC 31-39 contiguous, no gap, no duplicate.

## 3. Names - every company defunct under the name used

- **Pony Express - RENAMED.** A living courier company trades under the name "Pony Express" today (Russia, founded
  in the 1990s), so the brief's test fails. Display name now **"Russell, Majors and Waddell"** - the freight firm that
  ran the express (both of the author's sources name it), failed in the 1860s and no longer exists. The executive
  "Pony Express Rider" -> **"Express Rider"**. Types unchanged (`CORPORATION_HZ_PONY_EXPRESS`,
  `UNIT_HZ_PONY_EXPRESS_RIDER`). The pedias still tell the history of the Pony Express by name (history, not an item
  name). The HQ "Patee House" is a historic building (a museum today) - kept as a building name.
- Kept, as historical names of bodies that no longer exist under them: Peruzzi Company (bankrupt 1345), Levant
  Company (dissolved by act of Parliament 1825), Canton Cohong (abolished by the Treaty of Nanking 1842), Regie des
  Poudres (the regie of 1775; the state powder monopoly ended 1970-71, its successors trade under other names),
  Atlantic Telegraph Company (merged into the Anglo-American Telegraph Company in the 1870s). I know of no living
  company trading under any of these five names; the web search allowance is spent and my two page-fetch helpers'
  reports did not reach me, so this rests on the reviewer's knowledge - the bench / coordinator may want one search.
- The three space firms carry descriptive names (Geostationary Relay Company, Asteroid Prospecting Company, Cycler
  Lines); the 2012-13 asteroid-mining start-ups stay unnamed.

## 4. Texts

- Canton Cohong: the opium trade's cost was told only as a turn of the silver flow. Added: "smuggled in against the
  emperors' bans, the drug spread addiction across China" before the First Opium War sentence (a sober statement of
  the trade's harm; the Levant and Peruzzi stories carry no colonial trade). Trimmed "and paid the duties to the
  state" to keep the pedia at 156 words.
- Cycler Lines: "Walter M. Hollister" removed (whether he is living could not be checked - AGENT_RULES 9); the text now
  says "Such orbits between Earth and Venus were studied in 1969".
- Facts against the author's fetched sources (`_work\factcheck_JC.md`): every date and figure in the texts is on a
  fetched page; where pages disagreed the texts avoid the figure (Cohong 1738 / 1760, ATC formed October / November
  1856, merger 1870 / 1873, telegraph link 24 / 26 October 1861, 1,800 / 1,900 miles). W-only facts are listed there.
- Museum tone for the powder service (no process beyond "saltpetre, charcoal and sulphur"); ASCII (the accent of
  Regie is `&#233;`); no percent sign except "three percent" spelled out.

## 5. Engine sense

- Headquarters: nine `<iCost>-1</iCost>` (decision 15), each `FoundsCorporation`, founded by the Great Persons'
  merge entries (`zDepend_Horizons_JC_CIV4UnitInfos.xml`: Type + Buildings + restated FormationType; lists unite with
  FC's). Offices and executives priced by the house rule at the technology's cost_col (verify_jc).
- Effects inside the live range (Hansa / VOC / Clean Room / FC's Stellar firms); the Regie's +10 military production
  is city-local (`applyCorporationModifiers`), below Ultimate Soldiers' 15. Space-firm upkeep 3.6-4.1 gold at size 10,
  48-55 at 340 citizens (FC cap 70). No ObsoleteTech.
- No religion-founding technology is used.

## 6. To re-run after `TECH_PLAN_R11.final`

`python _work\gen_jc.py` (a FALLBACK line means the plan dropped Postal Reform -> Railroad or Submarine Cables ->
Telegraph; then check that Copper Wires' trade technology still comes no later than the HQ's), `python
_work\verify_jc.py`, `names_r11.py --batch JC`, `validate_r11.py staging\JC`.

## 7. Open

- Bench (notes 7.4): a Great General founding an HQ by merge, the Regie's military production modifier, the space
  executives.
- Glyph cells TGA 31-39 must be painted at install (decision 16).
