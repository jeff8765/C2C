# Review of batch LH (8 buildings, 2 National Wonders) - r15-rev-xml, 2026-12-06

## 1. Rebuild and checks

| check | before | after |
|---|---|---|
| `gen_lh.py` (own checks) | 0 failures; output reproduces byte for byte | 0 failures; GameText rewritten |
| `validate_r15.py staging\LH` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `cost_r15.py check` | 10 priced, 0 PRICE / WEAK | same |
| `names_r15.py --batch LH` | 0 clashes | 0 clashes |

## 2. Against the plan

All ten rows of `items_r15.tsv` present with the plan's Type, name, kind and technology (emit check). "Any city" =
Earth + cislunar + solar system (decision 10); "space city" = CISLUNAR + SOLAR_SYSTEM (Heliopause, Parallax).

## 3. Facts (pages fetched by me; scratch copies)

Confirmed: Remote Agent and its three simulated failures exactly as written (Wikipedia "Deep Space 1"); RFC 4838 /
5050 dates, UK-DMC 2008, Deep Impact (DINET) 2008 ("Interplanetary internet"); Voyager 1 heliopause 25 Aug 2012 at
121 AU, Voyager 2 5 Nov 2018, IBEX's unpredicted ribbon; both 2002 earthshine papers (arXiv abstracts: oxygen, ozone,
water; one red-edge signal "not conclusive", the other 4-10 percent "interpreted as" the red edge); EPOXI seven
wavebands, two one-day runs, "Alien Maps of an Ocean-Bearing World" (arXiv 0905.3742); New Horizons 2020 April 23 at
47.1 au (arXiv 2506.21666); Ames 1997, 100 mbar = 10 percent of Earth's air; Proxima flare x68; VLA 27 working dishes,
used for Voyager 2 at Neptune 1989; DSN "ability to array several antennas was incorporated ... for the Voyager 2
Neptune encounter, and extensively used for the Galileo mission" after its high-gain antenna failed; Kennedy 2006,
635 years, 1.4 percent.

Changed: Heliopause Observatory pedia "ringing as if it were about eighty times denser" (the gas WAS denser; the page
says an 80-fold increase in electron density) -> "ringing at a pitch that meant eighty times more electrons" (word
window 60-110 for a space building kept: 109).

Left as written: the Long Watch Receiver's "did something new on that scale" (arraying is older - Uranus 1986 - but the
DSN page credits the Neptune encounter, and "on that scale" holds); the dust ranges' numbers (Crossref abstracts the
author kept; not refetched - the author's src files hold them).

No living person named (LIVING list in the generator is checked by emit).

## 4. Text rules

ASCII, no percent sign, no colon in names, strategies one or two sentences without digits (emit + validator).

## 5. Engine sense and balance (value per 1,000 hammers, wonder_rebalance model; live neighbours from `nb_168_186.txt`)

| ours | live neighbour printed |
|---|---|
| Testbed 3.96 (171): +16 research +5 percent, espionage defence 10, education 6 | HZ_OPTICAL_CLOCK_NETWORK 5.6 (171): +20 +10 percent, education 8, needs power |
| Earthshine 5.12 (182): +35 +5 percent, education 8 | HZ_PULSAR_TIMING_ARRAY 5.9 (183): +30 +10 percent, education 10, power |
| Heliopause 5.09 (173, space): +30 +3 percent, 1 scientist | HZ_REGOLITH_BIOREACTOR 7.4 (173, space) |
| Parallax 5.57 (184, space): +60, 1 scientist | HZ_ANALOGUE_GRAVITY_LAB 7.4 (184, space): +65, 2 GP |
| Long Watch Receiver NW 5.38 (172) | HZ_ACADEMY_OF_ORBITAL_COOKERY NW 8.4 (171) |
| Wait Bureau NW 5.86 (184) | HZ_PLANETARY_GAZETTEER NW 8.8 (183) |

None stronger than its neighbour; no food, no population, no "+N from every X"; prices = house table (x1, NW x2).
Tags read by the engine: `iEspionageDefense` (`CvBuildingInfo.cpp` 2303), `iHealth` (2278); GP unit types
UNIT_SCIENTIST / UNIT_GREAT_ENGINEER exist. Gates: Long Watch Receiver needs a Custody Relay Node in the city
(`PrereqInCityBuildings`, construction only; neither obsoletes) - can be met. The Receiver's Python: `HzVoyages`
reads `D.RECEIVER = "BUILDING_HZ_LV_LONG_WATCH_RECEIVER"` by `CyPlayer.getBuildingCount` at payment (HzVoyages.py
803-805) - the Type matches; its XML effects stand alone. The Wait Bureau is read by nothing (plan: nothing).

## 6. Art

10 icon briefs, each shape + material + colour, no text or faces; silhouettes differ. No brief changed (no changed
ids; the Light Curve Works globe with oceans and continents is the EPOXI map of the Earth, true).

## Open

None.
