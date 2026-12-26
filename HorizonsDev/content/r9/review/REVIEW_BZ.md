# Review of batch BZ "Reaches" (round 9) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - four subjects replaced (repeats of live buildings and of BQ / BY / BG wonders
and buildings), eight texts corrected after fact checks, two re-angled. Numbers unchanged. Every gate can be met on
the Sol map; all gate kinds exist on the player's WorldBuilder map file.

Final runs (after the changes): `gen_bz.py` -> 32 buildings (27 REG, 5 NW), 96 texts, 37 art rows;
`verify_bz.py` -> `ERRORS 0, WARNINGS 0`; `validate_r9.py staging\BZ` -> `ERRORS: 0  WARNINGS: 4` (judged below);
`names_r9.py --batch BZ` -> `0 clash(es)`.

## Changes (all through `_work\gen_bz.py`; class, technology, cost and effects kept for every replacement)

Subjects:
* Overview Gallery (`BUILDING_HZ_OVERVIEW_GALLERY`) -> **Earthsong Hall** (`BUILDING_HZ_EARTHSONG_HALL`), Sentient
  Earth. Reason: the view of the whole Earth is told by the live Terrestrial Sensorium Uplink (same technology), by
  BY's Earth Embassy (same technology: "every habitat child is brought here to look down"), by BC's Blue Marble
  Gallery and, with the same Earthrise / Frank White facts, by the live Earthrise Gardens. New angle: an art, not an
  instrument - the live senses of the Sentient Earth played as music (Payne's whale songs 1970, the Earth's hum
  1998). The Homeworld Trust now needs an Earthsong Hall.
* Sunward Storm Bulwark (`BUILDING_HZ_SUNWARD_STORM_BULWARK`) -> **Sunward Sanatorium**
  (`BUILDING_HZ_SUNWARD_SANATORIUM`), Advanced Shielding. Reason: the live Superconducting Storm Shelter is the same
  thing on the same technology, and BG's Flare Bulwark tells the same Carrington story. New subject: heliotherapy
  (Finsen 1903, Rollier at Leysin 1903) - shielding that lets in only the healing part of the fierce inner-system light.
  Health 3, happiness 2, disease -10 fit it.
* Far Reach Works Council (`BUILDING_HZ_FAR_REACH_WORKS_COUNCIL`) -> **Wild Worlds Trust** (`BUILDING_HZ_WILD_WORLDS_TRUST`),
  Planet Engineering, National Wonder. Reason: the live Planetary Works Secretariat on the same technology is the same
  institution (plans and arbitrates planet engineering). New subject: the "one eighth" rule of Elvis and Milligan
  (2019) - a trust deciding which far worlds stay wild. Pedia now 90-160 words (`real=True`). Icon and splash rewritten.
* Lantern Star (`BUILDING_HZ_LANTERN_STAR`) -> **Garden of the Four Seasons** (`BUILDING_HZ_FOUR_SEASONS_GARDEN`),
  Artificial Stars. Reason: BQ's staged World Wonder The Kuiper Lantern is the same subject on the same technology (a
  small fusion sun for far-dark habitats). New subject: the Earth's seasons kept under artificial light (Went's
  phytotron, 1949).

