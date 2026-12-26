# Review of batch BS "Instruments" (round 9) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - two subjects replaced (cross-batch repeats with BZ and BR), five texts
corrected or re-angled, two facts corrected. Numbers unchanged.

Final runs (after the changes): `validate_r9.py staging\BS` -> `ERRORS: 0  WARNINGS: 1` (the R9-L1 slot-move notice,
judged below); `verify_bs.py` -> `BS CHECK: 0 problems`, great-people buildings 6, second use 30 of 33;
`names_r9.py --batch BS` -> `0 clash(es)`. All pedia texts 60-160 words, ASCII.

## Changes (all through `_work\gen_bs.py`)

* Earth Resources Survey (`BUILDING_HZ_EARTH_RESOURCES_SURVEY`) -> **Night Lights Survey**
  (`BUILDING_HZ_NIGHT_LIGHTS_SURVEY`), same technology, class, cost and effect (+20 gold, +15 research). Reason: the
  same idea as BZ's staged Whole-Earth Watch (both watch the Earth's harvests from orbit and sell forecasts; BZ's is the
  place-bound near-Earth building, decision 5). New angle: measuring the economies of every world by their lights
  (Henderson, Storeygard and Weil 2012; Suomi NPP). The Overview Gallery named in the task is a promenade and was never
  a repeat.
* Space Heritage Survey (`BUILDING_HZ_SPACE_HERITAGE_SURVEY`) -> **Habitat Archaeology Survey**
  (`BUILDING_HZ_HABITAT_ARCHAEOLOGY_SURVEY`), same technology, class, cost and effect. Reason: BR's staged Derelict
  Heritage Survey is the same idea (old satellites as monuments, even the same Vanguard 1 fact) and is place-bound
  (decision 5). New angle: the archaeology of a living habitat (the ISS SQuARE survey of 2022).
* Orbital Sample Receiving Facility: pedia re-centred on sample curation (Apollo, Hayabusa2, OSIRIS-REx, planetary
  protection) so that it no longer tells the Apollo quarantine story of BM's Arrivals Quarantine Dock. Angles: BS =
  sample science, BM = border health. Subject kept.
* Office of the Interplanetary Almanac: the SEXTANT/NICER 2017 position fix (already told by the live Pulsar Timing
  Station it requires) replaced by the first pulsar glitch (Vela, 1969): the Office keeps the tables the station
  compares with. Subject kept (see coordinator note 2).
* Plume Sampling Program: pedia rewritten away from the facts of the live Enceladus Abyssal Observatory (same
  technology; salts, hydrogen, phosphates); now Europa's Hubble plumes and Europa Clipper; the angle (fly-through
  sample return, no drilling, no sea-floor station) said plainly. Strategy adds "sampled from above".
* Optical Background Probe: last sentence no longer "the habitat that runs the programme" (live Precursor Probe
  Program, same technology): the building is the photometers the habitat sends out on every probe.
* Far Planet Search: "to Pluto on 18 February 1930" -> "in February 1930" (the plates were taken 23 and 29 January;
  18 February is variously given as the day of the find or of its notice - not worth the risk).
* Bureau of Planetary Charts: Shoemaker's astrogeology branch "from 1961" -> "from 1960" (founded 25 August 1960).
* Culture-percent trim (decision 13): BS has no culture percent modifier - nothing to halve. No "by review" warning
  other than the slot move.

## Judged and kept

* Slot move Battlefield Sports -> Solar Geoengineering (cost column 108 -> 107, `cis_n` 0): sound - sports have no
  observing subject, and an irradiance monitor follows plainly from solar geoengineering.
* Laser Ranging Station vs BM's Debris Catalogue Office and the live Cislunar Traffic Authority: instrument vs safety
  and traffic services; plainly different.
* Lyot Coronagraph Telescope beside the live Starshade Flotilla and Nulling Interferometer Array (same technology):
  a third instrument for the same goal, but a different instrument (internal occulter vs external screen vs
  interferometer). Kept.
