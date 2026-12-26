# R6 fact check - space wonders and stories (AS, AW, AB space entries, art_AS.tsv)

Checked 2026-11-13 by r6-facts (space). Every text in scope was read in full. Only claims that need action are
listed. Verdicts: FALSE, OUTDATED, DISPUTED, OVERSTATED, OK-but-imprecise. The correction column gives the
wording I would use.

Totals: FALSE 6, OUTDATED 1, DISPUTED 1, OVERSTATED 4, OK-but-imprecise 11 (23 rows).

## 1. AS - `staging\AS\XML\GameText\Modules\Horizons\Horizons_AS_CIV4GameText.xml`

| item | claim as written | verdict | correction | source |
|---|---|---|---|---|
| VALHALLA | "a bright, smooth centre some 360 km across" | DISPUTED (most likely an error) | "a bright, smooth centre some 600 km across". NASA's Voyager caption gives about 600 km. Wikipedia's 360 km has no citation and looks like a miles/km mix-up (600 km = 370 mi). AW and AB both say 600, so the three files disagree. | https://science.nasa.gov/image-detail/pia00080-2 ; https://pds-rings.seti.org/press_releases/pages/PIA00xxx/PIA00080.html |
| TYCHO | "Surveyor 7 landed on its northern rim in January 1968" | FALSE | "Surveyor 7 landed on its ejecta, about 30 km north of the rim, in January 1968" | https://science.nasa.gov/mission/surveyor-7 ; https://www.lroc.asu.edu/images/534 |
| TYCHO | "At full Moon they can be seen from Earth with binoculars" | OK-but-imprecise | "At full Moon they can be seen from Earth with the naked eye". The rays are a classic naked-eye sight, and AW and AB both say naked eye. | https://en.wikipedia.org/wiki/Tycho_(lunar_crater) |
| SHANGRI_LA | "the sand is not rock: it is grains of organic material that settled out of Titan's thick orange haze" | OVERSTATED | "the sand is probably not rock but grains of organic material that settled out of Titan's thick orange haze". The composition is inferred from radar and spectra, not sampled. AW already says "probably". | https://sci.esa.int/web/cassini-huygens/-/49878-cassini-s-radar-observes-titan-s-tropical-dune-fields |
| HALLEY | "The Giotto probe saw its nucleus in March 1986" | OK-but-imprecise (attribution) | "The Soviet Vega probes and then Europe's Giotto saw its nucleus in March 1986". Vega 1 and 2 imaged it first, on 6 and 9 March, and their positions helped aim Giotto. Optional, but it gives the Vega teams their due. | https://nssdc.gsfc.nasa.gov/nmc/spacecraft/display.action?id=1984-125A ; https://www.esa.int/Science_Exploration/Space_Science/Giotto_overview |

All other checkable claims in AS were confirmed. Items checked include: Loki (Juno flybys Dec 2023 and Feb 2024 at about
1,500 km, "smooth as glass"); Conamara (plates up to 13 km in PIA00591, 20 Feb and 16 Dec 1997, Clipper);
Enceladus (about 500 km wide, four stripes about 130 km long and about 35 km apart, 2005, 49-50 km dive,
phosphate); Wunda (131 km, Voyager 2 Jan 1986, CO2 idea, Aboriginal dark spirit); Triton (about 38 K, about 8 km
high, at least four plumes per Soderblom 1990, Hili and Mahilani, one tail grew to more than 150 km per Hansen
1990); Valhalla's rings (about 1,900 km per Greeley 2000; NASA's Voyager caption says about 1,500, so either is
defensible), Voyager 1, its 2-4 Gyr age; Caloris (1,550 km, every second perihelion, MESSENGER Jan 2008); Maxwell (Arecibo 1967, about 11
km, Cleopatra, three non-female names); Valles; Olympus; GRS (1831, 2024 study, 2017 size, Juno depth); the Hexagon;
the GDS; Arrokoth; and Halley (1705, 1758, 240 BC, aphelion Dec 2023, 2061). The central-peak height of Tycho
("about 2 km") is hedged, and sources give 1.6-2.5 km.

## 2. AW - `staging\AW\XML\GameText\Modules\Horizons\Horizons_AW_CIV4GameText.xml`

