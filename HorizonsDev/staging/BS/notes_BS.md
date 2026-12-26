# Batch BS "Instruments" (round 9 "Firmament") - notes

> Reviewed 2026-11-15: see content/r9/review/REVIEW_BS.md for the subjects and texts changed in review; where this file and the review differ, the review and _work/table_bs.md are current.

Observing science for orbital cities: telescopes, detectors, probe and sample-return programmes, sky surveys, timing
and navigation. 33 buildings on the 33 BS slots of `SLOTS_R9.tsv`: 28 ordinary, 5 National Wonders (Nanotech 2,
Transhuman 1, Stellar 2). All list exactly `MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`.

Files (all written by `_work\gen_bs.py`, except this one):
`Modules\Horizons\Horizons_BS_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_BS_CIV4GameText.xml`,
`art_BS.tsv` (33 icons + 5 National Wonder splashes), `_work\table_bs.md` (the full table with costs and effects),
`_work\verify_bs.py` (the batch's own rules, read from the generated XML).

## What was made

| name | class | technology | effect |
|---|---|---|---|
| Laser Ranging Station | REG | Automated Traffic | +20 research, +5 gold |
| Orbital Sample Receiving Facility | NW | Prototyped Pathogens | +40 research, +10 culture, +2 health, 2 Scientist slots, -10 disease, Great Scientist 2 |
| Holographic Star Atlas | REG | Holographics | +15 research, +10 culture, +1 happiness, +10 education |
| Asteroseismology Observatory | REG | Acoustophoresis | +25 research, 1 Scientist slot |
| Citizen Sky Survey | REG | Media Hivemind | +15 research, +5 culture, +1 happiness, +10 education |
| Interplanetary Tracking Network | NW | Interplanetary Internet | +30 research, +25 gold, +10 espionage, -5 percent maintenance; needs Laser Ranging Station |
| Radio-Quiet Array | REG | Amplified Wavelengths | +30 research, 1 Scientist slot |
| Sunshielded Infrared Telescope | REG | Photon Thermodynamics | +25 research, +3 percent research; needs a Cislunar or Deep Space Telescope |
| Quantum Repeater Telescope | REG | Quantum Computing | +30 research, +5 espionage; telescope gate |
| Solar Irradiance Monitor | REG | Solar Geoengineering (moved, see below) | +20 research, +10 gold |
| Earth Resources Survey | REG | Planetary Economics | +20 gold, +15 research |
| Active Optics Bay | REG | Cybernetics | +20 research, +5 production, 1 Engineer slot; telescope gate |
| Transient Alert Exchange | REG | Cybersocial Integration | +25 research, +5 culture, +10 education |
| Lyot Coronagraph Telescope | REG | Exo-Earth Imaging | +30 research, +5 culture; telescope gate |
| Laue Lens Telescope | REG | Supercharged Crystallography | +35 research |
| Plume Sampling Program | REG | Ocean World Exploration | +35 research, +5 culture, 1 Scientist slot |
| Office of the Interplanetary Almanac | NW | Pulsar Navigation | +50 research, +40 gold, -10 percent maintenance, Great Scientist 2; needs live Pulsar Timing Station |
| Stellar Occultation Network | REG | Kuiper Belt Exploration | +35 research, +5 gold, 1 Scientist slot |
| Earth's Attic Survey | REG | Novo Paleontology | +30 research, +15 culture, +10 education, Great Scientist 1 |
| Heliocentric Positioning Beacons | REG | Astrogation Constellation | +20 research, +15 gold, +5 production |
| Astrophotonic Spectrograph | REG | Optronics | +40 research, +3 percent research |
| Orbiting Guide Star | REG | Photonic Satellites | +40 research, +5 culture |
| Asteroid Neutrino Observatory | REG | Subterranean Exploration | +45 research, 2 Scientist slots |
| Optical Background Probe | REG | Interstellar Precursors | +40 research, +10 culture |
| Molecular Line Observatory | REG | Molecular Scanning | +45 research, Great Scientist 2 |
| Planetary Climate Watch | REG | Planetary Terraforming | +45 research, +15 gold, +1 health |
| Gravitational-Wave Triangle | REG | Interstellar Laser Links | +60 research, +10 culture, 1 Scientist slot |
| Deep Field Telescope | REG | Cosmic Perspective | +50 research, +20 culture, +2 happiness |
| Nearby Stars Survey | REG | Interstellar Deceleration | +60 research, 1 Scientist slot |
| Cosmic Shear Survey | REG | Gravitational Lensing | +65 research, Great Scientist 2 |
| Far Planet Search | NW | Planet Scouting | +100 research, +30 culture, 2 Scientist slots, Great Scientist 3; needs Stellar Occultation Network |
| Space Heritage Survey | REG | Astroanthropology | +40 research, +30 culture, +15 education, +5 tourism |
| Bureau of Planetary Charts | NW | Planet Scanning | +90 research, +40 gold, +5 percent research; needs Planetary Climate Watch |

Totals in one city with all 33: flat research about 1,270 (Nanotech 380, Transhuman 380, Stellar 510), gold 250,
culture 175, espionage 15; research modifiers 3+3+5 = 11 percent (only three buildings carry one, to leave room for
batch BL under the 40 percent test of guide 5); happiness 5, health 3; Scientist slots 13, Engineer slots 1; great-
people points on 6 buildings (the cap). No food, no per-citizen effect, no trade route, no free anything.

Gates: four Nanotech telescopes need `BUILDING_CISLUNAR_TELESCOPE` or `BUILDING_DEEP_SPACE_TELESCOPE`
(`PrereqOrBuildings`, as the live Nulling Interferometer Array does; the deep-space one comes at x138, so a cislunar
habitat can build them in Nanotech and a deep-space colony from Deep Space Colonies on). The NWs need a building in the
city: own BS buildings (Laser Ranging Station, Stellar Occultation Network, Planetary Climate Watch) and the live
`BUILDING_HZ_PULSAR_TIMING_STATION` (same technology, both orbital categories). The Orbital Sample Receiving Facility
has no gate.

## Slot move (1 of 6 allowed)

* Battlefield Sports (Nanotech, cost column 108) -> **Solar Geoengineering** (`TECH_HZ_SOLAR_GEOENGINEERING`, Nanotech,
  cost column 107; `cis_n` 0, `deep_n` 0): sports and war games have no honest observing-science subject; measuring
  sunlight is the instrument every solar-geoengineering scheme needs (Solar Irradiance Monitor).

Other slots kept with a one-sentence link stated in the pedia (Acoustophoresis: the physics of standing sound waves
used by asteroseismology; Prototyped Pathogens: the containment methods of a sample receiving facility; Cybersocial
Integration: human and machine judgement in the alert exchange; Planetary Economics: Earth-resources surveys for the
markets).

## Sources of the facts in the texts

Checked from memory against standard references; the six least certain were checked on the web on 2026-11-15
(marked *web*). Corrections made after checking: SEXTANT accuracy is 10 km (not 16 km); Landolt is planned for launch
in 2029 (its selection year could not be confirmed, so the text gives none).

* Laser ranging: first satellite laser ranging to Beacon Explorer-B (Explorer 22), NASA Goddard, October 1964; lunar
  retroreflectors of Apollo 11, 14, 15 and Lunokhod 1 and 2; lunar recession about 3.8 cm a year (Wikipedia "Lunar Laser
  Ranging experiments", "Satellite laser ranging").
* Sample receiving: Lunar Receiving Laboratory, 21-day Apollo 11 quarantine, quarantine ended after Apollo 14
  (Wikipedia "Lunar Receiving Laboratory"); Outer Space Treaty 1967 Article IX ("adverse changes in the environment of
  the Earth resulting from the introduction of extraterrestrial matter").
* Holography: Dennis Gabor 1947, Nobel Prize 1971 (nobelprize.org). Gaia launched 19 December 2013; DR3 June 2022,
  about 1.8 billion sources (ESA Gaia pages).
* Asteroseismology: CoRoT 2006, Kepler 2009; Bedding et al., Nature 471, 608 (2011), gravity modes separate
  hydrogen- from helium-burning red giants.
* Citizen science: AAVSO founded 1911; Galaxy Zoo launched July 2007, more than 50 million classifications by more
  than 150,000 people in its first year (*web*: zooniverse.org Galaxy Zoo results page; Time).
* Deep Space Network: established December 1963; Goldstone, Madrid, Canberra; 70 m dishes; Voyagers launched 1977
  (NASA DSN pages).
* Radio-quiet: Radio Astronomy Explorer 2 (Explorer 49), lunar orbit 1973, Moon shields Earth's radio noise;
  Netherlands-China Low-Frequency Explorer on Queqiao, launched May 2018 (Wikipedia "Explorer 49", "Queqiao").
* Infrared cooling: IRAS 1983, about ten months; Spitzer launched 2003, helium exhausted 2009, warm mission with the
  two shortest IRAC channels; JWST launched 25 December 2021, five-layer tennis-court sunshield, mirror below about
  50 K (NASA JWST pages).
* Quantum telescopes: D. Gottesman, T. Jennewein, S. Croke, "Longer-baseline telescopes using quantum repeaters",
  Phys. Rev. Lett. 109, 070503 (2012).
* Solar irradiance: continuous record since Nimbus 7 (1978); about 0.1 percent cycle variation; 1,361 W/m2 (Kopp and
  Lean, Geophys. Res. Lett. 38, 2011); DSCOVR at L1 since 2015.
* Landsat: ERTS-1 launched 23 July 1972, renamed Landsat 1; Henderson, Storeygard and Weil, "Measuring Economic
  Growth from Outer Space", American Economic Review 102(2), 2012.
* Active optics: Norbert Wiener, Cybernetics (1948); ESO New Technology Telescope, first light 1989; JWST 18 segments,
  alignment completed 2022.
* Transients: GRB Coordinates Network (renamed General Coordinates Network), since the 1990s; Vera C. Rubin
  Observatory first images June 2025, about ten million alerts a night expected (Rubin Observatory pages).
* Coronagraph: Bernard Lyot 1930 (first observations 1931, Pic du Midi); SOHO LASCO since 1995; ten-billion contrast
  for an Earth twin in visible light (Habitable Worlds Observatory literature).
* Laue lens: Max von Laue 1912, Nobel 1914; CLAIRE balloon flight 14 June 2001 from Gap-Tallard (French Alps), Crab
  Nebula observed through the lens (*web*: stratocat.com.ar GAT-20010614; arXiv 1007.4308).
* Enceladus: plumes found by Cassini 2005; last close flyby E21 on 28 October 2015 at 49 km; molecular hydrogen
  (Waite et al., Science 2017); phosphates (Postberg et al., Nature 2023).
* Almanac: Nevil Maskelyne, first Nautical Almanac for 1767 published 1766; pulsars discovered at Cambridge 1967;
  SEXTANT/NICER November 2017, real-time solution better than 10 km (*web*: NASA NTRS 20180003358; arXiv 1711.08507).
* Occultations: Pluto atmosphere, Kuiper Airborne Observatory, 9 June 1988; (486958) Arrokoth occultation in Argentina
  17 July 2017; New Horizons flyby 1 January 2019 (NASA New Horizons pages).
* Earth's attic: J. C. Armstrong, L. E. Wells, G. Gonzalez, "Rummaging through Earth's Attic for Remains of Ancient
  Life", Icarus 160 (2002); Bellucci et al., Earth and Planetary Science Letters 510 (2019), Apollo 14 sample 14321.
* GPS: full operational capability 1995; MMS GPS fix at 116,300 miles (about 187,000 km), 2019 (*web*: NASA Goddard
  2019 feature); lunar-surface GNSS fix by the LuGRE receiver on a commercial lander, March 2025 (named without its
  brand in the text).
* Photonic lantern: S. G. Leon-Saval, T. A. Birks, J. Bland-Hawthorn, M. Englund, Optics Letters 30 (2005).
* Guide stars: sodium laser guide stars at about 90 km; NASA Pioneers mission Landolt (George Mason University),
  artificial star in orbit to calibrate photometry, launch expected 2029 (*web*: Wikipedia "Landolt space mission").
* Neutrinos: Raymond Davis, Homestake mine, 4,850 ft (1,478 m), perchloroethylene; SN 1987A neutrinos 23 February 1987
  at Kamiokande-II and IMB (Morton salt mine, Ohio).
* Optical background: Pioneer 10 photopolarimeter (Toller 1983); New Horizons LORRI (Lauer et al., ApJ 2021) at more
  than 40 AU.
* Molecules: OH 1963, NH3 1968, H2O 1969; more than 200 interstellar molecules (CDMS list); glycolaldehyde 2000; C60
  2010; SWAS 1998, Herschel 2009.
* Terraforming: Sagan, "The Planet Venus", Science 133 (1961); McKay, Toon, Kasting, "Making Mars habitable", Nature
  352 (1991); Mars Reconnaissance Orbiter at Mars since 2006 (Mars Climate Sounder).
* Gravitational waves: GW150914 on 14 September 2015, about 1.3 billion light-years; LISA adopted by ESA January 2024,
  2.5 million km arms, picometre metrology.
* Deep fields: Hubble Deep Field, 18-28 December 1995, about 3,000 galaxies; Ultra Deep Field 2004, about 10,000; JWST
  first image (SMACS 0723) 11 July 2022.
* Nearby stars: Proxima Centauri 4.24 light-years; Proxima b announced 24 August 2016 (Anglada-Escude et al., Nature
  536), minimum mass about 1.07 Earth masses.
* Cosmic shear: first detections by four groups in 2000; Euclid launched 1 July 2023, more than a billion galaxies over
  about a third of the sky.
* Planet searches: Galle and Le Verrier, Neptune 1846, within about one degree; Tombaugh, Pluto, 18 February 1930;
  Batygin and Brown, Astronomical Journal 151 (2016).
* Heritage: Vanguard 1 launched 17 March 1958, oldest object in orbit; twelve moonwalkers; SQuARE on the ISS, six
  squares photographed daily for 60 days from January 2022 (*web*: Walsh et al., PLoS ONE 2024, PMC11305871).
* Charts: Riccioli and Grimaldi, Almagestum Novum (1651); IAU founded 1919, lunar names standardised 1935; USGS
  astrogeology branch founded by Eugene Shoemaker 1961.

## Doubts / for the coordinator

* Earth Resources Survey watches Earth from orbit; batch BZ's near-Earth line also has "Earth watching". Mine is a
  survey for markets (both categories, Planetary Economics). If BZ stages an Earth-observation building on the same
  idea, one of us should change subject.
* Orbital Sample Receiving Facility touches BM's "customs and quarantine docks"; mine is science (sample curation),
  not border control.
* Splash requests for National Wonders were written because ROUND8_GUIDE 14 asks for them; round 9's guide only
  says "wonders" - remove them if not wanted.
* `verify_bs.py` treats `PrereqOrBuildings` as satisfied when one alternative is reachable by the building's column
  (live Nulling Interferometer Array has the same pair).

## For a later round

Nothing needed outside the scope.
