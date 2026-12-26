# Batch RZ - "the Dome" (round 11 thread: astronomy and cosmology) - notes

Author `r11-rz`, 2026-11-28. Generator `_work\gen_rz.py` (ONE table; never hand-edit the XML), checker
`_work\verify_rz.py`, fact check `_work\factcheck_RZ.md`. Scout page `content\r11\scout\dome.md`.

## 1. The list (written first)

T = 8 `must` technologies. Spares (Astronomical Tables, Stellar Astrophysics, Sky Surveys) are not placed: nothing
written for them. cost_col: plan where it has the row, else PROVISIONAL (era median of live techs).

| # | technology (era) | cost_col | items |
|---|---|---|---|
| 1 | TECH_HZ_STAR_CATALOGUES Star Catalogues (Classical) | 36 (plan) | REG Astronomers' Terrace; WW Lingtai of Luoyang |
| 2 | TECH_HZ_NAKED_EYE_OBSERVATORIES Naked-Eye Observatories (Medieval) | 49 (plan) | REG Mural Quadrant; WW Maragheh Observatory; re-home Uraniborg |
| 3 | TECH_HZ_CELESTIAL_MECHANICS Celestial Mechanics (Renaissance) | 55 prov. | REG Orrery Workshop; WW Principia; unit Geodesic Mission |
| 4 | TECH_HZ_ASTROPHOTOGRAPHY Astrophotography (Industrial) | 67 prov. | REG Plate Measuring Bureau; WW Yerkes Observatory; capstone NW Astronomical Society of London (BUILDING_HZ_CAPSTONE_DOME); unit Eclipse Expedition |
| 5 | TECH_HZ_HELIOPHYSICS Heliophysics (Atomic) | 79 prov. | REG Solar Tower Telescope |
| 6 | TECH_HZ_SPACE_TELESCOPES Space Telescopes (Atomic) | 79 prov. | REG Space Telescope Operations Centre; re-homes James Webb Space Telescope, Kepler Space Telescope |
| 7 | TECH_HZ_MULTI_MESSENGER_ASTRONOMY Multi-Messenger Astronomy (Information) | 92 prov. | REG Cosmic Ray Observatory; re-homes LIGO, Neutrino Observatory |
| 8 | TECH_HZ_HYPERTELESCOPES Hypertelescopes (Transhuman) | 115 prov. | space REG Formation-Flying Mirror Array, space REG Stellar Imager; re-home The Hypertelescope (BQ) |

Counts: 9 ordinary (2 space), 4 World Wonders, 1 National Wonder (capstone), 2 units, 6 re-home proposals, 12
great-people names, 2 hints. Effects and gates: the generator table (the run prints one summary line per item).

## 2. Decisions

- **Plan state.** At the last generation (2026-11-28 ~05:05) `TECH_PLAN_R11.tsv` was being written and held two RZ
  rows: Star Catalogues (x 40, cost_col 36) and Naked-Eye Observatories (x 57, cost_col 49). The other six are
  PROVISIONAL (era medians: Renaissance 55, Industrial 67, Atomic 79, Information 92, Transhuman 115). `gen_rz.py`
  reads the plan at every run: re-run it once the plan is complete (prices and the "it leads to ..." strategy lines
  follow automatically). No `weave\plan_by_thread_r11.tsv` existed. No RZ technology dropped, no spare placed so far.
- **Tradition.** `PROMOTION_HZ_TRADITION_DOME` (batch NA) is not staged yet and validate_r11 refuses an unknown
  identifier, so the generator writes the capstone's `FreePromoTypes` block only once the promotion exists (live or
  in `staging\NA`) and prints `TRADITION PENDING` until then. RE-RUN `gen_rz.py` after NA is staged.
