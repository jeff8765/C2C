# Batch JH - "the Tide" (round 14 thread: the sea's level and its floor) - notes

Author `r14-th3`, 2026-12-05. Generator `_work\gen_jh.py` (ONE table; writes through `_work\emit_r14t.py`, the
shared form with JI and JP; never hand-edit the XML). Own checker `_work\verify_r14t.py JH`. Source pages (fetched
2026-12-05) in `_work\src\` (`_work\fetch2.py`).

## 1. The list

Technologies (texts only; rows are the plan's): TECH_HZ_TIDE_TABLES (Renaissance, col 67, cost_col 53),
TECH_HZ_HYDROGRAPHIC_SURVEY (Renaissance, col 80, cost_col 60), TECH_HZ_ECHO_SOUNDING (Atomic, col 106, cost_col 76),
TECH_HZ_SATELLITE_ALTIMETRY (Atomic, col 124, cost_col 85). No tech effects.

| Type | name | kind | tech | iCost | gates | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_TIDE_ALMANAC_PRINTER | Tide Almanac Printer | REG | Tide Tables | 440 | coastal | +1 gold, +1 research, +5 percent trade route yield, naval heal +3, education 1; obsolete at Hydrographic Survey into the Tidal Institute |
| BUILDING_HZ_HARBOUR_TIDE_POLE | Harbour Tide Pole | REG | Tide Tables | 440 | coastal | +2 gold; obsolete at Hydrographic Survey into the Harbour Datum Office |
| BUILDING_HZ_BAR_PILOTS_LOOKOUT | Bar Pilots' Lookout | REG | Tide Tables | 440 | coastal | +1 gold, +10 percent trade route yield, +5 percent foreign trade route yield |
| BUILDING_HZ_CHART_DEPOT | Chart Depot | REG | Hydrographic Survey | 580 | coastal | +2 research, sea units +2 xp, education 1 |
| BUILDING_HZ_SURVEY_SLOOP_YARD | Survey Sloop Yard | REG | Hydrographic Survey | 580 | coastal | +1 production, +10 percent sea unit production, sea units +1 xp |
| BUILDING_HZ_HARBOUR_DATUM_OFFICE | Harbour Datum Office | REG | Hydrographic Survey | 580 | coastal | +1 gold, +2 research, preparedness 2 |
| BUILDING_HZ_TIDAL_INSTITUTE | Tidal Institute | REG | Hydrographic Survey | 580 | coastal | +1 gold, +2 research, +10 percent trade route yield, education 2 |
| BUILDING_HZ_KELVIN_TIDE_PREDICTING_MACHINE | Kelvin Tide-Predicting Machine | WW | Hydrographic Survey | 3480 | coastal; pop 8; Tidal Institute | +2 gold, +4 research, +10 percent research, +10 percent trade route yield, every Tidal Institute +1 research, GP Scientist 2, education 3, tourism 2 |
| BUILDING_HZ_CAPSTONE_TIDE | Hydrographic Office | NW (capstone) | Hydrographic Survey | 1160 | 2 Chart Depots + 2 Harbour Datum Offices, bForceNoPrereqScaling | every Chart Depot +1 research; +1 gold, +1 research |
| BUILDING_HZ_ECHO_SOUNDING_SURVEY_BASE | Echo Sounding Survey Base | REG | Echo Sounding | 1130 | coastal | +1 gold, +4 research, sea units +2 xp, education 2 |
| BUILDING_HZ_STORM_SURGE_WARNING_CENTRE | Storm Surge Warning Centre | REG | Echo Sounding | 1130 | coastal | +1 research, +1 health, +1 happiness, preparedness 5 |
| BUILDING_HZ_ALTIMETRY_DATA_CENTRE | Altimetry Data Centre | REG | Satellite Altimetry | 1685 | Laboratory | +1 gold, +3 research, +10 percent research, education 3 |
| BUILDING_HZ_TOPEX_POSEIDON | TOPEX/Poseidon | WW | Satellite Altimetry | 10110 | pop 12; Altimetry Data Centre | +4 gold, +12 research, +15 percent research, +2 health, every Altimetry Data Centre +2 research, GP Scientist 3, education 6, tourism 3, preparedness 5 |

All 13 names claimed for JH (0 clashes). "Storm Surge Warning Centre" is distinct from the live "Storm Surge
Barrier"; "Chart Depot" from the live "Chart House".

## 2. Numbers and decisions

- `cost_r14.py check`: 13 ok, 0 PRICE / WEAK. Kelvin machine 19.5 against 14.2 (1.37 x), TOPEX/Poseidon 59.0 against
  53.0 (1.11 x); capstone 7.8 against 7.1 (ordinary prerequisites that never obsolete, at the capstone's own tech).
  Validator `ERRORS: 0  WARNINGS: 0`.
- Chains inside the thread: Tide Almanac Printer -> Tidal Institute; Harbour Tide Pole -> Harbour Datum Office (both at
  Hydrographic Survey). The live Tide Gauge Station (Oceanography) and Chart House (Map Projection) are left alone:
  both already retire into core ports / Modern Cartographer.
- Coastal gate = `bWater` (as the live Tide Gauge Station). `PROPERTY_HZ_PREPAREDNESS` (a live Horizons property,
  2-10 per turn on live buildings) stands for "flood warning".
- Plan phrases changed for cause: "fewer ships lost" (Almanac Printer) - naval healing (`HealUnitCombatTypes`
  HEALS_AS_NAVAL, the Tide Gauge Station's form); "cheaper exploration ships" (Survey Sloop Yard) - no units this round,
  so a +10 percent sea-unit production modifier on existing ships (`DomainProductionModifiers`, a live form);
  "+fishing yield", "cable and pipeline work cheaper" (Echo Base) and "+food from ocean plots" (Altimetry Data Centre) -
  no food gifts (brief) and no tag for cable work, so research, education and sea experience; "less flood damage" -
  preparedness, health and happiness.
- Decision 12: Kelvin machine 1872 sits at a Renaissance tech (the date is LATER than the tech, which the rule allows);
  TOPEX/Poseidon 1992 at an Atomic tech. Neither wonder is dated before its tech.
- Quotes: Galileo's 1632 remark on Kepler (an irony the pedia makes plain, since the Moon was right); two KJV verses as
  honest epigraphs from primary texts (the JI batch already uses Kelvin's 1883 "measure" line, so it is not repeated);
  Walter Munk (1917-2019) on TOPEX/Poseidon.

## 3. Coordinator

- Nothing to decide.

## 4. Sources (fetched 2026-12-05; files in `_work\src`)

- TECH_HZ_TIDE_TABLES: Wikipedia "Theory of tides" (Bede, Stevin 1608, Kepler 1609, Galileo 1616, Newton 1687),
  "Guillaume Brouscon" (Le Conquet, almanacs 1546), "Tide table" (standard ports, differences), "Discourse on the Tides".
  Quote: en.wikiquote.org "Galileo Galilei" (Dialogue, Fourth Day).
- TECH_HZ_HYDROGRAPHIC_SURVEY: "Hydrographic survey" (lead lines, sounding poles, three-point sextant fixes), "United
  Kingdom Hydrographic Office" (French Depot 1720, Dalrymple 1795 by order of George III, Quiberon Bay 1800, sales 1821,
  Beaufort tide tables 1833, 1,981 charts by 1855), "Alexander Dalrymple" (East India Company), "Tide-predicting
  machine" (harmonic analysis 1860s). Quote: Psalm 107:23-24 KJV, en.wikisource.org (`src\ws_kjv_Psalms.html`).
- TECH_HZ_ECHO_SOUNDING: "Echo sounding" (Behm patent 22 July 1913, 1924 first commercial set on a liner, 1.5 km/s),
  "German Meteor expedition" (1925-27, 67,000 soundings, Mid-Atlantic Ridge, Merz died 1926), "Hydrographic survey"
  (single-beam sounders 1930s). Quote: Job 38:16 KJV, en.wikisource.org (`src\ws_kjv_Job.html`).
- TECH_HZ_SATELLITE_ALTIMETRY: "Satellite altimetry" (Sputnik 1957 geodesy, radar altimeter principle, Jason 2001,
  2008, 2016), "Seasat" (27 June - 10 October 1978, first ocean remote-sensing satellite), "Geosat" (12 March 1985, US
  Navy, classified geodetic mission, declassified July 1995, bathymetry), "TOPEX/Poseidon". Quote: Walter Munk as
  quoted on the "TOPEX/Poseidon" page.
- BUILDING_HZ_TIDE_ALMANAC_PRINTER: "Guillaume Brouscon", "Tide table".
- BUILDING_HZ_HARBOUR_TIDE_POLE: "Tide gauge" (tide staffs until about 1830, Amsterdam record from 1700).
- BUILDING_HZ_BAR_PILOTS_LOOKOUT: "Maritime pilot" (definition, pilot boats, licensing and insurance required by
  harbour masters).
- BUILDING_HZ_CHART_DEPOT: "United Kingdom Hydrographic Office" (catalogue of 1795, sailing directions and notices,
  sales 1821, 64,000 copies to the navy by 1855), "Alexander Dalrymple" (1797 staff: three copper-plate engravers and a
  printer).
- BUILDING_HZ_SURVEY_SLOOP_YARD: "Sounding line" (Massey's sounding machine 1802, tallow arming), "United Kingdom
  Hydrographic Office" (HMS Beagle surveys, Darwin).
- BUILDING_HZ_HARBOUR_DATUM_OFFICE: "Tide gauge" (self-recording gauges with floats and stilling wells from about
  1830, sea-level rise), "Chart datum" (definition).
- BUILDING_HZ_TIDAL_INSTITUTE: "Tide-predicting machine" and "Theory of tides" (harmonic constants, Thomson 1860s,
  George Darwin's symbols, classified wartime predictions for D-Day and the Pacific).
- BUILDING_HZ_KELVIN_TIDE_PREDICTING_MACHINE: "Tide-predicting machine" (1872-73, Thomson with Edward Roberts and
  Alexander Lege, ten components, pulleys and cord, pen plot, 1876 and 1879 machines a year in about four hours, use
  into the 1960s-70s, Science Museum London).
- BUILDING_HZ_CAPSTONE_TIDE: "United Kingdom Hydrographic Office" (1720, 1795, 1819 Danish exchange), "Hydrographic
  office" (functions, IHO).
- BUILDING_HZ_ECHO_SOUNDING_SURVEY_BASE: "Hydrographic survey" (single-beam sounders 1930s, wire drag between two
  boats, introduced 1904), "Echo sounding".
- BUILDING_HZ_STORM_SURGE_WARNING_CENTRE: "North Sea flood of 1953" (31 January 1953, spring tide, more than 2,000
  dead on land, 1,836 Netherlands, 307 England, broadcasts ceased for the night, Delta Works), "Storm surge" (warning
  services in the Netherlands, Spain, the US and the UK).
- BUILDING_HZ_ALTIMETRY_DATA_CENTRE: "Satellite altimetry" (processing, laser ranging for orbits), "Geosat" (gravity
  of seamounts and trenches, bathymetry), "TOPEX/Poseidon" (uses: climate, hurricanes, fisheries, ship routing).
- BUILDING_HZ_TOPEX_POSEIDON: "TOPEX/Poseidon" (NASA and CNES, 10 August 1992 from Kourou, two altimeters one antenna,
  1,330 km, 95 percent of ice-free ocean to 3.3 cm, three-year plan and ten years of data, first global tide map, El
  Nino, heat storage, gravity field, stopped October 2005).
