# Review of batch NK "the Clockwork Ark" (reviewer r14-rev-t1, 2026-12-06)

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_nk.py` own checks | 0 failures | 0 failures |
| `names_r14.py --batch NK` | 0 clashes | 0 clashes |
| `validate_r14.py` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r14.py check` | 0 PRICE / WEAK; capstone 1.07 (own investment), 0.86 counting copies | same - left for the decision-23 pass |

## 2. Against the plan

All 13 rows of `plan\thread_buildings_r14.tsv` (NK) present under their planned Types and techs. Technology rows 110 /
141 / 153 / 180 are the plan's; texts only. Oxford Electric Bell (1840, Industrial) on Reliability Engineering (Atomic)
is one era off and stays (decision 12); Future Library (2014) on Predictive Maintenance (Information), same era.

## 3. Facts and quotes (pages fetched by the reviewer)

Confirmed: both Feynman sentences verbatim in Appendix F of the Rogers Commission report (nasa.gov history copy); White
et al., Nature 2001 abstract (first sentence verbatim, as much as 75 percent toughness); W "Reliability engineering"
(AGREE 1950, report 4 June 1957, three recommendations, vacuum tubes in radar); Oxford Physics "Exhibit 1" (Walker,
professor 1839-1865, label in his hand "Set up in 1840", maybe 15 years older, sulphur, 4 mm sphere, about 2 Hz, Guinness,
muffled, cabinet near the main entrance); W "Silver Bridge" (15 December 1967, 46 dead, single eyebar, three or more
eyebars per link, crack undetectable by the inspection of the time); W "Future Library" (2014-2114, 1,000 trees in
Nordmarka, announced each autumn, handover ceremony in early summer, first manuscript 27 May 2015, Trust, City of Oslo,
wooden room at Deichman Bjorvika); W "Clock of the Long Now" (1989, five principles, Bronze Age tools, limits of
plausibility); W "Interstellar Probe (spacecraft)" (designed to last over 50 years).

Changed:
- Decision 19 (no living person): Future Library pedia "the Scottish artist Katie Paterson" -> "a Scottish artist",
  "Margaret Atwood" -> "a Canadian novelist"; Deep-Time pedia "the computer scientist Danny Hillis" -> "an American
  computer scientist"; Self-Healing quote attribution "White and colleagues, Nature, 2001" -> "Nature, 2001".
- Deep-Time quote (Hillis, Wired 1995, known only second-hand through Wikipedia, and a living person) replaced by a
  primary-document epigraph: "We are attempting to survive our time so we may live into yours." - Jimmy Carter (died
  2024), the message carried by the Voyager spacecraft, 1977 - verbatim from the American Presidency Project text of 29
  July 1977. Not used elsewhere in the mod (grepped).
- Feynman source lines now cite the primary report text instead of Wikiquote.

## 4. Text rules

ASCII, no percent sign, no ':' in Descriptions; Guinness named only as the record's keeper; the live World Wonder Clock
of the Long Now (BUILDING_10000_YEAR_CLOCK) is cited for its principles, not claimed. Extrapolations named as such
(Long-Life Foundry, Deep-Time Engineering).

## 5. Engine sense and balance

- Chains: Life Test Laboratory -> Prognostics Centre and Self-Healing Materials Works -> Long-Life Foundry
  (`ReplacementBuildings`); nothing requires a chain member. Capstone gate (2 Failure Analysis Labs + 2 Standards and
  Derating Offices) is never replaced; `bForceNoPrereqScaling` 1. Minor: the Oxford Bell's +1 research per Life Test
  Laboratory ends when the lab is replaced - acceptable, the bonus is small.
- Space: Self-Healing Materials Works and Long-Life Foundry are Earth + CISLUNAR + SOLAR_SYSTEM, inside the round-9 caps
  (no food, production 6 / 10, maintenance -5 / -15). `iHurryCostModifier` 100 as 12 live Earth-plus-space Horizons
  buildings. Both need power; no live space-capable building requires power, but core space buildings provide it
  (`BUILDING_CISLUNAR_ECONOMY`, `BUILDING_SOLAR_ECONOMY` have `bPower`), so they work in space cities that have them.
- Neighbours: Atomic REG at 1345 (+2 prod -5 percent maintenance; +3 research +1 health) beside live Atomic 1500-1900
  buildings; Stellar 10155 (+10 prod -15 percent) beside Dark-Farm-level Stellar buildings - not stronger.
- Wonders 47.0 / 42.3 (1.11 x) and 62.2 / 60.0 (1.04 x).

## 6. Art

Fixed: the Bridge Hospital icon (a red cross bandage = protected emblem) now a broad white bandage; the Self-Healing
Materials tech icon (a cracked slab with a golden seam, repeated by the works and the capstone seal) now burst capsules
along a crack; the Deep-Time Engineering tech icon (bronze gear and pendulum, the Millennial Workshop's silhouette) now a
lone long-lived probe with a gold disc.

## Coordinator ruling on power (2026-12-06)

Live space-allowed factories on neighbouring technologies do not require power: `BUILDING_FB5_DEEP_COLD_FOUNDRY`
(TECH_SUPERSTRONG_ALLOYS, the parent of Self-Healing Materials, +35 production, no power) and
`BUILDING_FB4_RUBBLE_PILE_SWARM_MINERS` (TECH_NANOROBOTICS, +20 production, no power). So `bPrereqPower` was dropped
from the Self-Healing Materials Works and the Long-Life Foundry (and "needs power" from their summaries) in `gen_nk.py`.
Re-run: own checks 0, ERRORS 0 WARNINGS 0, 0 clashes, 0 PRICE / WEAK; 4 power gates remain (Earth-only buildings).

## Open

- Capstone counting-copies ratio 0.86 (decision 25) - for the capstone pass.
- The author's note on bombard defence / trade route stand-ins: judged acceptable (small, and the text explains them).