| item | claim as written | verdict | correction | source |
|---|---|---|---|---|
| LOKI_PATERA | "On 8 March 1979 Linda Morabito ... was processing a Voyager 1 picture of Io" | FALSE (date) | "On 9 March 1979 Linda Morabito ... was processing a Voyager 1 picture of Io, taken the day before to fix the course of the spacecraft". In her own account she processed the image four days after the 5 March encounter, and the image was taken the previous day (8 March). Her name and her role as navigation engineer are correct. | https://arxiv.org/abs/1211.2554 ; https://en.wikipedia.org/wiki/Linda_A._Morabito |
| LOKI_PATERA | "days after three scientists had predicted that tides heat Io" | OK-but-imprecise | "a week after three scientists had published a prediction that tides heat Io". Peale, Cassen and Reynolds were published in Science on 2 March 1979. | https://arxiv.org/abs/1211.2554 |
| SHACKLETON | "In 2008 the Japanese orbiter Kaguya photographed the floor by light scattered from the rim and saw no sheet of ice" | FALSE (date) | "In late 2007 the Japanese orbiter Kaguya photographed the floor by light scattered from the rim; the pictures, published in 2008, showed no sheet of ice". The images were taken Oct-Dec 2007 (a JAXA figure is dated 19 Nov 2007), and Haruyama et al. were published in Science in Oct 2008. | https://global.jaxa.jp/press/2008/10/20081024_kaguya_e.html |
| CONAMARA_CHAOS | "In 1996 and 1997 the Galileo spacecraft sent back pictures of a patch of Europa..." | OK-but-imprecise | "In 1997 the Galileo spacecraft sent back pictures...". The Conamara images were taken on 20 Feb and 16 Dec 1997. I found no 1996 image of the region, and AS says 1997. | https://science.nasa.gov/photojournal/pj-europa-ice-rafts |
| TYCHO | "Apollo 17 rocks thought to come from its blast suggest the impact happened about 100 million years ago" | OK-but-imprecise | "Apollo 17 samples of a landslide thought to have been set off by debris from Tycho suggest the impact happened about 100 million years ago". The dated rocks are not Tycho ejecta. AS states this correctly. | https://en.wikipedia.org/wiki/Tycho_(lunar_crater) |
| GREAT_DARK_SPOT | "Neptune was found in 1846 by Johann Galle at Berlin, searching where Urbain Le Verrier had calculated it must be" | OK-but-imprecise (attribution) | "Neptune was found in 1846 by Johann Galle and his student Heinrich d'Arrest at Berlin, searching where Urbain Le Verrier had calculated it must be". d'Arrest suggested checking the new star chart that made the find possible. | https://en.wikipedia.org/wiki/Discovery_of_Neptune |
| GREAT_DARK_SPOT | "Other dark spots have come and gone since, the latest found in 2018" | OK-but-imprecise | "the latest large one found in 2018". Hubble saw a smaller spot appear beside it in January 2020 ("dark spot jr.", possibly a fragment). | https://www.aura-astronomy.org/blog/2020/12/15/dark-storm-on-neptune-reverses-direction-possibly-shedding-a-fragment/ |
| HALLEY | "it is stitched into the Bayeux Tapestry of 1066" | OK-but-imprecise | "it is stitched into the Bayeux Tapestry, blazing over the England of 1066". The tapestry was made in the 1070s. | https://en.wikipedia.org/wiki/Bayeux_Tapestry |

All other checkable claims in AW were confirmed. Items checked include: Surveyor 7 on 10 Jan 1968 "on its northern debris" (this
wording is right); the LRO boulder of about 120 m (2011); Shackleton's 21 km width and more than 4 km depth, and
LRO 2012 with both readings; Caloris; Maxwell (Arecibo 1960s, the summit about 380 C, radar-bright "perhaps");
Olympus (Schiaparelli, Mariner 9 Nov 1971, the summits above the dust); Valles; GRS (Cassini 1665-1713, 1831, the
2024 study, about 3 Earths in the 1870s, Juno 2017); Valhalla (600 km, 1,900 km, the 2003 HOPE study); the Hexagon
(Godfrey, Cassini infrared then sunlight, blue to gold); Shangri-La (Hubble 1990s, Huygens Jan 2005, Dragonfly);
Enceladus (28 Oct 2015 at 49 km, salts, silica, H2, libration); Wunda; Triton (Lassell 10 Oct 1846 = 17 days after
Neptune, retrograde, 25 Aug 1989); Halley (240 BC, Palitzsch, Giotto 596 km on 14 Mar 1986); and Arrokoth. The
forward-looking choices all stay within what science considers plausible and use no invented quotations.