- **Ownership.** Round 8 CL already has the Dorpat Refractor, Henry Draper Catalogue, Very Large Telescope, Laser
  Guide Star Station, Nulling Interferometer Array, Habitable Worlds Observatory; TK has Greenwich; TC the Paris
  Observatory, Cassini survey and Struve arc; core / pack have Almagest, Copernicus' Observatory, Uraniborg,
  Cheomseongdae, Mount Wilson, Arecibo, Planetarium, Radio Telescope, JWST, Kepler, E-ELT, ATLAST, Hubble (project),
  Gaia (project), SKA, Event Horizon Telescope, LIGO, Neutrino Observatory, Gravity Wave Detector, Sloan, Le Verrier
  Institute, Spaceguard, The Hypertelescope, Solar Gravitational Lens and about 38 round-9 BS instruments. RZ takes only
  what is missing. "Transit of Venus Expeditions" is a live PJ project, so the Renaissance unit is the Geodesic Mission.
- **Re-homes (`rehome_RZ.tsv`, 6 rows).** Uraniborg -> Naked-Eye Observatories; James Webb and Kepler Space Telescopes
  -> Space Telescopes (this answers the scout's doubt: the technology carries live JWST / Kepler; Hubble is a project
  and projects are never re-homed); LIGO and Neutrino Observatory -> Multi-Messenger Astronomy; The Hypertelescope
  (BQ) -> Hypertelescopes. All are live at column 25 or later. rehome_check.py answers exit 3 for draft techs, so each
  row was run against a live tech at the provisional cost column (verdicts in the table: 4 SAFE-EARLIER, 2 SAFE-LATER).
  Re-run with the real techs when the plan is complete (Naked-Eye is now cost_col 49: Uraniborg d -3, still earlier).
  Because of the re-homes Space Telescopes, Multi-Messenger and Hypertelescopes get no NEW wonder.
- **Units.** Both are deep copies of the live Survey Party (UA, recon, Explorer model); edits: Type, texts, PrereqTech,
  iCost, iCombat, UnitUpgrades, FreePromotions, art define (Type + Button only). Geodesic Mission (s12; Guerilla I+II,
  Sentry) upgrades to the Eclipse Expedition (s14; Woodsman I, Sentry I+II), which upgrades to the live Long-Range
  Patrol (x90, Atomic). Upgrade-hiding rule: both targets are later. No live unit gets an edge into ours (no merge
  file). The clone's old weapon SubCombatTypes are kept (they decide promotions; the Survey Party has them too). Cost:
  Geodesic Mission = median unit cost at cost_col 55 (475); the medians at cost_col 66-67 are skewed by hero units
  (2960 at 66), so the Eclipse Expedition takes 560 by role (Polar Party 450 at x72, Motorcycle 630 at x79).