* Interplanetary Tracking Network vs the live Bundle Relay Station (same technology) and BZ's Long-Haul Antenna Yard:
  tracking network (DSN) vs message relay vs antenna works. Kept.
* Quantum Repeater Telescope (BS) and Ultracold Atom Laboratory (BL) on Quantum Computing: different ideas.
* Sunshielded Infrared Telescope keeps the JWST sunshield; BL's Sunshade Cryogenics Laboratory, which told the same
  facts, was rewritten in BL (Planck instead).
* Numbers: no building is weaker in every respect than a live building of its technology, except against the
  Pepper2000 entries whose research is on another scale (e.g. Cislunar Big Bang Observatory +1000); no outlier.

## Fact checks (claim - source - verdict)

National Wonders:
* Apollo crew quarantine 21 days, LRL Houston; waived after Apollo 14 - Wikipedia "Lunar Receiving Laboratory"; NASA
  photo record S69-41359 (release 10 Aug 1969) - true (text now says only that the LRL was built in case of life).
* Hayabusa2 capsule landed at Woomera, 5/6 December 2020 - Wikipedia "Hayabusa2" - true ("December 2020").
* OSIRIS-REx capsule landed Utah 24 September 2023 - Wikipedia "OSIRIS-REx" - true.
* DSN established December 1963 (Pickering memo 24 Dec 1963); Goldstone, Madrid, Canberra; 70 m dishes - NASA image
  article "December 1963: DSN established", Wikipedia "NASA Deep Space Network" - true.
* Maskelyne, first Nautical Almanac for 1767, printed 1766, lunar distances for longitude - Wikipedia "Nautical
  Almanac" - true.
* First pulsar glitch: Vela, seen March 1969 at Parkes (Radhakrishnan and Manchester) and Goldstone (Reichley and
  Downs), Nature 222 (1969) - Manchester, arXiv 1801.04332 - true (new text).
* Galle found Neptune less than a degree from Le Verrier's position, 23-24 Sept 1846 - Wikipedia "Discovery of
  Neptune" - true.
* Tombaugh, Pluto, 18 February 1930 - Wikipedia "Discovery of Pluto" (plates of 23 and 29 January) - date softened to
  "February 1930".
* Batygin and Brown 2016, Astronomical Journal, planet several Earth masses - Wikipedia "Planet Nine" - true.
* Riccioli 1651, drawings by Grimaldi; IAU vote of 1935 adopted Riccioli's nomenclature - Wikipedia "Lunar
  nomenclature" - true. IAU founded 1919 - Wikipedia "Planetary nomenclature" - true.
* Shoemaker astrogeology branch 1961 - Wikipedia "Astrogeology Science Center" (founded 25 August 1960) - WRONG,
  corrected to 1960.

Ordinary buildings (13 of 28):
* First satellite laser ranging, Beacon Explorer-B, October 1964 (first returns 31 Oct) - NASA "How satellite laser
  ranging got its start 50 years ago" - true. Reflectors Apollo 11, 14, 15, Lunokhod 1, 2; recession 3.8 cm a year -
  Wikipedia "Lunar Laser Ranging experiments" - true.
* Galaxy Zoo launched July 2007; over 50 million classifications by over 150,000 people in its first year - Wikipedia
  "Galaxy Zoo" (11 July 2007; figures given, tagged citation needed; the author checked the Zooniverse results page) -
  accepted.
* RAE-2 (Explorer 49) lunar orbit 1973; Moon screened Earth's radio noise behind the far side - Wikipedia "Explorer
  49"; Alexander, Kaiser, Rodriguez, JGR 84 (1979), terrestrial kilometric radiation blocked over the far side - true.
* IRAS 1983, helium out after 10 months; Spitzer 2003, helium out 2009, two shortest IRAC channels kept - Wikipedia -
  true.
