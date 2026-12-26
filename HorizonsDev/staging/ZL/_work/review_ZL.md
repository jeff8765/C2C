# Review of batch ZL (round 14, infill F4 Atomic) - reviewer r14-rev-f, 2026-12-05

Read as a stranger, after REVIEW_BRIEF_R14 / AGENT_RULES_R14 / DECISIONS_R14 (all) / ROUND14_GUIDE / AUTHOR_BRIEF_R14 /
R14_TOOLS A / PRIMER_R11 3, 4.0, 4.1, 5, 8 / REVIEW_BRIEF_R11 / notes_ZL.md.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zl.py` | 40 buildings | 39 buildings (Transistor Plant dropped) |
| `names_r14.py --batch ZL` | 0 clashes | 0 clashes (claim of `BUILDING_HZ_TRANSISTOR_PLANT` released) |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_zl.py ZL F4` | VERIFY ERRORS 0 | VERIFY ERRORS 0 (the dropped row is printed as `dropped plan row`, new `DROPPED` table in the generator) |

## 2. Against the plan

All 40 F4 rows of `plan\infill_r14.tsv` were there, each on the plan's technology (columns 102-119, live, not bGlobal).
One is now dropped for cause (below). Price = house rule at cost_col for every item.

## 3. Duplicates of live buildings (grep of every function in `names_existing_r14.tsv`, `_work\rev_dupes.py`)