- **No obsolescence.** No RZ Earth building obsoletes, so the XR retirement rule does not apply. Live Earth
  observatories list `POLLUTION_BLACKENED_SKIES` as a replacement (light pollution); ours do not (coordinator's call).
- **Tech effects.** Only Star Catalogues has one (`bGoodyTech:1`, Classical); 7 of 8 are empty.

## 3. Numbers

House rule at cost_col (`content\r8\cost_levels_r8.tsv` rule_REG / rule_NW / rule_WW). Values by
`tools\wonder_rebalance.py value()` (verify_rz.py prints them): Lingtai 11.7 per 1,000 hammers (Classical median 7.97),
Maragheh 9.4 (Medieval 6.71), Principia 7.3 (Renaissance 4.07), Yerkes 8.2 (Industrial 5.63). Capstone: investment =
own iCost + 2 Terraces + 2 Mural Quadrants = 2,786; target 1.5 x 5.63 x 2.786 = 23.5; value 46.1. Ordinary Earth
buildings sit in the live envelope (Astrology School, Observatory, Planetarium, Physics Lab, Astronomical Database,
Neutrino Observatory, read with showb.py).

## 4. Space buildings and the round-9 caps (ROUND9_GUIDE 5; by hand and by verify_rz.py)

| building | categories | cap it sits under | numbers |
|---|---|---|---|
| Formation-Flying Mirror Array | CISLUNAR + SOLAR_SYSTEM | Transhuman ordinary: flat commerce <= 60, slots <= 2, no percent, no food, no per-citizen | +40 research +5 culture = 45; 1 Scientist slot |
| Stellar Imager | CISLUNAR + SOLAR_SYSTEM | Transhuman ordinary: flat commerce <= 60; one percent modifier <= 3 | +5 gold +30 research = 35; +3 percent research |

Both: iHurryCostModifier 10000, ratings 1/1/1/1, conquest 66. Gates: the Array needs a live Cislunar Telescope
(CISLUNAR) or Deep Space Telescope (SOLAR_SYSTEM); the Imager needs the Array. Round-9 peers: Stellar Occultation
Network (+5 g +35 r, slot), Astrophotonic Spectrograph (+40 r, +3 percent), Gravitational-Wave Triangle (+60 r +10 c, slot).

## 5. Sources (every historical claim; second-source check in `_work\factcheck_RZ.md`)

Technologies
- TECH_HZ_STAR_CATALOGUES: Shi Shen / Gan De (Britannica "Chinese astronomy"; Needham, Science and Civilisation in
  China III); Hipparchus about 850 stars, precession (F. Schironi, "Hipparchus' Star Catalogues", arXiv 2410.19228;
  Live Science 2022); Almagest 1,022 stars in 48 constellations, al-Sufi about 964 (Wikipedia "Almagest", "Book of
  Fixed Stars"). Quote: Pliny NH II.24, Bostock and Riley 1855 (wording seen in a search result quoting that version).
- TECH_HZ_NAKED_EYE_OBSERVATORIES: Maragheh 1259 (UCLA Iran Gazetteer; Wikipedia); Gaocheng 1276, Shoushi calendar
  1281 (Wikipedia "Gaocheng Astronomical Observatory", "Guo Shoujing"); Ulugh Beg's observatory 1420s, Fakhri arc
  about 40 m (Wikipedia "Ulugh Beg Observatory"); Uraniborg 1576 (Wikipedia). Quote: Psalm 19:1 KJV.
- TECH_HZ_CELESTIAL_MECHANICS: Principia 1687, Halley paid (Wikipedia "Philosophiae Naturalis Principia
  Mathematica"); comet seen 25 December 1758 (Palitzsch), Clairaut's computation (Wikipedia "Halley's Comet");
  Laplace 1799-1825; Neptune 23 September 1846 within about a degree of Le Verrier's place (Wikipedia "Discovery of
  Neptune"). Quote: General Scholium, Motte 1729 (Wikisource).
- TECH_HZ_ASTROPHOTOGRAPHY: Draper's Moon March 1840; Bond and Whipple, Vega 1850; Henry Draper, Orion 1880 (Wikipedia
  "Astrophotography"); Carte du Ciel 1887, about 20 observatories (Wikipedia "Carte du Ciel"); Leavitt 1912 (Harvard
  Circular 173; Wikipedia "Period-luminosity relation"). Quote wording as Wikipedia quotes it (original not compared).
- TECH_HZ_HELIOPHYSICS: Lyot's coronagraph 1930, Pic du Midi (Wikipedia "Bernard Lyot"); Carrington 1 September 1859
  (MNRAS 20, 13; NASA pwg.gsfc.nasa.gov/Education/whcarr.html; National Academies "Storms from the Sun"); Biermann
  1951, Parker 1958, Mariner 2 1962 (Wikipedia "Solar wind"); SOHO 1995 at L1; Parker Solar Probe perihelion 24
  December 2024, about 6.1 million km (NASA). Quote: Carrington, as quoted by NASA and the National Academies.
- TECH_HZ_SPACE_TELESCOPES: Spitzer 1946 RAND appendix (NASA "Lyman Spitzer: making space for Hubble"; 1990 reprint,
  rwoconne.github.io pdf); Uhuru 12 December 1970 from Kenya; Hubble 24 April 1990, five servicing missions; Chandra
  1999, Spitzer 2003, Kepler 2009 (about 150,000 stars), JWST 25 December 2021 at L2 (NASA / Wikipedia mission pages).
  Quote: as printed by NASA and Discover (with "new").
- TECH_HZ_MULTI_MESSENGER_ASTRONOMY: Pauli's letter of 4 December 1930; Cowan and Reines 1956; Davis at Homestake from
  1968 (Wikipedia "Homestake experiment"); SN 1987A neutrinos 23 February 1987 (Kamiokande II, IMB, Baksan); IceCube
  completed December 2010; GW150914 on 14 September 2015; GW170817 on 17 August 2017, about 70 observatories (LIGO,
  Wikipedia); LISA adopted by ESA in 2024, launch planned about 2035. Quote: Brown, Physics Today 31 (9), 1978.
- TECH_HZ_HYPERTELESCOPES: Fizeau 1868; Michelson and Pease, Betelgeuse 13 December 1920 with the 20-ft interferometer
  on the 100-inch (Wikipedia "Michelson stellar interferometer"); Labeyrie, first two-telescope optical fringes at
  Nice 1975, hypertelescope 1996 (A&A Suppl. 118, 517); Stellar Imager (arXiv astro-ph/0606411); Exo-Earth Imager
  (Labeyrie 1999). Quote: Herschel to Thomas Campbell, 1813 (Beattie, Life and Letters of Thomas Campbell, 1849).

Buildings
- BUILDING_HZ_ASTRONOMERS_TERRACE: Babylonian astronomical diaries from 652 BC (Wikipedia "Babylonian astronomical
  diaries"); Chinese observation terraces (lingtai, below); Hipparchus on Rhodes (Ptolemy, Almagest).
- BUILDING_HZ_LINGTAI_OF_LUOYANG: built AD 56 (Wikipedia "Old City of Luoyang"; astronomicalheritage.net theme 10);
  south of the city beside the Mingtang and Biyong, excavated 1972-1982 (chinaculture.org content_36844); Zhang Heng
  chief astronomer 115-120 and 126-133, water-driven armillary sphere, Ling Xian 2,500 stars (Wikipedia "Zhang Heng";
  MacTutor).
- BUILDING_HZ_MURAL_QUADRANT: al-Urdi's Maragheh quadrant about 4.3 m radius (ancient-history-sites; Wikipedia
  "Maragheh observatory"); Ulugh Beg's arc about 40 m; Tycho's painted mural quadrant (Astronomiae instauratae
  mechanica, 1598); Flamsteed's mural arc 1689 (Wikipedia "Mural instrument").
- BUILDING_HZ_MARAGHEH_OBSERVATORY: 1259, Hulagu, al-Tusi, al-Urdi, library, Zij-i Ilkhani after about twelve years,
  Tusi couple (Wikipedia; Cambridge "Astronomy and Astrology in the Islamic World"); excavations 1972, 1975, 1976 by
  Parviz Varjavand (UCLA Iran Gazetteer; Iranian Studies review of Varjavand 1987).
- BUILDING_HZ_ORRERY_WORKSHOP: Graham and Tompion about 1704, Rowley for the 4th Earl of Orrery (Wikipedia "Orrery");
  Wright of Derby about 1766 (Derby Museum); Eise Eisinga Planetarium 1774-1781 (UNESCO World Heritage, 2023).
- BUILDING_HZ_PRINCIPIA: 5 July 1687, Pepys's imprimatur, Halley's visit 1684, editions 1713 and 1726 (Wikipedia
  "Philosophiae Naturalis Principia Mathematica").
- BUILDING_HZ_PLATE_MEASURING_BUREAU: Harvard computers from 1881, Fleming, Cannon, Leavitt, about 500,000 plates
  (Wikipedia "Harvard Computers"; Harvard DASCH); Carte du Ciel measuring bureaus and the Astrographic Catalogue
  (Wikipedia "Carte du Ciel").
- BUILDING_HZ_YERKES_OBSERVATORY: opened 21 October 1897, 40-inch Clark lens, largest refractor (Wikipedia "Yerkes
  Observatory"; University of Chicago timeline); Hale and the Astrophysical Journal 1895; Barnard at Yerkes (Georgia
  Tech Barnard exhibit); Schlesinger's photographic parallaxes 1903-1905; Hubble's thesis 1917.
- BUILDING_HZ_CAPSTONE_DOME: 12 January 1820, fourteen men, Freemasons' Tavern; charter 7 March 1831; first gold medals
  1824 (Babbage, Encke); Monthly Notices 1827; Caroline Herschel and Mary Somerville honorary members 1835 (RAS "A
  brief history"; MacTutor "Royal Astronomical Society"; Dreyer, History of the RAS, 1923, archive.org). William
  Herschel as first president: the Duke of Somerset was elected first and resigned under pressure from Banks (one
  source); Herschel is the usual "first president" (wording "became its first president").
- BUILDING_HZ_SOLAR_TOWER_TELESCOPE: Mount Wilson 60-ft tower 1907, sunspot magnetism 1908, 150-ft tower 1912
  (Wikipedia "Mount Wilson Observatory"); Einstein Tower (Wikipedia); McMath-Pierce 1962 (NSO).
- BUILDING_HZ_SPACE_TELESCOPE_OPERATIONS_CENTRE: STScI founded 1981 in Baltimore, operates Hubble and JWST (Wikipedia
  "Space Telescope Science Institute").
- BUILDING_HZ_COSMIC_RAY_OBSERVATORY: Hess 1912, Auger 1938 air showers, Pierre Auger Observatory completed 2008, 1,600
  detectors over 3,000 km2, extragalactic origin (Science, 2017) (Wikipedia "Pierre Auger Observatory").
- BUILDING_HZ_FORMATION_FLYING_MIRROR_ARRAY: Labeyrie's hypertelescope (sources above); the rest is extrapolation.
- BUILDING_HZ_STELLAR_IMAGER: Carpenter et al., "The Stellar Imager (SI) Vision Mission", arXiv astro-ph/0606411
  (20-30 one-metre mirrors, UV, baselines 100-1000 m; Lockheed Martin / NASA Goddard).

Units
- UNIT_HZ_GEODESIC_MISSION: French Geodesic Mission 1735-1744 (Bouguer, Godin, La Condamine, Jorge Juan, Ulloa) and
  the Lapland expedition 1736-1737 (Maupertuis) (Wikipedia "French Geodesic Mission", "Arc measurement").
- UNIT_HZ_ECLIPSE_EXPEDITION: 18 July 1860, De la Rue (Rivabellosa) and Secchi (Desierto de las Palmas); 18 August 1868,
  Janssen at Guntur, helium; 29 May 1919, Principe and Sobral, Eddington (Wikipedia "Solar eclipse of July 18, 1860",
  "Solar eclipse of August 18, 1868", "Eddington experiment").

Great-people names: dates from Wikipedia biographies; all dead; none in `names_existing_r11.tsv`.

## 6. For other batches

- Projects (JB): Carte du Ciel (1887), Parker Solar Probe, LISA (Gaia is live). Stories (EA-EC): a quest "Neptune
  Prediction"; an event "the comet returns" after Celestial Mechanics (Halley 1758). Civics (ID): an Education civic
  "Royal Observatory". Improvements (WN): "Dark Sky Reserve"; a space "Interferometer Station". (Scout's ideas.)
- Wonder batches PA / PB / PC: Jantar Mantar (Jaipur, 1720s-1730s), the Gaocheng gnomon tower (1276) and the Ulugh
  Beg Observatory (Samarkand, 1420s) are free names and not taken by RZ (one wonder per technology here).

## 7. Doubts / for the coordinator

- Re-run `gen_rz.py` when the plan is complete and again when NA is staged (prices, strategy lines, tradition block),
  and re-run the six re-home rows through rehome_check.py with the real techs.
- Kepler Space Telescope re-home: a space telescope, but its purpose was exoplanets - keep it on Exoplanet Discovery if
  preferred.
- Tool gaps: validate_r11 does not know the round-9 space caps (section 4 by hand) nor PROMOTION_HZ_TRADITION_*.
- The Space Telescope Operations Centre text names the Space Telescope Science Institute, a living organisation, only
  as the model of such centres (not as the item's name).

## Review (r11-rev-t4, 2026-11-28, final plan)

See `_work\review_RZ.md`: capstone trimmed to the own-cost capstone rule with bForceNoPrereqScaling; re-homes Uraniborg, James Webb, Neutrino Observatory, The Hypertelescope accepted, LIGO (RISKY) and Kepler (stays) refused; Leavitt quotation re-worded to the en.wikiquote text of the Circular; Geodesic Mission cost 420; tree-claim endings removed.