## 3. AB - space "Wonder of Nature" entries, Rover Trail and Planetary Park (`staging\AB\XML\GameText\Modules\Horizons\Horizons_AB_CIV4GameText.xml`)

| item | claim as written | verdict | correction | source |
|---|---|---|---|---|
| WONDER_OF_NATURE_VALHALLA | "ringed by ridges and troughs that reach out nearly four thousand kilometres" | FALSE | "ringed by ridges and troughs that span nearly four thousand kilometres". The whole structure is about 3,800 km across, and the rings reach about 1,900 km from the centre. | https://en.wikipedia.org/wiki/Valhalla_(crater) |
| WONDER_OF_NATURE_TYCHO | "In 1968 the Surveyor 7 lander set down on its rim" | FALSE | "In 1968 the Surveyor 7 lander set down on its ejecta, just north of the crater" | https://science.nasa.gov/mission/surveyor-7 |
| WONDER_OF_NATURE_SHACKLETON | "Its floor has not seen sunlight for billions of years and may hold water ice" | OVERSTATED | "Its floor has probably not seen sunlight for billions of years and may hold water ice". AS has the hedge. | https://en.wikipedia.org/wiki/Shackleton_(crater) |
| WONDER_OF_NATURE_SHANGRI_LA | "long, straight dunes up to a hundred metres high, made not of quartz but of grains of frozen organic material" | OVERSTATED | "long, straight dunes about a hundred metres high, made not of quartz but probably of grains of organic material". The composition is inferred. "Up to" understates them, since heights are typically about 100 m and some are higher. | https://sci.esa.int/web/cassini-huygens/-/49878-cassini-s-radar-observes-titan-s-tropical-dune-fields |
| PLANETARY_PARK | "The idea of protecting a landscape for its own sake was born with Yellowstone in 1872" | OVERSTATED | "The idea of protecting a landscape for its own sake gave the world its first national park, Yellowstone, in 1872". The Yosemite Grant of 1864 came earlier, and AB's own notes cite it for the Sequoias. The Outer Space Treaty and Cockell & Horneck 2004 (Space Policy 20:291) are correct. | https://www.nps.gov/yell/learn/historyculture/index.htm ; https://www.research.ed.ac.uk/en/publications/a-planetary-park-system-for-mars/ |
| ROVER_TRAIL | "Lunokhod 1 on the Moon in 1970, Sojourner on Mars in 1997, and Spirit, Opportunity, Curiosity and Perseverance after them" | OK-but-imprecise (attribution) | "...Sojourner on Mars in 1997, and many since, from Spirit, Opportunity, Curiosity and Perseverance to China's Yutu rovers and Zhurong". The list now reads as if only American rovers followed and leaves out Lunokhod 2, Yutu, Yutu-2, Zhurong and Pragyan. | https://en.wikipedia.org/wiki/List_of_artificial_objects_on_extra-terrestrial_surfaces |
| WONDER_OF_NATURE_SATURN_HEXAGON | "Voyager saw it in 1981" | OK-but-imprecise | "Voyager pictures of 1980 and 1981 caught it". This is the AS and AW wording; it was recognised only in 1988. | https://en.wikipedia.org/wiki/Saturn%27s_hexagon |
| WONDER_OF_NATURE_OLYMPUS_MONS | "The largest volcano known in the Solar System" | OK-but-imprecise | "The tallest volcano known in the Solar System" (the AS wording). Alba Mons covers more ground, so "largest" depends on the measure. | https://en.wikipedia.org/wiki/Olympus_Mons |
| WONDER_OF_NATURE_TRITON_GEYSERS | "Settlers wait for each spring's plumes" | OK-but-imprecise | "Settlers wait out the long seasons for the plumes" (or similar). Triton's seasons last decades, so "each spring" implies a yearly event. Voyager saw the plumes in late southern spring, near summer. | https://en.wikipedia.org/wiki/Climate_of_Triton |