| new | live building of the same function | verdict / change |
|---|---|---|
| Transistor Plant (col 114, needs Factory, +3 prod +2 research, retires into EMD at Nanoelectronics) | core **Factory (Transistors)** (TECH_ELECTRONICS col 100: needs a Factory, makes the Transistors resource, retires into EMD at Nanoelectronics) | the same thing under another name, 14 columns later. No distinct 1950s solid-state function was free (zone refining and crystal pulling are the live Crystal Growth Laboratory's text, transistor radios = core Factory (Radios)). **Dropped**; claim released; `DROPPED` entry in `gen_zl.py`, verifier taught to report it |
| Lunar Sample Laboratory (col 117) | P2K **Moon Rock Lab** (national wonder, TECH_LUNAR_EXPLORATION col 111, -10 gold +40 research, gives BONUS_MOON_ROCKS) = the national collection | **Re-cast** as the city laboratory that receives loaned samples: gate `Bonus BONUS_MOON_ROCKS` added (TechCityTrade Lunar Exploration, col 111 < 117), text rewritten on the sample-loan system (source below) |
| Assisted Conception Unit (col 119, IVF) | core **Fertility Clinic** (TECH_GENETIC_BIOCHEMISTRY col 125, needs a Stem Cell Lab and Computers) | the early form of the same service: **`ReplacementBuildings` BUILDING_FERTILITY_CLINIC** (no ObsoleteTech, no free grant; engine `CvCity.cpp` 2967 / 20556: replaced while the clinic stands). Emit learned a `repl` field |
| Air Quality Monitoring Station | live **Smog Control Board**, same tech, same two lines (health, air pollution) | made its add-on: `PrereqInCityBuildings BUILDING_HZ_SMOG_CONTROL_BOARD` (never obsolete, construction-only gate) |
| Exit Poll Centre | live **Polling Institute**, same tech, same lines (happiness, gold) and more | made its add-on: `PrereqInCityBuildings BUILDING_HZ_POLLING_INSTITUTE` (never obsolete) |
| Cyclotron Laboratory | core Accelerator (TECH_LASER col 107) | kept: the text and the health line are about medical isotopes; overlap noted |
| Coronagraph Station | live Solar Tower Telescope (same tech, Observatory gate) | kept: another instrument, lighter; HZ Lyot Coronagraph Telescope (Nanotech) is an exoplanet instrument in space |
| Fishery Patrol Base | core Coast Guard Station (col 99, sea XP 5, crime) | kept: fishing enforcement and food are its own |
| Strategic Studies Institute | core Think Tank (col 130, Technocracy only) | kept |
| Rocket Test Stand | live Propellant Casting Plant (same tech, the same two percent lines, larger) | kept as the author weighed it (lighter; a different facility); noted |
| Household Survey Office | live National Accounts Bureau (same tech, also -5 percent maintenance) | kept (lighter; the core National Census is a census, not a sample survey) |

No duplicate found for the other 28 (grep terms per item in this review's commands: rehearsal, drip / irrigation, dune,
seismic, core / drill, network operations, freight / cargo, catering, genetic, primate, traffic control, street light,
offshore / platform, balloon, survey, coastal / beach, diamond, olympic / athlete, surgery, lunar / moon rock, planetary
image, rescue, mangrove / oyster / reef, consumer / advice, roof / albedo, cloud, poll, rocket, fertility, imaging,
ergonomics).

## 4. Strength against the neighbours

Read every entry against `neigh_F4.txt` (the live building of the tech, printed by the author) and the core neighbours
above: every item carries at most what its neighbour does (author's table section 2 holds); no food or population gift
(flat +1 / +2 food only on farms and sea buildings, as Seed Bank / Fisheries Quota Board); every percent line is city-local
and has live precedents. Substitutes (PROPERTY_HZ_PREPAREDNESS for quake / storm / mine safety; health / happiness for
"growth"; research only for cloud brightening, no global-warming property is live) stand - no closer tag exists.

## 5. Obsolescence and lock-outs

- Chip Packaging Plant now retires as its gate building, the Photomask Shop, does: ObsoleteTech TECH_NANOELECTRONICS (col
  143) -> ObsoletesToBuilding / ReplacementBuildings Electronics Manufacturing District.
- Airport add-ons (Air Freight Terminal, Catering Kitchen, Area Control Centre): the live Air Mail Service and Aerodrome
  Control Tower retire into the Commercial Airport, which also REPLACES them - i.e. they cannot stand in a city with a
  Commercial Airport (TECH_ADVANCED_AVIATION). Not copied: that would make ours unbuildable in exactly the big airport
  cities; they never obsolete (as most neighbours of this era: Seismograph Station, Sequencing Centre, Smog Control Board).
- Sodium Street Lighting -> LED Street Lighting at col 136; Street Lanterns gate is construction-only and never replaced.
- Construction gates on Observatory / University are the live neighbours' own (Solar Tower Telescope, Experimental Games
  Laboratory). Nothing requires a building that is replaced before the requiring item's column.

## 6. Facts (saved sources `_work\src\`, my extracts `_work\rev_facts_1.out`; new source `_work\src_rev\`)

Checked in the saved pages: drip (1st century BCE Fan Shengzhi shu; Blass 1959; Hatzerim 1964; Arava saline), Shapotou
(Tengger, Yellow River, Baotou-Lanzhou, 1950s, fruit and vines), Northridge 1994, DSDP 1968-1983 + three repositories +
sea-floor spreading, NOC 1962 / 1977, cyclotron (1929-30, 2 January 1931, patent 1932, Nobel 1939, about 1,500,
F-18), Handley Page October 1919, Kyoto PRI at Inuyama / Barbados, 22 ARTCCs, sodium around 1920, offshore 1970s /
14,000 t, Lyot 1931 / Meudon / Pic du Midi / 1938 film, Piccard 16,201 m, Fitts and Jones 1947 / Murrell / Admiralty
1949, Quad 1956 / wiping 1960s-70s, ASEA 16 February 1953 / Hall 16 December 1954 / 15 February 1955, Olympic Village
1924 / 1932 / 2,000 / Helsinki 1952, Gillies Aldershot / Sidcup June 1917 / 11,000 on 5,000, Apollo 382 kg / 2,200 /
1979, RPIF 1977 / public, mine rescue 1881 / 1908 / 1911, oyster keystone, Citizens Advice 4 September 1939, IPCC roofs,
Latham 1990 / Salter / reef tests 2024, exit poll Denver 1940s / van Dam 15 February 1967 / Mitofsky, IVF Royton /
Edwards 2010 / twelve million 2023, Ranger 7 1964. Changes:
- NOC: "The first such room was" -> "One of the earliest was" (the page says the earliest NOCs started in the 1960s).
- Citizens Advice: "four days after the outbreak of the Second World War" -> "in the first days of the Second World War"
  (1 -> 4 September is three days; the page's "four days" is not repeated).
- Mangrove: "critically endangered" removed (IUCN status of the goliath grouper is disputed between sources).
- Sodium lamp: "among the most efficient light sources ever made" -> "turned electricity into light very efficiently" (the
  page says "highly efficient").
- IVF: the first IVF child is no longer named (a living private person); drip: the inventor's son is no longer named.
- Lunar Sample Laboratory: new text from `src_rev\Lunar_Sample_Laboratory_Facility.txt` (proposals reviewed by an
  independent panel, 40-50 approved a year, about 400 samples mostly under a gram, non-pristine samples returned).

## 7. Text rules and art

ASCII, no percent sign (emit asserts), no ':' in names, museum tone for the rocket stand; living persons named are public
figures in their public role only (Marcel van Dam, Stephen Salter). 39 art rows, every brief says shape, material and
colour; silhouettes differ. The dropped item's art row is gone with it.

## 8. Open

- ZK's Film Archive (decision 15) may name `BUILDING_HZ_TELEVISION_ARCHIVE` (unchanged, claimed by ZL).
- Infill count: Solid-State Physics keeps only its live Crystal Growth Laboratory; the coordinator may plan a
  replacement row with a function that is really free.
