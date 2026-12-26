# Batch ZU - round 14 "Cavalcade", Part III World Wonders, plan rows W6 (Nanotech + Transhuman) - r14-wonder-b, 2026-12-05

Generator `_work\gen_zu.py` (same writer as `ZS\_work\gen_zs.py`; Earth shape of `HZ\staging\PA`, space shape of
`HZ\staging\PH`: `iHurryCostModifier` 10000, `iAsset` 20, cost modifiers 2/0/1/3), own checks `_work\verify_zu.py`,
table `_work\table_zu.md`, art requests `art_ZU.tsv` (icon + splash per wonder). Files:
`Modules\Horizons\Horizons_ZU_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_ZU_CIV4GameText.xml`.

Checks (2026-12-05): `validate_r14.py` -> `ERRORS: 0  WARNINGS: 0` (three R11-SPACE notes: named-world categories LUNAR /
MARTIAN, allowed where the thing belongs to that world); `cost_r14.py check` -> 8 ok, 0 PRICE / WEAK; `names_r14.py
--batch ZU` -> 0 clashes (8 names claimed for ZU); `verify_zu.py` -> 0 faults (9 plan rows: 7 main written, Einstein
Telescope not written by decision 10, reserve Desertec written in its place; `plan\wonders_taken_by_threads.tsv` lists
none of them).

## The list

| Type | name | technology (col) | map | iCost | value ratio | one-line effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_GIBRALTAR_TUNNEL | Strait of Gibraltar Tunnel (proposal) | TECH_AUTOMATED_TRAFFIC (139) | Earth | 19470 | 1.27 | +2 trade routes, +25 percent trade, +50 percent foreign trade, gold 10, +1 happy; coast |
| BUILDING_HZ_MOON_VILLAGE | Moon Village (concept) | TECH_LUNAR_COLONIZATION (140) | LUNAR | 20310 | 1.22 | +2 happy, research 10, culture 10, 2 Envoy slots |
| BUILDING_HZ_INTERNATIONAL_LUNAR_RESEARCH_STATION | International Lunar Research Station (plan) | TECH_HZ_IN_SITU_RESOURCES (140) | LUNAR | 20310 | 1.21 | research 12, production 8, 2 Scientists, Great Scientist 2 |
| BUILDING_HZ_MARS_ICE_HOME | Mars Ice Home (study) | TECH_PLANETARY_COLONIZATION (141) | MARTIAN | 21150 | 1.09 | +3 health, +2 happy |
| BUILDING_HZ_NAUTILUS_X | Nautilus-X (concept) | TECH_HZ_SPIN_GRAVITY (144) | CISLUNAR + SOLAR_SYSTEM | 23850 | 1.09 | +3 health, 2 Doctor slots, research 10, Great Scientist 1 |
| BUILDING_HZ_TRANS_MEDITERRANEAN_SOLAR (was BUILDING_HZ_DESERTEC; renamed by the reviewer under DECISIONS_R14 14, see `_work\review_ZU.md`) | Trans-Mediterranean Solar Interconnection (study) | TECH_PHOTON_THERMODYNAMICS (145) | Earth | 24870 | 1.26 | bPower, production 12 +5 percent, gold 10, air pollution -15, Great Engineer 2; desert / dunes / scrub nearby |
| BUILDING_HZ_DRAGONFLY_TITAN_ROTORCRAFT | Dragonfly Titan Rotorcraft | TECH_HZ_OCEAN_WORLDS (153) | Earth | 30330 | 1.03 | research 65 +20 percent, culture 15, +2 happy, 3 Engineers, Great Engineer 3, space production +20 |
| BUILDING_HZ_NEPTUNE_ODYSSEY | Neptune Odyssey (concept) | TECH_KUIPER_BELT_EXPLORATION (154) | Earth | 31530 | 1.02 | research 70 +20 percent, culture 20, +2 happy, 2 Scientists, Great Scientist 3 |

All on the plan's live technology (no re-home); Nanotech columns 139-145, Transhuman 153-154; none `bGlobal` /
disabled. Ratios over the era medians (Nanotech 1.64, Transhuman 5.50) between 1.02 and 1.27. All effects LOCAL. Space
items: no food, percent effects none, no trade routes (ROUND9 caps; validator clean).

## Decisions and departures from the plan row

- Einstein Telescope dropped by DECISIONS_R14 10; the W6 reserve Desertec is written on the plan's tech (Photon
  Thermodynamics, col 145, flagged "loose" by the plan: concentrated solar is photon-to-heat conversion - kept).
