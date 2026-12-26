# Batch CC - round 8 "Crescendo", thread "the Cloud" (weather and climate)

Author `r8-cc`, 2026-11-14/15. Everything numeric and textual is in `_work\gen_cc.py` (one table); the XML, the GameText,
`techs_CC.tsv`, `art_CC.tsv`, `rehome_CC.tsv`, `gp_names_CC.tsv` and `hints_CC.json` are generated from it.
`_work\verify_cc.py` checks the batch rules on the generated files. Reviewer: `r8-rev-threads-4`.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_CC_CIV4BuildingInfos.xml` | 10 ordinary buildings, 4 World Wonders, 1 National Wonder (the capstone) |
| `XML\GameText\Modules\Horizons\Horizons_CC_CIV4GameText.xml` | 73 texts: 7 technologies x 4, 15 buildings x 3 |
| `techs_CC.tsv` | advisor, flavours, effect, quote source of the 7 technologies |
| `art_CC.tsv` | 27 rows: 7 technology icons, 15 building icons, 5 splashes |
| `rehome_CC.tsv` | 4 re-home proposals |
| `gp_names_CC.tsv`, `hints_CC.json` | 12 great-people names, 2 hints |

Last runs (2026-11-15, after the plan moved Climatology to the Renaissance): `validate_r8.py staging\CC` ->
`ERRORS: 0   WARNINGS: 0`; `verify_cc.py` -> `verify_cc: 15 buildings (NW 1, REG 10, WW 4; 3 for space cities), 7
technologies, 5 Preparedness sources (2 2 5 10 10), 0 problems`; `names_r8.py --batch CC` -> `batch CC: 0 clash(es)`.

## Plan changes absorbed (2026-11-15)

* Climatology is now RENAISSANCE, cost column 60 (was Industrial, 70), drawn from Scientific Expeditions. Its pedia now
  tells the science of averages of the age it sits in (Halley 1686, the Royal Society's weather diaries and Hadley 1735,
  the Palatine society 1780, Humboldt's isotherms 1817) and names no arrow source; the Tyndall quotation (1861) gave way
  to Halley's title as an epigraph; its World Wonder Ben Nevis Observatory (1883) was replaced by the Societas
  Meteorologica Palatina (1780), because a nineteenth-century observatory has no fitting technology left in the thread.
  Costs follow from the plan by a re-run (Climatological Station 580, Palatina 3480).
* Stories (DECISIONS rule 5): batch ZG tells the crown prince measuring the rain (ZG E03) and Eunice Foote's cylinders
  (ZG E05), so my Rain Gauges pedia and the Joseon network no longer mention the crown prince, and Foote left the
  Climatology pedia (she stays a great-person name). ZG's Solar Geoengineering story (SCoPEx, 2021) is not in my texts.

## Switches

* `USE_PREPAREDNESS = True` - five sources exactly as `staging\YP\preparedness_block.md` section 1 (constant source, no
  object type, one `PropertyManipulators` block shared with EDUCATION where both exist): Rain Gauge Station 2,
  Climatological Station 2 (small: side effect, cheap), Weather Forecast Office 5 (medium: warning is its main purpose),
  the capstone 10 and the Planetary Climate Office 10 (large: capstone, and the late city-scale system with SPACE map
  categories that YP asked the Cloud for). Note: the Joseon Rain Gauge Network's FreeBuilding puts a Rain Gauge Station
  (and so a +2 source) into every Earth city of its owner - the size of a civic-wide small source; intended.
* `USE_TRADITION = True` - the capstone carries exactly
  `<FreePromoTypes><FreePromoType><PromotionType>PROMOTION_HZ_TRADITION_CLOUD</PromotionType></FreePromoType></FreePromoTypes>`,
  written immediately before `<MapCategoryTypes>`. NT's row: ships, +10 percent defence at sea; the strategy text says
  "ships built here". Off = the block and that clause are dropped.

## What I made

Costs: the cost table (`tools\hz_refs.json` cost_base) at each technology's `cost_col` from TECH_PLAN_R8 (36, 46, 60, 85,
85, 107, 120), x1 / x2 / x6. Earth `iHurryCostModifier` 100; the three space buildings 10000 and `iConquestProb` 66.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Square of the Winds | BUILDING_HZ_SQUARE_OF_THE_WINDS | REG 243 | Wind Rose | +1 health, +1 research, +1 culture, +2 education; needs Stone or Marble |
| Rain Gauge Station | BUILDING_HZ_RAIN_GAUGE_STATION | REG 344 | Rain Gauges | +1 food, +5 percent gold, Preparedness 2; needs Copper, Bronze or Iron Wares; never obsolete |
| Joseon Rain Gauge Network | BUILDING_HZ_JOSEON_RAIN_GAUGE_NETWORK | WW 2064 | Rain Gauges | FreeBuilding Rain Gauge Station (every Earth city); +3 research, +2 culture doubling, GP Scientist 2, tourism 2; pop 5 + Rain Gauge Station |
| Climatological Station | BUILDING_HZ_CLIMATOLOGICAL_STATION | REG 580 | Climatology | +3 research, +1 food, education 3, Preparedness 2; needs Rain Gauge Station |
| Societas Meteorologica Palatina | BUILDING_HZ_SOCIETAS_METEOROLOGICA_PALATINA | WW 3480 | Climatology | +6 research, +2 culture doubling, 2 Scientist slots, GP Scientist 2, education 8, tourism 2; pop 6 + Climatological Station |
| Smog Control Board | BUILDING_HZ_SMOG_CONTROL_BOARD | REG 1685 | Atmospheric Chemistry | air pollution -25 a turn, +1 health |
| Mauna Loa Observatory | BUILDING_HZ_MAUNA_LOA_OBSERVATORY | WW 10110 | Atmospheric Chemistry | +6 research, +10 percent research, every Smog Control Board +2 research, GP Scientist 2, education 10, tourism 2; pop 8 + Smog Control Board or Climatological Station |
| Radiosonde Station | BUILDING_HZ_RADIOSONDE_STATION | REG 1685 | Upper-Air Soundings | +4 research, education 3, +2 XP for air units; needs Meteorology Lab or Climatological Station |
| Weather Forecast Office | BUILDING_HZ_WEATHER_FORECAST_OFFICE | REG 1685 | Upper-Air Soundings | Preparedness 5, +2 food, +2 gold, 1 Scientist slot; needs Radiosonde Station or Weather Station |
| Bergen Geophysical Institute (capstone) | BUILDING_HZ_CAPSTONE_CLOUD | NW 3370 | Upper-Air Soundings | every Rain Gauge Station +1 research, every Climatological Station and Radiosonde Station +2 research; +5 research +3 culture, education 10, Preparedness 10, GP Scientist 1, Tradition of the Cloud; needs 3 Rain Gauge / 2 Climatological / 1 Radiosonde Stations (scaled by map size, live-NW style) |
| Cloud Brightening Station | BUILDING_HZ_CLOUD_BRIGHTENING_STATION | REG 4315 | Solar Geoengineering | +6 food, +3 health; coastal, a harbor or later port |
| Cloud-Brightening Fleet | BUILDING_HZ_CLOUD_BRIGHTENING_FLEET | WW 25890 | Solar Geoengineering | iGlobalHealth 2 (all own cities), +10 food, GP Engineer 2, tourism 2; coastal, pop 12, Cloud Brightening Station |
| Aerogel Warming Canopy | BUILDING_HZ_AEROGEL_WARMING_CANOPY | REG 7205, MARTIAN | Planetary Climate Engineering | +25 food, +2 health; needs BUILDING_SPACE_COLONY_MARTIAN (as FB4's Areosynoptic Bureau) |
| Nanorod Warming Plant | BUILDING_HZ_NANOROD_WARMING_PLANT | REG 7205, MARTIAN | Planetary Climate Engineering | iAreaHealth 3, iAreaHappiness 2 (every own city on the same land area, i.e. Mars); power + Martian colony core |
| Planetary Climate Office | BUILDING_HZ_PLANETARY_CLIMATE_OFFICE | REG 7205, LUNAR MARTIAN VENUSIAN TITANIC | Planetary Climate Engineering | +20 research, +2 happiness, Preparedness 10 |

Quotas (guide 4.1, T = 7): ordinary 10 (target 9, one over, every technology has one), World Wonders 4, National
Wonders 1 (the capstone), units 0 (no technology of the thread plainly brings a unit the mod lacks; weather promotions
already exist on the live Weather Station). Space buildings 3 (guide 4.4: at least two).

Envelope (read with `content\r3\showb.py`): Classical/Medieval - Apothecary Shop, Coffee Shop, Calligraphy School,
Hand Water Pump, Artesian Well, Inventor's Workshop, Weather Vanes, Cloud Observer's Hut; Renaissance to Atomic -
Weather Glass Station (HR, +1 food +3 research), Meteorology Lab (+3 food +6 research), Climatology Lab, Weather
Station, Climate Satellite, Astrobiology Lab, Carbon Exchange, Rain Garden, Bicycle Boulevard, Seismograph Station
(TB), Tide Gauge Station (TQ); wonders - Big Ben (FreeBuilding pattern), Book of Optics, Accademia del Cimento (HR),
Difference Engine, Cologne Studio, Vehicle Assembly Building; Nanotech - Agroforest, Animal Preserve, Advanced
Floodwall, Ecosystem Services Market, Great Green Wall, Gigaton Air Capture, Hundred Days Mission (iGlobalHealth 2);
Mars around Transhuman - Areosynoptic Weather Bureau, Martian Albedo Reduction, Martian CFC Generator, Colony Provision
Depot (+12 food), Sunlight Bureau (TD, +50 food), Terrestrial Climate Telemetry Array (+20 research +2 health). Mine
sit inside those ranges, mostly in the lower half. Space effects are flat (no per-citizen tags; DECISIONS rule 8).

Design notes:
* Chain: Rain Gauge Station -> Climatological Station -> Radiosonde Station (or live Meteorology Lab) -> Weather
  Forecast Office (or live Weather Station); the capstone needs the first three; the Joseon network hands out the
  first in every city. None of them obsoletes.
* Garden hook (guide 5.2): the capstone is on Upper-Air Soundings (Atomic, 5th of 7 by grid column), has no
  ObsoleteTech and no replacement, so it can be built in any later era for the Institute of Planetary Ecology.
* Late technologies: Solar Geoengineering = Earth restored (coastal station, world fleet, plus the re-homed live
  Climate Geoengineering, which replaces the three global-warming pollution levels); Planetary Climate Engineering =
  terraformed worlds (two Mars works and a climate office for Moon / Mars / Venus / Titan, plus the re-homed Martian
  CFC Generator and Martian Albedo Reduction - two of the eight prerequisite kinds of the live Terraformed Mars wonder).
  No greenhouse-gas factory of my own (the live CFC Generator is exactly that), no orbital mirrors or sunshades (TD).
* Ownership (guide 4.6): weather and climate offices and observatories are mine; the Weather Forecast Office is the
  forecasting office that issues warnings, not a rescue or civil-defence building (CU). Searched `HZ\staging` for every
  subject: only mentions in passing elsewhere (DF's Long Vigil names Keeling on Mauna Loa).
* Names (DECISIONS rule 2): Societas Meteorologica Palatina and the Joseon network are historical; the Geophysical
  Institute in Bergen (1917) and Mauna Loa Observatory (1956) are public scientific bodies of long standing.

## Technologies (techs_CC.tsv)

| technology | advisor | flavours | effect |
|---|---|---|---|
| Wind Rose | SCIENCE | SCIENCE 4, GOLD 2, GROWTH 2 | bGoodyTech:1 (Classical) |
| Rain Gauges | GROWTH | GROWTH 5, SCIENCE 3, GOLD 2 | - |
| Climatology | SCIENCE | SCIENCE 6, GROWTH 3 | - |
| Atmospheric Chemistry | GROWTH | SCIENCE 6, GROWTH 4 | iHealth:1 (clean-air laws and the Montreal Protocol: the plain meaning) |
| Upper-Air Soundings | SCIENCE | SCIENCE 6, PRODUCTION 2, MILITARY 2 | - |
| Solar Geoengineering | GROWTH | GROWTH 5, SCIENCE 4 | - |
| Planetary Climate Engineering | GROWTH | GROWTH 6, SCIENCE 4, PRODUCTION 2 | - |

Two of seven carry an effect (limit 2). Every pedia names the live technologies the plan says it leads to (Drug Trade,
Weather Lore; Weather Forecasting; Climate Models; Ecological Engineering; Chaos Theory; Weather Control;
Paraterraforming); `verify_cc.py` re-checks that against the plan at every run. No text names an arrow source as such.

## Quotations (ASCII; at most 220 characters; each read at a primary or solid secondary source)

| technology | quotation | where read |
|---|---|---|
| Wind Rose | "Some have held that there are only four winds... But more careful investigators tell us that there are eight." - Vitruvius | De architectura I.6.4, trans. M. H. Morgan (1914), Project Gutenberg 20239 |
| Rain Gauges | "The quantity of rain that falls in the country of Jangala is 16 dronas; half as much more in moist countries..." - Kautilya, Arthashastra | Book II ch. 24, trans. R. Shamasastry (1915), wisdomlib.org. Doubt: an Indian Antiquary article argues Shamasastry misread the passage (a produce measure, not rain); the words are the translation's |
| Climatology | "An historical account of the trade winds, and monsoons, observable in the seas between and near the Tropicks, with an attempt to assign the physical cause of the said winds." - Edmond Halley, 1686 | the title of his paper, Phil. Trans. 16 (1686) 153-168, as the OpenAlex record of DOI 10.1098/rstl.1686.0026 gives it - a title as an honest epigraph (DECISIONS rule 4); Hadley's opening sentence could not be read at a source |
| Atmospheric Chemistry | "...human beings are now carrying out a large scale geophysical experiment of a kind that could not have happened in the past nor be reproduced in the future." - Roger Revelle and Hans Suess | Tellus 9 (1957) 18-27, p. 19, read in the journal's own scanned PDF (tellusjournal.org; the OCR puts one line out of place) |
| Upper-Air Soundings | "Perhaps some day in the dim future it will be possible to advance the computations faster than the weather advances... But that is a dream." - Lewis Fry Richardson | Weather Prediction by Numerical Process (1922), preface p. vii; read in Peter Lynch, The Emergence of Numerical Weather Prediction, ch. 1 (maths.ucd.ie/~plynch/Dream/Book/CHAP01.pdf) |
| Solar Geoengineering | "By far the preferred way to resolve the policy makers' dilemma is to lower the emissions of the greenhouse gases." - Paul Crutzen | Climatic Change 77 (2006), abstract, through the Semantic Scholar API record of DOI 10.1007/s10584-006-9101-y |
| Planetary Climate Engineering | "One-third of Mars' surface has shallow-buried H2O, but it is currently too cold for use by life." - Samaneh Ansari and colleagues | Science Advances 10 (2024) eadn4650, abstract, first sentence, through Semantic Scholar |

## Sources of the facts (read 2026-11-14/15)

The session's web-search allowance ran out while I worked; everything below was read on the page named (WebFetch).
Facts marked "(plan row, standard history)" were not re-read; they also stand in the architect's plan note.

* Wind Rose / Square of the Winds: Vitruvius I.6.1-6 (Gutenberg 20239); Wikipedia "Classical compass winds"
  (Aristotle c. 340 BC; Timosthenes' twelve winds tied to peoples; Tower of the Winds credited to Andronicus, about 50
  BC; the medieval compass rose replaced the twelve winds); "Timosthenes of Rhodes" (admiral and chief pilot of Ptolemy
  II, fl. 270 BC); "Dougga" (square named after the wind rose engraved on its floor, between the Temple of Mercury and
  the market); twelve wind names in the paving (romeartlover.it and passportandbaggage.com, read through a search in
  the first session).
* Rain Gauges / Rain Gauge Station / Joseon network: Wikipedia "Rain gauge" (Arthashastra storehouse gauge, Qin Jiushao
  1247, cheugugi 1441, Wren and Hooke 1662, Towneley 1677-1694, Gilbert White 1779-1786); "Cheugugi" (1441 Sejong
  ordered the Gwansanggam; 1442 identical gauges in the courtyard of each provincial office; stone stand against
  splashes; iron original; official measurements from Jeongjo to Gojong preserved; the Supyo bridge water-level pillar;
  the Gongju gauge a National Treasure - its year left out: the article's king for 1837 is wrong and the date is
  marked "citation needed"); wisdomlib (Shamasastry, rainfall by region).
* Climatology / Climatological Station / Palatina: Wikipedia "Hadley cell" (Halley's 1685/1686 explanation by solar
  heating and his map of 1686; Hadley 1735 added the Earth's rotation, air moving to the equator curves west);
  "George Hadley" (paper of 1735, Phil. Trans. 39, 58-62; seven years interpreting the weather diaries sent to the
  Royal Society, observers mainly in Britain and Scandinavia); "James Jurin" (Secretary 1721-1727, fostered
  international observation of the weather); German Wikipedia "Societas Meteorologica Palatina" (1780, Karl Theodor,
  Mannheim, Hemmer secretary; identical calibrated instruments at the Elector's cost - two thermometers, barometer,
  hygrometer, declination compass - with instructions and forms; 7, 14, 21 o'clock; 39 stations incl. Godthaab,
  Pyschminsk, Cambridge MA; Ephemerides 1783-1795; end after Hemmer's death 1790 and the damage of 1795; data later used
  for climate zones and weather maps); "Contour line" (Humboldt's isotherms, Paris 1817); "Stevenson screen" (Thomas
  Stevenson, reported 1864); "Climatological normal" (30-year normals since 1935).
* Atmospheric Chemistry / Smog Control Board / Mauna Loa: Wikipedia "Arie Jan Haagen-Smit" (research from 1948;
  photochemical smog; Motor Vehicle Pollution Control Board 1960; PCV, the first vehicle emission control, 1961; first
  CARB chairman 1968; born Utrecht); "James Lovelock" (NASA from 1961, instruments for other planets' atmospheres;
  CFC-11 from the northern hemisphere to the Antarctic, 1972, Nature 1973); "Mauna Loa Observatory" (28 June 1956, US
  Weather Bureau, 3,394 m, northern flank; Keeling's continuous CO2 from March 1958; early ozone and solar work; 400
  ppm); Chapman 1930, Molina and Rowland 1974, ozone hole 1985, Montreal 1987, Nobel 1995, London smog of December 1952
  and the Clean Air Act 1956, about 315 ppm in 1958 (plan row, standard history).
* Upper-Air Soundings / Radiosonde Station / Weather Forecast Office / Bergen: Lynch ch. 1 (Bjerknes' plan of 1904;
  first director at Leipzig 1912; upper-air data scarce before 1914; Richardson's preface; ENIAC forecasts 1950);
  Wikipedia "Radiosonde" (Bureau 1929, Molchanov 30 January 1930, about 1,300 launch sites, launches an hour before 00
  and 12 UTC); "Wasaburo Oishi" (jet stream over Japan, Tateno); "Bergen School of Meteorology" (1917; Jacob
  Bjerknes, Solberg, Bergeron, Rossby, Petterssen, Palmen); "Vilhelm Bjerknes" (Geophysical Institute, Bergen, 1917);
  "Jacob Bjerknes" (fronts between air masses; forecasting branch a weather bureau by 1919); Teisserenc de Bort and
  Assmann 1902, Lorenz 1961, FitzRoy's storm warnings 1861 (plan row / scout row, standard history); "122 local
  offices" from the live C2C pedia text of the National Weather Service.
* Solar Geoengineering / Cloud Brightening: Wikipedia "Stratospheric aerosol injection" (Budyko 1974; Pinatubo about
  0.5 C for up to three years; Crutzen 2006); "Marine cloud brightening" (Latham, Nature 347, 1990; about 1,500 unmanned
  rotor ships with Salter, hardware paper 2008; ship tracks; Great Barrier Reef field tests; risks unclear).
* Planetary Climate Engineering / Mars buildings: Ansari et al. 2024 abstract (nanorods about 9 micrometres from
  materials available at Mars; more than 5,000 times as effective as the best gases; 30 litres a second, 10-year
  lifetime, 30 K or more; lofted like dust); OpenAlex records of Sagan 1973 (Icarus 20, 513-514), McKay, Toon and
  Kasting 1991 (Nature 352, 489-496), Wordsworth, Kerber and Cockell 2019 (Nature Astronomy 3, 898-903, silica
  aerogel, solid-state greenhouse); Wikipedia "Terraforming of Mars" (Jakosky and Edwards: the accessible CO2 would only
  double the pressure). UNVERIFIED in detail: the content of Sagan's two-page note (darkening the polar caps, from
  memory) and Laura Kerber's first name (the record gives "L. Kerber"). Marinova et al. 2005 from the plan row.

## Re-home proposals (rehome_CC.tsv)

Judged with `tools\rehome_check.py` against a LIVE technology of the same frozen cost column (DECISIONS rule 1); each
`why` names the proxy and quotes the tool's verdict:

| Type | from | to | verdict (proxy) |
|---|---|---|---|
| BUILDING_HZ_TOWER_OF_THE_WINDS (round-1 HC wonder; PrereqTech only) | Weather Lore (39) | Wind Rose (36) | SAFE-EARLIER, nothing stranded (Spice Trade 36); its FreeBuilding Weather Vanes would then come three columns before Weather Lore |
| BUILDING_CLIMATE_GEOENGINEERING | Dystopia Pathogens (109) | Solar Geoengineering (107) | SAFE-EARLIER, nothing stranded (Environmental Economics 107) |
| BUILDING_MARTIAN_CFC_GENERATOR | Apocalyptic Pathogens (116) | Planetary Climate Engineering (120) | SAFE-LATER, nothing stranded (Nano-Disassembly 120); Terraformed Mars needs it but sits at 125 |
| BUILDING_MARTIAN_ALBEDO_REDUCTION | Apocalyptic Pathogens (116) | Planetary Climate Engineering (120) | SAFE-LATER, nothing stranded (Nano-Disassembly 120) |

Considered and not proposed: Weather Vanes (Weather Lore would be left with no building); Climatology Lab (needs
Computers and power: a computer-age lab that belongs to Climate Models); Areosynoptic Weather Bureau and Great Red Spot
Observatory (planetary weather, right on Weather Control); Martian CO2 Sublimation and Orbital Mirror Array (the result
of warming; mirrors are TD's); National Weather Service (a national institution on Radio). My own buildings do not
repeat the re-homed subjects (no aerosol programme, greenhouse-gas factory or albedo darkening of my own).

## Great people (gp_names_CC.tsv)

Timosthenes of Rhodes (Admiral), Qin Jiushao, Luke Howard, Eunice Foote, John Tyndall, Wladimir Koppen, Svante
Arrhenius, Leon Teisserenc de Bort, Vilhelm Bjerknes, Charles David Keeling, Mikhail Budyko (Scientists), Pavel
Molchanov (Engineer). None alive; none in `names_existing_r8.tsv` (Humboldt, FitzRoy, Maury, Jang Yeong-sil and
Sejong are taken and were left out).

## Doubts and open points

1. Space buildings cost the table at cost_col 120 (7205), as validator rule R8-B13 asks, not the older FutureBuildings
   "ends in 55" style.
2. iAreaHealth / iAreaHappiness of the Nanorod Warming Plant reach every own city in the same land area; I assume Mars
   is one area on the Sol map. If it is split, the plant helps only its own part. Not tested in the game.
3. The capstone's PrereqAmountBuildings scale with map size (live NW style); the Joseon network supplies Rain Gauge
   Stations and Climatological Stations are cheap.
4. "Every city on Earth" (Joseon strategy, hint 1): FreeBuilding is empire-wide, but `CvCity::setFreeBuilding` places
   the copy only where `isValidBuildingLocation` holds (map category Earth).
5. Stories (batch ZG) may use my Preparedness buildings: Weather Forecast Office (medium), Rain Gauge Station and
   Climatological Station (small), the capstone and the Planetary Climate Office (large).
6. If the plan moves another CC technology, re-run `gen_cc.py` and `verify_cc.py`: the checker compares every pedia
   with the plan's "leads to" list and every cost with the cost column.
