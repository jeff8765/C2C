# Batch NK - "the Clockwork Ark" (round 14 thread: things built to last) - notes

Author `r14-th8`, 2026-12-05. Generator `_work\gen_nk.py` (THE table) + `_work\emit_r14t.py` (writer and own checks,
identical copy in NF NH NK). Outputs: `Modules\Horizons\Horizons_NK_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_NK_CIV4GameText.xml`, `techs_NK.tsv`, `_work\art_NK.tsv` (4 tech icons, 13
building icons, 3 splashes). Sources under `_work\src`.

Checks (2026-12-05): own checks 0 failures; `cost_r14.py check` 0 PRICE / WEAK; `validate_r14.py` ERRORS 0 WARNINGS 0;
`names_r14.py --batch NK` 0 clashes.

## 1. The list

| Type | name | kind | tech | iCost | effect | gates / chain |
|---|---|---|---|---|---|---|
| BUILDING_HZ_LIFE_TEST_LABORATORY | Life Test Laboratory | REG | Reliability Eng. (Atomic) | 1345 | +2 prod, -5 pct maintenance | power; replaced by Prognostics Centre |
| BUILDING_HZ_FAILURE_ANALYSIS_LABORATORY | Failure Analysis Laboratory | REG | Reliability Eng. | 1345 | +3 research, +1 health, education 2 | - |
| BUILDING_HZ_ENVIRONMENTAL_TEST_CHAMBER | Environmental Test Chamber | REG | Reliability Eng. | 1345 | +2 research, +10 pct air unit production | power |
| BUILDING_HZ_STANDARDS_AND_DERATING_OFFICE | Standards and Derating Office | REG | Reliability Eng. | 1345 | +1 gold, -10 pct maintenance | - |
| BUILDING_HZ_OXFORD_ELECTRIC_BELL | Oxford Electric Bell | WW | Reliability Eng. | 8070 | +8 research, +4 culture, +5 pct research, +2 happy, -10 pct maint, LTL / FAL +1 research each, GS 2, education 6 | pop 8, Failure Analysis Lab in city |
| BUILDING_HZ_PROGNOSTICS_CENTRE | Prognostics Centre | REG | Predictive Maint. (Information) | 2865 | +4 prod, +2 research, -10 pct maintenance | power (upgrades from LTL) |
| BUILDING_HZ_SENSOR_RETROFIT_WORKS | Sensor Retrofit Works | REG | Predictive Maint. | 2865 | +5 prod | power |
| BUILDING_HZ_FUTURE_LIBRARY | Future Library | WW | Predictive Maint. | 17190 | +25 culture, +5 research, +10 pct culture, +3 happy, Great Artist 3, education 4 | pop 10, Library in city |
| BUILDING_HZ_SELF_HEALING_MATERIALS_WORKS | Self-Healing Materials Works | REG, Earth + space | Self-Healing Mat. (Nanotech) | 4145 | +6 prod, -5 pct maintenance, +10 bombard defence | power; replaced by Long-Life Foundry |
| BUILDING_HZ_BRIDGE_HOSPITAL | Bridge Hospital | REG | Self-Healing Mat. | 4145 | +4 gold, +10 pct trade route yield | - |
| BUILDING_HZ_CAPSTONE_CLOCKWORK_ARK | Institute of Reliability | NW (capstone) | Self-Healing Mat. | 8290 | FAL +1 research, SDO +1 gold each; +6 research, -10 pct maint, GE 1, education 6 | 2 FAL + 2 SDO, bForceNoPrereqScaling 1 |
| BUILDING_HZ_MILLENNIAL_WORKSHOP | Millennial Workshop | REG | Deep-Time Eng. (Stellar) | 10155 | +5 prod, +6 culture, 1 Engineer | - |
| BUILDING_HZ_LONG_LIFE_FOUNDRY | Long-Life Foundry | REG, Earth + space | Deep-Time Eng. | 10155 | +10 prod, -15 pct maintenance | power (upgrades from SHMW) |

## 2. Decisions

- **Decision 12:** Oxford Electric Bell (1840, Industrial) on Reliability Engineering (Atomic) is one era earlier - stays
  on its thread technology. Future Library (2014, Information) on Predictive Maintenance (Information) - same era.
- **Chains:** Life Test Laboratory -> Prognostics Centre; Self-Healing Materials Works -> Long-Life Foundry, by
  `ReplacementBuildings` (no ObsoleteTech). No building requires a chain member. Capstone prerequisites (FAL, SDO) are
  never replaced.