- Proposals, plans and studies are named as such in the display name (plan's form) and the pedia names the proposing
  body and year: Spain-Morocco Declaration of Fez 1979 / SECEGSA 1981; ESA 2015 (the plan said 2016 - the fetched page
  says ESA endorsed the concept in 2015); CNSA-Roscosmos 2021; NASA Langley 2016; NASA 2011; TREC / Club of Rome 2003 and
  the 2009 initiative; APL for NASA (Neptune Odyssey, considered in the 2023-2032 Decadal Survey). Each pedia ends "In
  this game the ... is carried through / flies", so the built wonder is not passed off as history.
- Dragonfly is an approved NASA mission not yet flown: the text says "is to launch in July 2028".
- Map categories: Moon Village and ILRS LUNAR, Mars Ice Home MARTIAN, Nautilus-X orbital (CISLUNAR + SOLAR_SYSTEM, the
  PH form). Dragonfly and Neptune Odyssey are missions built and flown from Earth: Earth wonders (plan's "outer-system
  space-city help" -> `iSpaceProductionModifier` on Dragonfly only).
- Plan effects not taken: Gibraltar "connects two areas" (no tag); Mars Ice Home "growth" (no food / population gifts);
  Nautilus-X "cheaper space units" (no such building tag; Doctors instead - it was to be a hospital); Desertec "power to
  all cities on the continent" (`bAreaCleanPower` has no live use - local power instead).
- Living persons not named: the Nautilus-X engineers, ESA's Director General of 2017, the Desertec physicist (not
  verified dead), Dragonfly's principal investigator.

## Sources (fetched 2026-12-05; Wikipedia through its API unless stated)

| wonder | page | facts used | dropped / reworded |
|---|---|---|---|
| Gibraltar Tunnel | https://en.wikipedia.org/wiki/Strait_of_Gibraltar_Tunnel | proposed rail tunnel; would be longest railway and undersea tunnel; shortest crossing 14 km, 900 m deep; Declaration of Fez 16 June 1979 by the kings of Spain and Morocco; SECEGSA 1981, SNED; seabed surveys; about 65 km; up to 475 m below sea level at the Camarinal Sill; Punta Paloma near Tarifa to Cape Malabata near Tangier; car ferries | the plan's "1979-81 study" kept as Fez 1979 + SECEGSA 1981 |
| Moon Village | https://en.wikipedia.org/wiki/Moonbase (the plan's ESA URL now returns 404, fetched) | ESA endorsed the Moon Village concept in 2015; 2017 "an understanding, not a single facility", first step toward Mars, successor to the ISS; China and NASA interest; Moon Village Association, Vienna, November 2017 | plan's year 2016 -> 2015 |
| ILRS | https://en.wikipedia.org/wiki/International_Lunar_Research_Station | CNSA and Roscosmos; memorandum 9 March 2021; road map St Petersburg 16 June 2021; construction from 2031; super-heavy rockets in development; Chang'e 8 (2028) to test in-situ resource use; long-term autonomous operation, surface or orbit; "open to all interested countries" | plan's "lunar south pole" not in the fetched text - not claimed |
| Mars Ice Home | https://www.space.com/39760-mars-ice-home-concept-in-pictures.html and https://www.universetoday.com/articles/nasa-might-build-ice-house-mars (the plan's NASA URL returns 404, fetched; found by web search) | feasibility study at NASA Langley 2016 with two architecture offices; inflatable membrane / dome with a shell of water ice; radiation shield and structural support; CO2 layer from the Martian air as insulation; lightweight, deployed by simple robotics, filled before the crew; 1 m3 per day, 400 days to fill; water usable by the crew or as rocket fuel | "translucent, lets daylight in" (only in a search summary, not in a fetched page) - not claimed |
| Nautilus-X | https://en.wikipedia.org/wiki/Nautilus-X | January 2011, NASA Technology Applications Assessment Team; name expansion; 1-24 months, crew of six; centrifuge against microgravity; Lagrange point of Moon or Mars, stopover; inflatable modules; water and slush hydrogen tanks against radiation; emergency station and hospital; US$3.7 billion; never past drawings; cancelled for budget | engineers (living) not named |
| Desertec | https://en.wikipedia.org/wiki/Desertec | 1986 after Chernobyl, a German particle physicist: deserts receive in six hours more energy than humankind uses in a year; TREC founded 2003 by the Club of Rome and the National Energy Research Center Jordan; HVDC export to Europe; DLR studies 2004-2007 feasible; 2009 Foundation and industrial initiative, aim 15 percent of Europe's electricity; uncompetitive in the early 2010s, delays; pilot plants such as Noor Ouarzazate | the physicist not named |
| Dragonfly | https://en.wikipedia.org/wiki/Dragonfly_(Titan_space_probe) | Titan largest moon of Saturn; only extraterrestrial body with abundant complex carbon chemistry; water-ice surface, interior ocean, liquid hydrocarbons; proposed April 2017 by APL; selected 27 June 2019 as fourth New Frontiers mission; launch July 2028, arrival 2034; eight rotors; radioisotope power system; landing at Ahmakiq Undae SW of Selk; about three years, 20-30 sites, up to 115 km; first aircraft on Titan | - |
| Neptune Odyssey | https://en.wikipedia.org/wiki/Neptune_Odyssey | Voyager 2 flyby 25 August 1989, only visitor; orbiter concept, APL-led team for NASA; launch 2033, arrival 2049; atmospheric probe; retrograde orbit for Triton; Triton likely a captured Kuiper belt object and ocean world; 2023-2032 Decadal Survey chose the Uranus Orbiter and Probe | - |

## Open for the coordinator

- "Desertec" is also the name of a still-existing non-profit foundation (AGENT_RULES 7: no living companies as item
  names). The item is named for the concept, "(concept)" in the name; if the coordinator reads the rule strictly, the
  plan's second reserve (Atlantropa, 1928, TECH_PLANET_ENGINEERING) or a neutral name ("Desert Sun Concept") replaces it
  through the generator.
- Transhuman medians are high (5.50): Dragonfly and Neptune Odyssey carry large flat research (65 / 70) to reach them.