All other checkable claims in AB were confirmed. Items checked include: Caloris 1,550 km and the hot poles; Maxwell about 11 km, "the
only Venus feature named after a man" (correct: Alpha and Beta Regio are the other non-female names); Valles; GRS
(at least 190 years, shrunk to less than half); Loki ("most powerful volcano on Io", overturns every year or two,
Morabito 1979); Conamara; Enceladus; Wunda (Umbriel's features are named after dark spirits); the GDS; Triton
(captured, debated mechanism); Halley (76 years, 240 BC, 1066, 1758, Giotto, 15 km); Arrokoth; and Rover Trail's
Lunokhod 1 (1970), Sojourner (1997) and LRVs (1971-72). Huygens' "damp ground strewn with pebbles of ice" is
right.

## 4. art_AS.tsv - only errors that would make the model or picture wrong

| item | brief as written | verdict | correction | source |
|---|---|---|---|---|
| hz_nw_triton_geysers model (and the splash, by implication) | "dark fan-shaped streaks all pointing the same way as the streamers" | FALSE | Point the ground fans away from the streamers. The plume tails at about 8 km blow WEST, but the surface streaks point mostly NORTH-EAST (average 59 degrees from north). The low-level winds blow roughly opposite to the winds at plume-top height, and this is a known Voyager result. Keep the vertical rise and the sharp bend at the top, with all the streamers going one way. | https://pubs.usgs.gov/publication/70015765 (Hansen et al. 1990, Science) ; https://en.wikipedia.org/wiki/Climate_of_Triton |
| hz_nw_arrokoth model | "smaller lobe: a slightly thicker flattened lump (about 16 x 14 x 10)"; larger lobe "21 x 20 x 9" | OUTDATED | Make the small lobe (Weeyo) roughly spherical and the large lobe (Wenu) a flattened but thicker pancake, with a volume ratio of about 2:1. Porter et al. 2026, "The Shape of (486958) Arrokoth", revise the 2020 model ("significantly thicker and of larger volume", "Weeyo is roughly spherical"). If the 2020 numbers are kept, the small lobe is 15 x 14 x 10, not 16. | https://arxiv.org/abs/2605.30069 ; https://www.astro.umd.edu/~dphamil/research/reprints/spencer_etal_2020_arrokoth_g&g.pdf |

All other briefs check out. Items checked include: 4 tiger stripes, evenly spaced, blue-green only in enhanced colour; the GRS turning
anticlockwise (southern-hemisphere anticyclone) with its turbulent wake to the west; the regular hexagon with a
polar vortex and a gold interior after 2016; the GDS about 2:1 with white companion clouds on its southern edge
(Voyager); Maxwell's steep west and gentle east with the double-ring Cleopatra on the east; Olympus with a nest of
about six calderas, the basal scarp and an aureole on one side; Valles with Noctis Labyrinthus at the western end;
Caloris with the Pantheon Fossae radiating from near the centre; Tycho's depth ratio of about 1/18 with terraces, a central
peak and rays; Shackleton as a simple bowl; Titan's dunes running E-W and diverting around obstacles; Valhalla's broken
rings with bright crater dots; Wunda near the edge of the sunlit face as Voyager saw it; Loki as a horseshoe around a
large island; Halley as a 15 x 8 x 8 dark peanut (coma flagged as licence).

## 5. The same fact given differently in two files

| fact | AS | AW | AB | settle on |
|---|---|---|---|---|
| Valhalla centre | 360 km | about 600 km | some 600 km | about 600 km (NASA) |
| Tycho rays seen | with binoculars | without a telescope | naked eye | naked eye |
| Surveyor 7 site | northern rim | northern debris | its rim | on the ejecta north of the rim |
| Conamara pictures | Feb and Dec 1997 | 1996 and 1997 | - | 1997 |
| Hexagon first pictures | 1980 and 1981 | 1980 and 1981 | 1981 | 1980 and 1981 |
| Olympus Mons | tallest volcano | - | largest volcano | tallest |
| Nix Olympica | "the Snows of Olympus" | "the Snow of Olympus" | - | either (literally "Snow"); harmless |

Invented quotations: none found. People are named correctly. Linda Morabito is named in all three files, and AW
gives her role correctly. The only attribution gaps are d'Arrest (AW), the Vega probes (AS) and the non-US rovers
(AB), all listed above as optional.