* Night lights: Henderson, Storeygard, Weil, AER 102(2) 2012 - NBER w15199 / LSE repository - true; Suomi NPP launched
  28 October 2011 with the VIIRS day/night band - Wikipedia "VIIRS" - true (new text).
* CLAIRE Laue lens balloon, 14 June 2001 from Gap-Tallard, Crab Nebula detected - stratocat GAT-20010614, arXiv
  1007.4308 - true.
* Cassini Enceladus flybys 2005-2015, closest 49 km on 28 Oct 2015 - author's source (Wikipedia, NASA) - kept.
  Europa plumes in Hubble images of Nov-Dec 2012, about 200 km, Roth et al. Science 2014, later searches mixed -
  Nature news 12 Dec 2013, Science 343 - true. Europa Clipper launched 14 October 2024, Jupiter April 2030, SUDA dust
  analyser - Wikipedia "Europa Clipper" - true (new text).
* Pluto atmosphere by occultation 9 June 1988, Kuiper Airborne Observatory - Elliot et al., Icarus 77 (1989) - true.
  Arrokoth occultation from Argentina 17 July 2017 suggesting an elongated or double body - Wikipedia "486958
  Arrokoth" - true.
* MMS GPS fix about 187,000 km (116,300 miles), 2019 - NASA Goddard 2019 feature, GPS World - true.
* LISA adopted by ESA 25 January 2024, arms 2.5 million km - Wikipedia "Laser Interferometer Space Antenna" - true.
* Proxima b announced 24 August 2016, minimum mass about one Earth mass, 4.2 light-years - Wikipedia - true.
* Euclid launched 1 July 2023, over a billion galaxies, about a third of the sky - Wikipedia "Euclid" - true.
* SQuARE: photographed daily 21 January - 21 March 2022, six squares, ISS Archaeological Project, "first
  archaeological fieldwork in space", workstation became storage, a wall became a grooming site - Walsh et al., PLoS
  ONE 2024 (PMC11305871) - true (new text).
Not rechecked (author's sources stand): Gabor/Gaia, CoRoT/Kepler 2011, Gottesman 2012, Nimbus 7/1,361 W, Wiener/NTT,
GCN/Rubin, Lyot 1930, Leon-Saval 2005, Landolt 2029 (author web-checked), Davis/SN 1987A, LORRI 2021, molecules,
Sagan/McKay, deep fields, cosmic shear 2000.

## For the coordinator

1. Pepper2000 space buildings carry research on another scale (+400 to +1000); the "weaker than a live building of the
   same technology" test is meaningless beside them, so I judged against the FutureBuildings / Horizons ones only.
2. Timing and ephemerides are crowded: live Pulsar Timing Station and Le Verrier Institute, BY's staged Barycentric
   Time Office (also needs a Pulsar Timing Station), BE's Time and Frequency Exchange, and BS's Almanac. I kept the
   Almanac as the publisher of the pulsar tables (distinct from position fixing, planetary ephemerides and a common
   clock) and removed its shared facts; if you want fewer, the Almanac is the one to re-subject.
3. The live Institute of Stellar Cartography (x134) and BS's Nearby Stars Survey (x155) both chart nearby stars for
   interstellar missions; not neighbouring technologies, so kept.
4. BS's Solar Irradiance Monitor and BZ's Whole-Earth Watch both mention DSCOVR at L1 since 2015 - harmless.

## To see in the game

* The four Nanotech telescopes gated on Cislunar OR Deep Space Telescope (`PrereqOrBuildings`) appear in a cislunar
  habitat in Nanotech and in a deep-space colony from Deep Space Colonies on.
* The Far Planet Search and Bureau of Planetary Charts gates (own BS buildings) and the Almanac's gate (live Pulsar
  Timing Station) show and resolve in the city screen.
* The renamed Types (`HZ_NIGHT_LIGHTS_SURVEY`, `HZ_HABITAT_ARCHAEOLOGY_SURVEY`) have new art rows in `art_BS.tsv`.
