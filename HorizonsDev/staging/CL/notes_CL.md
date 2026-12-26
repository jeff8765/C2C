# Batch CL - "the Lens" (optics and the sciences of seeing), round 8 "Crescendo"

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cl.py`; the batch's
own rules are checked by `_work\verify_cl.py`. Re-run after any change (or after the plan moves a technology):

    python HZ\staging\CL\_work\gen_cl.py
    python HZ\staging\CL\_work\verify_cl.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CL"

State 2026-11-15: verify_cl `0 problems`; validate_r8 `ERRORS: 0 WARNINGS: 0`; `names_r8.py --batch CL`: 0 clashes;
the twelve great-people names are in no other staged batch.

## Decisions (DECISIONS_R8.md applied)

* **Capstone name.** The school is alive today ("Institut d'optique Graduate School"), so the display name is its
  historical founding body in English: **Institute of Theoretical and Applied Optics** (Institut d'optique theorique
  et appliquee, board 1917, school 1920). Type fixed: `BUILDING_HZ_CAPSTONE_LENS`.
* **Arrows may move (rule 6).** No pedia says which technology a CL technology grows out of; neighbours appear only as
  history (Ptolemy's geocentric astronomy, the coal gas of Heidelberg's street lamps, composites under the
  microscope). The "it leads to ..." clause of every technology `_STRATEGY` is GENERATED from the plan's `required_by`
  (`strategy_text()`), so a re-run follows the architect. `verify_cl.py` reads the current plan and reports any
  required_by technology the pedia does not name (Spectroscopy -> Periodic Law, added by the plan on 2026-11-15, is
  in the text).
* **Story overlap (rule 5).** Batch ZE tells Hall's secret doublet, the opticians Scarlett, Mann and Bass and
  Dollond's patent dispute ("The secret in two halves"), the Vestal fire lit by a mirror, and the Galileo fly-by
  ("Is there life on Earth?"). My pedias keep none of those anecdotes (Achromatic Lenses: Hall first, Dollond
  patent and Copley Medal only).
* **No Classical wonder.** The planned "Han magic mirror" was dropped: Wikipedia (Chinese magic mirror) dates such
  mirrors to "at least the 5th century", the Han date being only "claimed". Euclid's Elements (HC) and the Almagest
  already stand for the Greek books. Catoptrics unlocks the Mirror Maker's Workshop (and is a goody-hut technology).
* **Photography (theme G51).** Camera Works and the Henry Draper Catalogue carry `TechTypes` TECH_PHOTOGRAPHY; costs
  follow the most advanced cost column (Camera Works: Photography's 62 -> 630; Draper: Spectroscopy's 65).
* **Space (rule 8).** The thread ends in the Nanotech era: two ordinary space buildings (exactly CISLUNAR +
  SOLAR_SYSTEM, `iHurryCostModifier` 10000, cost table at cost column 109 = 4,655). The one per-citizen effect is
  0.15 research per citizen (about +68 research at 450 citizens; the Starshade Flotilla wonder gives 0.5).
* No units (no lens technology plainly brings one), no Preparedness, no new specialists (not a thread of those).
  Switch `USE_TRADITION = True`; the block stands immediately before `<MapCategoryTypes>`.

## Technologies (plan rows; texts in the GameText file)

| tech | cost col | advisor | flavours | effect |
|---|---|---|---|---|
| Catoptrics (Cla) | 40 | science | science 5, culture 3, gold 2 | `bGoodyTech:1` |
| Achromatic Lenses (Ren) | 51 | science | science 6, gold 2, military 2 | - |
| Spectroscopy (Ind) | 65 | science | science 8, production 2 | - |
| Electron Microscopy (Ato) | 85 | science | science 7, growth 3 | - |
| Photolithography (Ato) | 85 | economy | production 6, science 4, gold 3 | - |
| Adaptive Optics (Inf) | 95 | science | science 7, military 2, growth 1 | - |
| Exo-Earth Imaging (Nan) | 109 | science | science 8, culture 3 | - |

## Buildings (9 ordinary, 4 World Wonders, 1 National Wonder; all Earth unless "space")

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Mirror Maker's Workshop | REG | Catoptrics | 280 | +1 gold, +1 culture, +1 happy with Silver Wares; obsolete at Rapid Prototyping | Bronze Wares / Silver Wares / Glassware; Trading Post or Shopping District |
| Optical Instrument Maker | REG | Achromatic Lenses | 410 | +1 gold, +2 research, 1 Engineer slot, +2 XP for ships, education 3 | Glassware + Brass Wares |
| Camera Works | REG | Achromatic Lenses + Photography | 630 | +3 gold, +2 culture, +1 production | Optical Instrument Maker in city, Glassware, Brass Wares |
| Great Dorpat Refractor | WW | Achromatic Lenses | 2460 | +5 research, +3 culture (doubles), every Observatory +1 research, Great Scientist 2, education 8, tourism 3 | pop 6, Optical Instrument Maker |
| Spectral Analysis Laboratory | REG | Spectroscopy | 710 | -5 gold, +4 research, 1 Scientist slot, +4 research at Quantum Physics and +4 at Cosmology (TechCommerceChanges, hundredths: `CvCity.cpp` 12229, `CvTeam.cpp` 5719), education 6 | Glassware; University or Observatory |
| Henry Draper Catalogue | WW | Spectroscopy + Photography | 4260 | +6 research, +2 culture (doubles), 2 free Scientists, Great Scientist 2, education 10, tourism 2 | pop 8; Observatory or Spectral Analysis Laboratory |
| Electron Microscope Suite | REG | Electron Microscopy | 1685 | -8 gold, +4 research (+4 at Nanotechnology), +1 health, 1 Doctor slot, disease -10, education 5 | power; Laboratory, Hospital or University |
| Institute of Theoretical and Applied Optics | NW capstone | Electron Microscopy | 3370 | every Optical Instrument Maker +1 gold +1 research, every Spectral Analysis Laboratory +2 research; +4 research, +3 culture, 2 Engineer slots, Great Scientist 1, education 10; Tradition of the Lens | 2 Optical Instrument Makers + 2 Spectral Analysis Laboratories in the empire (neither obsoletes; counts scale with map size) |
| Photomask Shop | REG | Photolithography | 1685 | +5 percent production, +3 gold, +2 research | power; Factory (Microchips) or Electronics Manufacturing District (its replacement) |
| Laser Guide Star Station | REG | Adaptive Optics | 2625 | -5 gold, +3 research, +10 percent research, 1 Scientist slot, education 5 | power, Observatory |
| Very Large Telescope | WW | Adaptive Optics | 15750 | +20 research, +4 culture (doubles), 2 free Scientists, every Laser Guide Star Station +3 research, Great Scientist 2, education 10, tourism 3 | pop 10, Laser Guide Star Station |
| Nulling Interferometer Array | REG space | Exo-Earth Imaging | 4655 | +15 research, +0.15 research per citizen, 1 Scientist slot | Cislunar or Deep Space Telescope |
| Biosignature Laboratory | REG space | Exo-Earth Imaging | 4655 | +10 research, +10 culture, 1 Scientist slot, education 5 | - |
| Habitable Worlds Observatory | WW | Exo-Earth Imaging | 27930 | +30 research, +15 culture, +10 percent research, every Biosignature Laboratory +10 research, every Nulling Interferometer Array +5 research, Great Scientist 3, education 15, tourism 3 | pop 12, power, Commercial Spaceport |

Envelope: ordinary buildings against Barber Shop, Porcelain and Tailor Shop (col 38-39), Printer's Workshop and
Portrait Painter (51), Anatomy Lab, Astrobiology Lab, Meteorite Lab and Robotics Lab (the house style of labs:
gold upkeep, +5 research, a scientist, education 6, tech bonuses), MRI Lab, Factory (Microchips), CAD Studio (84),
Think Tank (93); space against Orbital Lyceum (+25 research +10 percent, 2 scientists) and Vacuum Lithography Hall
(+10 gold +30 research). Wonders against Copernicus' Observatory, Leeuwenhoek's Microscopes, Book of Optics,
Mount Wilson (+16 research, every Observatory +2), European Extremely Large Telescope (+35 research, every
Observatory +5), Sloan Digital Sky Survey, ET Discovery and Zurich-Orbital. Where unsure I stayed below.

## Re-home proposal (`rehome_CL.tsv`)

| type | old | new | verdict |
|---|---|---|---|
| BUILDING_HZ_STARSHADE_FLOTILLA (round 6, batch AO) | Optronics (cost col 114) | Exo-Earth Imaging (109) | `rehome_check.py` against TECH_LUNAR_TRADE (live, cost column 109; the tool does not know round-8 technologies, exit 3): SAFE-EARLIER, nothing stranded; its event EVENTTRIGGER_HZ_AO_ALPHA_CEN_A still waits for Photonic Satellites; iCost 30755 stays; no Python names it. The round-6 guide page (batch AG) lists it under Optronics: a regenerated page would follow. |

Not proposed: European Extremely Large Telescope (a telescope, not the technique), Vacuum Lithography Hall (a cislunar
hall; Photolithography lies before any space city), Factory (Microchips) (the mod's goods-factory pattern; my
Photomask Shop is the mask trade, not chip making), Optometrist, Leeuwenhoek's Microscopes, Book of Optics,
Photography Studio (their own technologies).

## Quotations (all checked against the text named)

* Catoptrics - Seneca, Naturales Quaestiones I.6.5, trans. John Clarke, Physical Science in the Time of Nero (1910),
  pp. 29-30: "Letters, however small and dim, are comparatively large and distinct when seen through a glass globe
  filled with water." Verbatim in the archive.org scan (physicalsciencei00seneiala).
* Achromatic Lenses - Isaac Newton, Opticks, Book I, Part I, Prop. VIII (4th ed. 1730, Project Gutenberg 33504):
  "Seeing therefore the Improvement of Telescopes of given lengths by Refractions is desperate; I contrived
  heretofore a Perspective by Reflexion..." (sentence continues "using instead of an Object-glass a concave Metal").
* Spectroscopy - Auguste Comte, The Positive Philosophy, freely translated and condensed by Harriet Martineau (1853),
  vol. I, book II (astronomy), chapter I; verbatim in the 3rd edition (1893, archive.org positivephilosop01comtuoft):
  "We see how we may determine their forms, their distances, their bulk, and their motions, but we can never know
  anything of their chemical or mineralogical structure." (In Martineau the sentence speaks of the planets.)
* Electron Microscopy - Richard Feynman, "There's Plenty of Room at the Bottom", annual meeting of the American
  Physical Society at Caltech, 29 December 1959, Engineering and Science 23:5 (February 1960), transcript at
  zyvex.com: "It is very easy to answer many of these fundamental biological questions; you just look at the thing!"
* Photolithography - Gordon E. Moore, "Cramming More Components onto Integrated Circuits", Electronics, 19 April 1965,
  pp. 114-117 (IEEE reprint 1998, text at cs.utexas.edu): "Such a density of components can be achieved by present
  optical techniques and does not require the more exotic techniques..." (continues "such as electron beam
  operations").
* Adaptive Optics - Jane Taylor, "The Star", Rhymes for the Nursery (1806), Wikisource text: "Twinkle, twinkle,
  little star, How I wonder what you are!" (the line break of the poem becomes a space).
* Exo-Earth Imaging - Epicurus, Letter to Herodotus, Diogenes Laertius X.45, trans. R. D. Hicks (Loeb 1925),
  Wikisource: "Moreover, there is an infinite number of worlds, some like this world, others unlike it."

## Sources of the facts

English Wikipedia, raw wikitext read on 2026-11-15 (web search was exhausted; pages fetched directly): Catoptrics,
Euclid's Optics, Diocles (mathematician), Hero of Alexandria, Optics (Ptolemy), Mirror (Qijia bronze mirrors; Roman
silver; speculum to the 19th century; Pliny on Sidon; no glass mirror before the 3rd century), Chinese magic mirror,
Achromatic lens, Chester Moore Hall (1729 or 1733), John Dollond (Copley 1758, optician to George III 1761, Peter
1750 / John 1752), Jesse Ramsden (married Sarah Dollond 1765, patent share), Pierre-Louis Guinand, Joseph von
Fraunhofer (574 lines 1814; Bavaria overtook England), Joseph Jackson Lister, Great refractor and University of
Tartu Old Observatory (1824, 24 cm, German equatorial mount, "first modern achromatic refracting telescope", Struve
Arc), Friedrich Georg Wilhelm von Struve (2,714 double stars 1824-1837, first parallax of Vega), Fraunhofer lines,
Gustav Kirchhoff, Robert Bunsen, Bunsen burner (Heidelberg coal-gas street lighting, coal gas), Caesium (1860),
Rubidium (1861), Helium and Norman Lockyer (1868; Ramsay 1895), Thallium (1861, Crookes and Lamy), Indium (1863),
Gallium (1875, two violet lines, Mendeleev's prediction), Anders Jonas Angstrom (solar spectrum map 1868), Vesto
Slipher (1912), Henry Draper and Henry Draper Catalogue (Vega 1872; Memorial 1886; 5,000 a month 1912-15; nine
volumes 1918-24; 225,300 stars), Harvard Computers, Electron microscope (Busch 1926; Knoll and Ruska 1931, 1933;
Siemens 1938), Ernst Ruska, Max Knoll, Hans Busch, Tobacco mosaic virus (1939), Ribosome (Palade, mid-1950s),
Scanning tunneling microscope (1981, Nobel 1986), IBM (atoms) (1989, 35 xenon atoms, San Jose), Scanning electron
microscope (Stereoscan 1965), Cryo-electron microscopy (Nobel 2017), Photolithography (Niepce bitumen 1820s;
wavelengths), Jay W. Lathrop (fuze laboratory, Kodak resist on germanium, award 1958), Planar process (Hoerni 1959),
Intel 4004 (1971, 2,300 transistors), EUV lithography (high-volume 2019, tin droplets), Photomask (rubylith,
reticle, step-and-repeat, silica and chromium, e-beam writers), Adaptive optics (Babcock 1953; Cold War tracking of
Soviet satellites; practical in the 1990s; single cones in the living eye), Horace W. Babcock, Laser guide star,
Sodium layer (80-105 km, meteors), Very Large Telescope (Mapuche names, 1998-2000, three times sharper than Hubble),
2M1207b (April 2004, about 170 light-years), HR 8799 (13 November 2008, Keck and Gemini, adaptive optics),
Coronagraph (10^-10 contrast), Bernard Lyot (coronagraph, 1930s), New Worlds Mission (starshade, 72,000 km),
Habitable Worlds Observatory (decadal survey, LUVOIR and HabEx, 6-8 m, at least 25 worlds, 2040s, at least 11
billion dollars), Large Interferometer For Exoplanets (2017, ETH Zurich, four collectors and a combiner), Nuller
(Bracewell 1978, half-wave shift), Darwin (spacecraft), Biosignature (oxygen false positives; oxygen with methane in
disequilibrium), Institut d'optique Graduate School (Gramont and Chretien 1916, board November 1917, school 1920,
oldest in the world, STEREO and Solar Orbiter mirrors), Charles Fabry, Henri Chretien (Ritchey-Chretien), Petzval
lens (1840, Voigtlander, 22 times the light, under a minute), Vincent Chevalier (Niepce's camera box), Antonia Maury,
Ernst Abbe and the people of gp_names_CL.tsv (dates from their articles).

## What I am unsure of

* Not separately sourced (common knowledge, kept general): the diffraction limit "about a fifth of a micrometre";
  flint glass being lead glass; ultramicrotome sections cut with diamond knives and stained with heavy metals; that
  mask defects repeat on every chip; "golden beams" of laser guide stars at Hawaiian observatories; that the
  Adaptive Optics Facility at Paranal fires several lasers (the article says "the first 22-watt sodium laser of the
  Adaptive Optics Facility").
* Balance: the Great Dorpat Refractor is on the generous side for 2,460 hammers (Observatory bonus empire-wide);
  Photomask Shop's +5 percent production is a deliberate industrial reward. The capstone's counts (2 + 2) scale with
  map size; I did not set `bForceNoPrereqScaling`.
* The Starshade Flotilla re-home (round 6) also suits DV; the coordinator decides.
* Tool note: `tools\rehome_check.py` does not know round-8 technologies (already reported by other authors);
  I used a live technology of the same cost column, as DECISIONS_R8 rule 1 allows.