- **Space:** the two "everywhere" buildings (EARTH + CISLUNAR + SOLAR_SYSTEM) stay inside the round-9 caps of their era
  anyway: SHMW (Nanotech) prod 6 <= 10, maintenance -5 (cap -5); Long-Life Foundry (Stellar) prod 10 <= 25, maintenance
  -15 (cap -15); no food, no per-citizen effects, no specialists, no percent yield modifier. The plan's "-maintenance
  in space cities" for the foundry is therefore a flat -15 everywhere.
- **Plan effects changed:** Failure Analysis Lab "fewer accidents" became +1 health (no accident tag); SHMW "buildings
  resist damage" = iBombardDefense 10; Bridge Hospital "+trade" = iTradeRouteModifier 10 + gold. Environmental Test
  Chamber "cheaper spacecraft" = air-unit production only (there is no space domain).
- **Advisor:** ADVISOR_PRODUCTION does not exist; production buildings and techs use ADVISOR_ECONOMY.
- **Strength:** Oxford Bell 47.0 vs 42.3 (1.11 x), Future Library 62.2 vs 60.0 (1.04 x), capstone 29.0 vs 20.4 - all
  local effects. The live World Wonder BUILDING_10000_YEAR_CLOCK (Clock of the Long Now) already exists, so no wonder
  of this thread claims the clock; the Deep-Time texts cite its published principles only.
- **Emitter fix (all three batches):** `domain_prod` now writes `iProductionModifier` (the live tag); NF and NH
  regenerated unchanged in content (neither uses it) and re-checked: 0 errors.

## 3. Sources (fetched 2026-12-05; files in `_work\src`)

- AGREE (DoD 1950, report 4 June 1957, three recommendations), vacuum tubes in radar, 1960s MIL-STD-781 testing:
  Wikipedia "Reliability engineering". Bathtub curve: Wikipedia "Bathtub curve". Derating (prolong life; buildings and
  aircraft): Wikipedia "Derating".
- Feynman quotes (Reliability Engineering, Predictive Maintenance): Rogers Commission Appendix F, 6 June 1986, Wikiquote
  "Richard Feynman" (`src\wq_Richard_Feynman.wiki`); neither is used elsewhere in the mod (grepped).
- Predictive maintenance (condition vs average life; cost-effective timing; machine learning): Wikipedia "Predictive
  maintenance". Remaining useful life, prognostics and health management, damage-model and data-driven strategies:
  Wikipedia "Prognostics".
- Silver Bridge (15 December 1967, 46 dead, single eyebar, "three or more eyebars per link"): Wikipedia "Silver Bridge"
  (citing NTSB 1970).
- Thermal vacuum chambers, spacecraft under simulated space, Johnson Space Center: Wikipedia "Thermal vacuum chamber".
- Oxford Electric Bell: Oxford Physics "Exhibit 1 - The Clarendon Dry Pile" (`src\oxphys_bell_html`: Robert Walker,
  label "Set up in 1840", maybe 15 years older, sulphur-coated piles, 4 mm sphere, about 2 Hz, of the order of 10 billion
  rings, Guinness "world's most durable battery", muffled, display cabinet near the Clarendon entrance); Wikipedia
  "Oxford Electric Bell".
- Future Library: Wikipedia "Future Library" (2014-2114, Framtidsbiblioteket, 1,000 trees in Nordmarka, Atwood
  handed over 27 May 2015, Future Library Trust, City of Oslo, Deichman Bjorvika room) and "Katie Paterson".
- Self-healing polymer: White et al., Nature 409 (2001), PMID 11236987 (abstract: microencapsulated healing agent,
  embedded catalyst, up to 75 percent toughness recovery); microvascular networks: Toohey et al. 2007 (cited in
  Wikipedia "Self-healing material"); bacterial spores and calcium carbonate in concrete, Roman concrete (Jackson et
  al. PNAS 2014): Wikipedia "Self-healing concrete". The plan's "self-healing concrete (2006)" / Jonkers date was not
  found on a fetched page - the texts give no date or name for it.
- Clock of the Long Now (conceived 1989, prototype running 31 December 1999, the five principles, 10,000 years "within
  the limits of plausibility", Hillis quote from Wired Scenarios 1995): Wikipedia "Clock of the Long Now".
- Interstellar Probe (APL study for NASA, designed to last over 50 years): Wikipedia "Interstellar Probe (spacecraft)".

## 4. Doubts / for the coordinator

- "Metals that mend radiation damage" (plan) left out: no fetched source.
- The Future Library pedia names living people (Katie Paterson as the artist, Margaret Atwood as first author) as
  history; the wonder's name is the artwork's own.
- Bombard defence and trade route modifier on ordinary buildings are small; the coordinator may prefer other stand-ins.