Texts (re-angled):
* Whole-Earth Watch: kept as BZ's Earth-watching building (guide 6.7 names it; BS's reviewer moved BS's survey to
  night-light economics for that reason). The Blue Marble anchor (BC's gallery) is gone; it is now the weather and
  climate watch (ATS-1 1966, DSCOVR / EPIC 2015) and no longer "sells harvest forecasts" (BS's Night Lights Survey).
* Sunward Louvre Array: no longer "makes night by closing" (BH's Habitat Daylight Office on the same technology sets
  the habitat's day); now the heat works of a sunward hull.
* Fusion Hearth: kept (the place is the point: no usable sunlight), but no longer "gives warmth, light" - BQ's Kuiper
  Lantern is the fusion daylight; the Hearth is the power plant of the works.

Texts (facts):
* Lagrange Port Authority: Euler "a few years before" 1772 -> "around 1750"; Farquhar "late 1960s ... relay
  satellites" -> "1966 ... a relay satellite in a halo orbit around Earth-Moon L2 for an Apollo far-side landing".
* Homeworld Trust: "The High Frontier (1976) argued ... moving heavy industry and power generation off the planet"
  (not found at a source; the book's year is given as 1976 and 1977) -> O'Neill's Physics Today article of September
  1974 (clean energy among the Earth's problems colonies could help with) and his solar power satellites.
* Rock-Crawler Garage: "first machines to move across an asteroid's surface" -> "the first working rovers on an
  asteroid", which moved by hopping.
* Electrodynamic Tether Station: "On 25 February 1996 ... nearly 20 kilometres ... burned through" -> "In February
  1996 ... more than 19 kilometres ... the current melted the line and it snapped".
* Ablation Tug Station: "In 1994 Jay Melosh and his colleagues" -> "In 1993 Jay Melosh and Ivan Nemchinov proposed in
  Nature" (the 1994 chapter followed the 1993 paper).
* Autonomy Works: "for days" dropped (two sessions from 17 May 1999); wording now the sources' "first AI system to
  control a spacecraft without human supervision".

## Repeats and theme edges judged (kept)

Venus Cloud Sampling Station, Perihelion Relativity Station, Corona Dive Hangar (science, BS / BL themes): the place
is the point in each (Venus's clouds, the Sun's deep gravity, the corona) - kept. Corona Dive Hangar vs live Solar
Core Probe (Artificial Stars, next column): corona sorties against a core probe - kept. Electrodynamic Tether Station
(energy, BI): needs a giant's magnetic field - kept. Fusion Hearth: see above. Small-Moon Worldhouse vs live Ariel
Chasma Canopy and Paraterraformed Shell Deck (Paraterraforming): a roofed moonlet near a habitat against a city on
Ariel / a roofed hull - kept. Cloud-City Consulate vs live Jovian Volatiles Bonded Warehouse: a consulate against a
warehouse - kept. Lunar Regolith Smeltery vs the live Liquid Metals foundries: lunar soil is the point - kept.
Earthside Exocortex Relay vs live Orbital Lyceum (Exocortex Networks): Earth-link against school - kept. Venus Shade
Directorate vs BX's L1 Sunshade (Earth) and BY's Martian Polar Mirror: different planets - kept. Homeworld Trust vs
BQ's Earth Shepherds (Earth Restoration): an endowment for restoration against moving the Earth's orbit - kept.
Lagrange Port Authority's +4 gold per Lunar Water Depot: allowed (decision 12, live player-built partner of its own
batch). The two Nanotech deep-space buildings that wait for the deep-space core (validator warnings): intended
(guide 2; the core is `bAutoBuild` at Deep Space Colonies, P2K_CIV4BuildingInfos.xml). R9-Z2 "belt has 3": the tool
counts terrain gates only; 3 + 5 feature-gated = 8.

## Gates - where they can be met

Sol map (`PrivateMaps\C2C_Sol.py`, `classify` 361-523, terrain map 777-780, `addSpaceFeatures` 1007-1049; READ):
* `TERRAIN_INNER_SOLAR_SYSTEM` (sunward line, 8): all open space from the near-Earth band out to the belt, the belt
  included (d up to 1.02 of the map radius) - any inner-system city.
* `TERRAIN_OUTER_SOLAR_SYSTEM` (Atmosphere Skimmer Hangar, Electrodynamic Tether Station, Cloud-City Consulate): the
  ring 1.02-1.22 (the map's corners) and a halo of 3.6 plots round every giant and 1.6 round its moons - a city near a
  giant.
* `FEATURE_ASTEROIDS` (Rock-Crawler Garage, Prospectors' Suit Hall, Ablation Tug Station, Belt Claims Registry): the
  near-Earth band (5 percent, at least 4), the belt (16 percent, at least 8), 1 percent of outer and 5 percent of
  trans-Neptunian plots - a city in the belt or the near-Earth band (both inner terrain, `MAPCATEGORY_SOLAR_SYSTEM`).
* `FEATURE_SMALL_MOON` (Small-Moon Worldhouse): fixed seats on plots touching each giant (outer terrain).
* `TERRAIN_TRANSNEPTUNIAN_SPACE` (far dark, 6): the band 1.22-1.335 and the Oort band beyond.
* Map categories: inner / outer / trans-Neptunian terrain all carry `MAPCATEGORY_SOLAR_SYSTEM`; orbit and cislunar
  space `MAPCATEGORY_CISLUNAR` (P2K_CIV4TerrainInfos.xml) - every BZ line matches its category.
The player's WorldBuilder map ("SM - Snofru Large02_V3", tally in `content\r8\research\r8-res-world\snofru_large02.tsv`,
of the PublicMaps file - the running save may differ): inner 835, outer 1622, trans-Neptunian 828 plots; asteroids
251 (103 inner, 99 outer, 49 TNO), small moons 21 (outer). Every gate kind exists there; whether one lies in the
work radius of the player's own deep-space cities must be seen in the game.

## Fact checks (claim - source - verdict)

National Wonders:
* Euler collinear points, Lagrange 1772 - en.wikipedia "Lagrange point" - Euler around 1750 -> corrected.
* Farquhar halo-orbit relay at L2 - en.wikipedia "Halo orbit", "Robert W. Farquhar" - 1966, for an Apollo far-side
  mission -> made exact.
* O'Neill, Physics Today September 1974, colonies at L4 and L5 - en.wikipedia "Gerard K. O'Neill" - right.
* The High Frontier argument about moving industry off Earth - en.wikipedia (book and author pages) - not found ->
  replaced by the 1974 article's clean-energy argument and the power satellites (both in the O'Neill article).
* Birch 1991 JBIS, sunshade at the Venus-Sun L1 until the CO2 freezes out; ~92 bar, ~464 C - en.wikipedia
  "Terraforming of Venus" - right.
* Outer Space Treaty opened 27 January 1967, Article II; US 2015 act - en.wikipedia "Outer Space Treaty" - right;
  Luxembourg law of 20 July 2017, resources can be owned - Luxembourg Space Agency page (search) - right.
* New subject: Elvis and Milligan, Acta Astronautica 2019, one-eighth rule, tripwire of a few doubling times -
  arXiv 1905.13681 and Universe Today (search) - right.

Ordinary buildings:
* Burns et al. 2013, Orion at Earth-Moon L2 driving far-side rovers, sub-second delay - ASR 52 (2013) 306-320
  abstract / NTRS (search) - right (0.4 s round trip).
* Syncom 3, 19 August 1964, first geostationary - en.wikipedia "Syncom" - right. Bogota Declaration 1976, eight
  states, segments over their territory - en.wikipedia - right.
* LCROSS 9 October 2009, Cabeus, about 5.6 percent water - en.wikipedia "LCROSS" - right ("a few percent").
* Discoverer 14 capsule caught in mid-air, 19 August 1960, first film from orbit - en.wikipedia - right.
* Morowitz and Sagan, Nature 215, 1967 - the paper (search) - right.
* Parker 1958; launch 12 August 2018; corona April 2021; 24 December 2024 at about 6.1 million km; carbon shield -
  en.wikipedia "Parker Solar Probe" - right.
* Hayabusa2 rovers on Ryugu 21 September 2018 - en.wikipedia "Hayabusa2" - date right, "first to move across" ->
  "first working rovers on an asteroid".
* TSS-1R - en.wikipedia "STS-75" - more than 19 km, about 3,500 V, current melted the tether -> corrected; day not
  given -> month only.
* Melosh mirror ablation - search (Cambridge / Strathclyde papers citing Melosh and Nemchinov, Nature 1993, and the
  1994 chapter) -> year and authors corrected.
* Taylor, "Paraterraforming - the worldhouse concept", JBIS 45 (1992) 341-352 - ADS - right.
* Remote Agent, Deep Space 1, May 1999, first AI control without human supervision - en.wikipedia "Deep Space 1",
  JPL release (search) - right; "for days" dropped.
* New Horizons 14 July 2015, about 1 kbit/s per transmitter, last Pluto data 25 October 2016 - en.wikipedia - right.
* ATS-1 full-disk picture 11 December 1966 from geostationary orbit; DSCOVR launched 11 February 2015 to L1, EPIC
  daily images (posted from September 2015) - en.wikipedia "ATS-1", "Deep Space Climate Observatory" - right as now
  worded.
* New subjects: Songs of the Humpback Whale 1970, Roger Payne, helped start "Save the Whales" - en.wikipedia (album) -
  right. Earth's hum, background free oscillations found 1998 (Suda, Nawa, Fukao, Science) - search (Nature 2004 and
  reviews) - right. Finsen Nobel 1903 for light treatment of lupus vulgaris; Rollier's heliotherapy institute at
  Leysin 1903, bone tuberculosis - en.wikipedia - right. Went's phytotron, Earhart Plant Research Laboratory,
  Caltech 1949 - en.wikipedia "Phytotron", "Frits Warmolt Went" (search) - right.

Not checked (author's sources in `notes_BZ.md`): lunar soil oxygen share, Sadoway's molten oxide electrolysis and
NASA's simulant tests, Clarke 1945, Spudis and Lavoie 2011, ZBLAN fibres, Greaves 2020, Le Verrier / Einstein /
Shapiro / Cassini, hydrogen and oxygen boiling points, JWST sunshield, Daedalus helium-3 and Palaszewski, Webb 1968 and
Newman's BioSuit, Wiener 1948, Sputnik Planitia and Zubrin / McKay 1993.

## For the coordinator

1. The validator's R9-Z2 counts only terrain-gated belt buildings (3 of 8); with feature gates allowed in place of the
   terrain (guide 6.7) it should count those too - a tool fault, not a batch fault.
2. `notes_BZ.md` (the author's) still lists the four old subjects; this file supersedes it (a pointer line was added
   at its end).
3. BQ's The Kuiper Lantern and BZ's Fusion Hearth both burn ice deuterium in the far dark; angles now differ
   (daylight wonder against power plant). Nothing for BQ to change.

## To be seen in the game

The gates on the player's map (above): a deep-space city near a giant (outer terrain, small moons), one among
asteroids, one beyond Neptune. The four new icons and the Wild Worlds Trust splash. The Lagrange Port Authority's
+4 gold on every Lunar Water Depot.

## Follow-up: decision 18 caps (2026-11-15 late)

Wild Worlds Trust maintenance -10 -> -5 percent (summary changed; Strategy "lower upkeep" still true). No other BZ
building carries maintenance or stability (checked in the generated XML: one `iMaintenanceModifier`, no
`iRevIdxLocal`). Re-run: `verify_bz: ERRORS 0, WARNINGS 0`; `validate_r9.py staging\BZ` -> `ERRORS: 0  WARNINGS: 4`
(R9-Z2, a known validator fault, left as it is).
