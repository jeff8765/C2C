# R6 fact-check: AO (Outbound), AX (Worldships), AA (Spirit of the Age), AB (Landmarks, Earth part)

Checked on 2026-11-13 against the staged GameText files and each batch's `notes_<B>.md`. AB was also cross-read
against AN (feature pedias) and AV (feature events). Only claims that need action are listed. Verdicts: FALSE,
OUTDATED, DISPUTED, OVERSTATED, INCONSISTENT, OK-but-imprecise. "Eurocentric" marks a text that presents only Europe
as if it were the whole world.

Arithmetic used below: 1 AU = 8.3 light-minutes, 1 light-day = 173 AU, 0.2 c = 41.6 min per AU. Ecliptic latitudes
come from the stars' J2000 RA/Dec (SIMBAD): Alpha Cen -43, Barnard's +28, Eps Eri -28, Ross 128 -0.5, Tau Ceti -25,
Teegarden's +0.3 degrees. The interstellar wind blows from ecliptic longitude about 255 degrees (the heliosphere's nose).

---

## AO - Outbound (`Horizons_AO_CIV4GameText.xml`)

| item (text key) | claim as written | verdict | correction (suggested words) | source |
|---|---|---|---|---|
| `TXT_KEY_EVENT_TRIGGER_HZ_AO_HELIOPAUSE_1` | "the plasma instrument on **the older Voyager**" | FALSE | Voyager 2 is the older probe (launched 20 Aug 1977; Voyager 1 on 5 Sep 1977). Write "the farther Voyager" or "the faster Voyager". | https://science.nasa.gov/mission/voyager/frequently-asked-questions/ |
| same | "the **plasma instrument** ... has heard a new note" | OK-but-imprecise | Voyager 1's plasma science instrument failed in 1980; the "ringing" was picked up by the **plasma wave** instrument (oscillations heard April 2013, read back to the August 2012 crossing). Write "the plasma-wave receiver". | https://ui.adsabs.harvard.edu/abs/2013Sci...341.1489G |
| `TXT_KEY_BUILDING_HZ_SOLAR_GRAVITATIONAL_LENS_PEDIA` | "Slava Turyshev and Viktor Toth **of NASA's Jet Propulsion Laboratory**" | FALSE | Only Turyshev is at JPL; Toth is an independent physicist in Ottawa. Write "Slava Turyshev of NASA's Jet Propulsion Laboratory and the Canadian physicist Viktor Toth". | https://link.aps.org/accepted/10.1103/PhysRevD.101.044025 , https://crisp.sce.carleton.ca/index.php/people/vttoth |
| `TXT_KEY_EVENT_TRIGGER_HZ_AO_PROXIMA_FLYBY_1` | "**Twenty years ago** the laser array ... launched ... flew past Proxima b at a fifth of the speed of light ... The signal took more than four years to arrive." | FALSE (arithmetic) | 4.24 ly at 0.2 c is 21 years of flight, plus 4.2 years for the signal: the launch was about 25 years before the picture arrives. Write "A quarter of a century ago". (notes_AO itself says "20 years of flight + 4.2 years of signal".) | https://breakthroughinitiatives.org/initiative/3 |
| `TXT_KEY_EVENT_TRIGGER_HZ_AO_ANOTHER_EARTH_1` | "For half a year the lens telescope ... gathered a ring of light ... **Pale swirls move from one image to the next, as clouds would**" | OVERSTATED (physics) | Solar-lens image reconstruction integrates for months per image (Turyshev and Toth); clouds that change within days blur out of such an image. Keep the persistent features and drop the motion: "Pale patches blur where clouds would be; beneath them darker shapes stay where they are." | https://arxiv.org/abs/2012.05477 |
| `TXT_KEY_BUILDING_HZ_SAILBEAM_ARRAY_PEDIA` | "In 1962 and again in 1984 ... Robert Forward described interstellar sails driven by lasers in orbit near Mercury ... focused through a lens about a thousand kilometres wide" | OK-but-imprecise | The Mercury lasers and the 1,000 km Fresnel lens are from the 1984 paper (J. Spacecraft and Rockets 21, 187); 1962 was only the first suggestion of laser-pushed sails. Write "Robert Forward first suggested laser-pushed sails in 1962; in 1984 he described lasers in orbit near Mercury ...". | https://www.centauri-dreams.org/2005/05/18/fine-tuning-the-interstellar-lightsail/ |
| `TXT_KEY_EVENT_TRIGGER_HZ_AO_CARRIER_WAVE_1` | "one wrong command had turned its dish **a few degrees** away from home" | OK-but-imprecise | It was 2 degrees. Write "two degrees". | https://www.jpl.nasa.gov/news/nasa-mission-update-voyager-2-communications-pause |

AO, confirmed: Svalbard (2008, more than a million samples, the ICARDA withdrawal of 2015), Thanga's 2021 lunar ark
(6.7 million species, -180 / -196 C), Spitzer 1962 and Cash 2006 starshade, Starshade sizes and distances, Kare's
sailbeam, Starshot 2016, the Daedalus figures (1973-78, Bond, 250 pellets a second, 54,000 t, 12 percent of c, 50
years, 18 sub-probes, Jupiter helium-3), Opik 1932 and Oort 1950, Voyager 1 at about 160 bit/s and still under 200
AU, the 550 AU focus, Eshleman 1979, FOCAL, the heliopause dates 2012 / 2018 and "both still answering" (both
Voyagers are still in contact in November 2026), New Horizons (14 Jul 2015, last data October 2016), 6,000 confirmed
exoplanets in September 2025, K2-18 b still argued over, Project Ozma 1960 and the Wow! signal, Bracewell 1960,
Barnard's Star's four planets of 2024-25 (no fifth one by November 2026), TRAPPIST-1 e. Sailbeam's 0.2 c test sail
reaching Neptune in under a day and the heliopause in 3.5 days is correct arithmetic. Could not settle: the
**Alpha Centauri A candidate** - JWST was scheduled to look again in **August 2026**, and I found no published
result. The texts ("candidate", "not seen again in 2025") are right today; re-check before release, because a
confirmation or a null result would change `AO_ALPHA_CEN_A_1` and the AX Alpha Centauri pedia.

---

## AX - Worldships (`Horizons_AX_CIV4GameText.xml`)

| item (text key) | claim as written | verdict | correction (suggested words) | source |
|---|---|---|---|---|
| `TXT_KEY_EVENT_TRIGGER_HZ_AX_SILENCE_1` | "First the Sun stood between the city and the ship, **as it does once in every orbit of the city**" | FALSE for 4 of 6 ships | A solar conjunction can happen only if the destination lies near the ecliptic. That is true for Ross 128 (-0.5 degrees) and Teegarden's Star (+0.3 degrees). It is false for Alpha Centauri (-43), Barnard's Star (+28), Epsilon Eridani (-28) and Tau Ceti (-25): the Sun never comes within 20 degrees of those lines of sight. The letter is generic, so give it a cause that fits every ship: "First a storm on the Sun filled the band with noise; but when the storm passed, the silence went on." | https://simbad.cds.unistra.fr/simbad/ (coordinates; ecliptic latitude computed) |
| `TXT_KEY_EVENT_TRIGGER_HZ_AX_FIRST_CHILD_1` | "**her grandchildren's grandchildren will be the first to stand on another world**" | FALSE (arithmetic) | At about 30 years a generation, her grandchildren's grandchildren are born about 125 years into the voyage and die long before the shortest crossing (250 years) ends; the voyages take 250-440 years, so the landing is 8 to 15 generations away. Write "her descendants, ten generations on, will be the first ...", or "people she will never meet". | arithmetic from the texts' own voyage times |
| `TXT_KEY_EVENT_TRIGGER_HZ_AX_HELIOPAUSE_1` | "**About 120 times as far from the Sun as the Earth**, the worldship has passed the heliopause" (generic to all six ships) | OVERSTATED (physics) | 120 AU is where the Voyagers crossed, near the heliosphere's nose (ecliptic longitude about 255). Barnard's Star and Alpha Centauri ships fly roughly that way. The Epsilon Eridani, Tau Ceti and Teegarden's Star ships fly toward the tail side (longitudes about 17-50), where the boundary is much farther and its distance unknown (hundreds of AU or more), so "less than a day old" also fails there. Write "Somewhere beyond a hundred times the Earth's distance - about 120 where the Voyagers crossed, farther on other headings - the worldship has passed the heliopause", and make the lag "a day or so old". | https://ui.adsabs.harvard.edu/abs/2015ApJS..220...22M (interstellar flow direction) |
| `TXT_KEY_UNIT_HZ_WORLDSHIP_TAU_CETI_PEDIA` | "signs of four planets ... **two near the edges of its habitable zone**; catalogues still disagree ... and **they remain candidates**" | OUTDATED / OVERSTATED | The NASA Exoplanet Archive lists tau Cet g, h and f as "Confirmed Planet - Controversial" and tau Cet e as **Refuted** (false positive). So only one (f) is still near the habitable zone, and "remain candidates" contradicts the archive's main catalogue. Write "In 2017 astronomers reported signs of four planets a few times the mass of Earth. One has since been ruled out; the NASA archive counts the other three as confirmed but disputed, and the one near the outer edge of the habitable zone is among them." | https://exoplanetarchive.ipac.caltech.edu/overview/HR_509 |
| `TXT_KEY_EVENT_TRIGGER_HZ_AX_THE_FOCUS_1` | "The worldship **crossed that line** and, **for a few days**, its astronomers used it ... **moved too fast to hold the line**" | OVERSTATED (physics) | The focus is not a point to cross but a line that begins at about 550 AU and runs outward. A ship flying away from the Sun stays near that line indefinitely; what drifts is the patch of sky behind the Sun, because the ship's path is offset from the Sun's centre and it cannot steer. Write "At about 550 times the distance of the Earth from the Sun ... the worldship reached the start of the focal line, and its astronomers used it to look at the patch of sky behind the Sun. The image is crude: the ship was never built for this and could not steer to hold one target." | https://arxiv.org/abs/2012.05477 |
| `TXT_KEY_EVENT_TRIGGER_HZ_AX_SUN_A_STAR_1` | "as far from the Sun as Neptune ... the Sun **no longer shows a disc to the naked eye**" | OK-but-imprecise | At 30 AU the Sun is 64 arc-seconds wide, right at the eye's resolution limit (about 60"). Glare makes it look like a point, but strictly it is borderline. Either "barely shows a disc", or move the letter to Pluto's distance (40 AU, 48"; the light lag becomes "five and a half hours"). | https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html |
| `TXT_KEY_UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI_PEDIA` | "circles it **every seven and a half years**" | OK-but-imprecise | The period is about 7.3 years (2,671 days, Llop-Sayson et al. 2021; Mawet et al. 2019 7.37 yr). Write "about every seven and a third years". The mass "about as massive as Jupiter" is right: a 2025 reanalysis gives 0.98 Jupiter masses. | https://doi.org/10.3847/1538-3881/ac134a , https://arxiv.org/abs/2502.20561 |
| `TXT_KEY_UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR_PEDIA` | Chrysalis, "a generation ship of **a few thousand people**" | OK-but-imprecise | The design carries up to about 2,400 people. Write "of some two thousand people" or "up to 2,400 people". | https://www.discovermagazine.com/at-36-miles-long-this-conceptual-spaceship-could-carry-2-400-people-into-interstellar-space-47922 |

AX, confirmed: Orion 1958-65; Dyson 1968 (about 130 to more than 1,000 years to Alpha Centauri); distances 4.37 /
4.24 / 5.96 / 10.5 / 11.0 / 11.9 / 12.5 ly; Proxima b (2016) and d (confirmed by NIRPS in 2025); the Alpha Cen A
candidate wording (see the AO note: August 2026 result pending); Goddard's "Ultimate Migration" (January 1918, printed
1972); E. E. Barnard 1916 and the proper motion (a full Moon in about 180 years); van de Kamp and the 2018 super-Earth;
Barnard b 2024 and the four sub-Earths of 2025 under a week; Ran / AEgir 2015; Ozma 1960; Shepherd 1952; Ross 1926,
Ross 128 b (2017, 1.35 Earth masses minimum, 9.9 days, 1.38 times Earth's sunlight, nearest star in about 79,000
years); Bernal 1929; Tau Ceti's dust (about 10 times the Sun's); Bond and Martin 1984; Teegarden 2003, CARMENES 2019,
planet d 2024; Project Hyperion 2025 and Chrysalis first prize, about 400 years. Departure-hall magnitudes (Alpha
Centauri third-brightest; Barnard's Star mag 9.5, Ross 128 mag 11, Teegarden's 15 too faint for the eye) are correct.
The letters' light-lags (3 weeks, 5 weeks, 2 days, 2 months and 4 months round trip, 7 weeks, 3 days at 550 AU) are
self-consistent.

---

## AA - Spirit of the Age (`Horizons_AA_CIV4GameText.xml`)

| item (text key) | claim as written | verdict | correction (suggested words) | source |
|---|---|---|---|---|
| `TXT_KEY_BUILDING_HZ_SPIRIT_SWARM_PEDIA` | "humanity **at the start of the twenty-first century used about twenty trillion**" (watts) | FALSE | In 2000 world primary energy use averaged about 13-14 TW; it reached about 19-20 TW only in the 2020s. Write "humanity at the start of the twenty-first century used about fourteen trillion", or keep twenty and say "in the 2020s". | https://www.imf.org/-/media/files/publications/fandd/article/2022/december/picturethis-1222.pdf |
| same | "**Engineers later** preferred a swarm of separate orbiting collectors to a solid shell" | OK-but-imprecise | Dyson himself said in 1960 that a solid shell is mechanically impossible and meant "a loose collection or swarm of objects" (his reply letters in Science, 1960). Write "Dyson himself meant a swarm of separate orbiting collectors, not a solid shell, which could not hold together." | https://www.science.org/doi/10.1126/science.131.3414.1667 |
| `TXT_KEY_BUILDING_HZ_SPIRIT_LONG_VIEW_PEDIA` | Ise "rebuilt every twenty years, **with few interruptions**, for some thirteen centuries" | OVERSTATED | The cycle broke for about 123 years in the civil wars (1462-1585). Write "with one long break in the age of civil wars". | https://www.britannica.com/topic/Shikinen-sengu , https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9526 |
| `TXT_KEY_BUILDING_HZ_SPIRIT_CHIVALRY_PEDIA` | "the **romances** of Arthur and Roland" | OK-but-imprecise | The Song of Roland is a chanson de geste (heroic epic), not a romance. Write "the epics of Roland and the romances of Arthur". | https://www.britannica.com/topic/The-Song-of-Roland |
| `TXT_KEY_EVENT_TRIGGER_HZ_AGE_MEDIEVAL` | Every civilization's capital gets "the great roads of the old empire", "Bells ... from the church tower", "monks write music on ruled lines", "Castles rise on the hills" | OVERSTATED (Eurocentric) | This is the chronicle of the player's own capital, whatever the civilization, and it describes only Latin Europe. Keep it concrete but plural: "Bells and drums mark the hours from the towers, and in the monasteries and temples scribes write music and scripture so that a chant sung here can be sung the same way a month's ride away. Scholars teach that the heavens turn about the Earth in perfect spheres. Fortresses rise on the hills ..." | (editorial; Ptolemaic cosmology was shared by Latin and Islamic scholars) |
| `TXT_KEY_EVENT_TRIGGER_HZ_AGE_RENAISSANCE` | "Merchants keep their books in **Arabic numerals**"; "monastery libraries for lost Greek and Latin books" | OVERSTATED (Eurocentric) + OK-but-imprecise | The numerals are Indian in origin and reached Europe through Arabic scholarship: "Hindu-Arabic numerals". The whole chronicle is Italian Renaissance; for a non-European capital, widen one line, e.g. "Scholars hunt through old libraries for lost books of the ancients." | https://www.britannica.com/topic/Hindu-Arabic-numerals |
| `TXT_KEY_BUILDING_HZ_SPIRIT_DISCOVERY_PEDIA` | "Between the 1400s and the 1600s **sailors crossed the oceans that had kept the continents apart**" | OK-but-imprecise (Eurocentric framing) | The Indian Ocean (Zheng He's route) had linked Asia and Africa for many centuries, and Polynesians and the Norse had crossed oceans before. Write "sailors joined the oceans of the world into one network of routes". | https://www.britannica.com/biography/Zheng-He |

AA, confirmed: ards before 3000 BC (Uruk signs); Uluburun (about 1300 BC, about 10 t copper and 1 t tin, ebony, ivory,
amber, glass); Sumerian bookkeeping before 3000 BC; Royal Road about 2,500 km and Herodotus's couriers; Rome more than
80,000 km paved; Qin and Han roads; Confucius, Mozi, the Buddha, Socrates, Plato, Aristotle, the Academy about 300
years, Jaspers' Axial Age; Socrates in the agora; Cologne 1248-1880; furusiyya and samurai codes; the masterpiece
etymology; Zheng He 1405-33, 1492, 1498, 1522; Petrarch, Erasmus, Pico, studia humanitatis; Copernicus and Vesalius
1543, Newton 1687, Royal Society 1660; Newcomen 1712, Watt 1769; Chadwick 1842, Snow 1854; Smith 1776, Das Kapital
1867; Willow Run about one B-24 an hour; Bismarck 1880s, Beveridge 1942 and the five giants; Weinberg 1961;
ARPANET 1969, Berners-Lee 1989; containers, GATT, WTO; Silent Spring 1962, Earth Day 1970, Montreal 1987;
Haber-Bosch 1913, Borlaug 1970 ("nearly doubled" 1965-70 is the wording of the standard sources); life expectancy
about 32 (1900) and above 70 (2020); Jacquard 1804, Ford 1913 (12.5 h to 93 min), Unimate 1961; Clark and Chalmers
1998; Cairo toe, Gotz's iron hand, pacemaker 1958, Huxley 1957; O'Neill and the 1975 Ames study; Dyson 1960 and the
Sun's 3.8 x 10^26 W; pairidaeza, BIOS-3, Biosphere 2, ISS lettuce 2015; Long Now 1996. The Nanotech, Transhuman and
Stellar chronicles are clearly speculative (the 2012 BrainGate arm is real, as notes_AA says). Not flagged but
borderline: "The industrial age ran on borrowed money" (early British factories were mostly financed from profits and
family capital; railways did borrow) - author's call.

---

## AB - Landmark buildings, Earth part (`Horizons_AB_CIV4GameText.xml`), cross-read with AN and AV

| item (text key) | claim as written | verdict | correction (suggested words) | source |
|---|---|---|---|---|
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_MAELSTROM_PEDIA` | "Olaus Magnus mapped it **as a monster's mouth**" | FALSE + INCONSISTENT | On the Carta Marina (1539) the Moskstraumen is a whirlpool labelled "horrenda Caribdis" swallowing a ship; the sea monsters are drawn beside it, not as its mouth. AN says "a sea that swallows ships", AV "a ship goes down and a whale is being swallowed". Write "Olaus Magnus drew it on his map of 1539 as a whirlpool swallowing ships". | https://www.nationalgeographic.com/history/article/carta-marina-renaissance-sea-monsters , https://orkneymuseums.co.uk/?p=4566 |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_GREAT_BLUE_HOLE_PEDIA` | "In the ice ages it was a limestone cave on dry land; **as the sea rose the roof fell in**" | FALSE (sequence) + INCONSISTENT | The roof collapsed while the sea stood low; the rising sea then flooded the sinkhole (stalactites formed in air 153,000-15,000 years ago). AN: "its roof fell in, and when the ice melted the sea poured in"; AV: "the sea rose into it when the ice ages ended". Write "In the ice ages it was a limestone cave on dry land; its roof fell in, and when the ice melted the sea poured into the hole." | https://en.wikipedia.org/wiki/Great_Blue_Hole |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_PERITO_MORENO_PEDIA` | "a wall of blue ice **some sixty metres high**" | INCONSISTENT | AN says "some 70 metres". Sources give 50-80 m, most often about 70-74 m above the water. Use "some seventy metres" in AB (AN's figure). | https://en.wikipedia.org/wiki/Perito_Moreno_Glacier , https://www.cambridge.org/core/journals/journal-of-glaciology/article/glaciar-perito-moreno-patagonia-climate-sensitivities-and-glacier-characteristics-preceding-the-200304-and-200506-damming-events/286FCF679A466B2C482676A24627FFEC |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_HA_LONG_BAY_PEDIA` | "**Nearly two thousand** limestone islets" | INCONSISTENT | AN "About 1,600", AV "some sixteen hundred" (UNESCO's figure; 1,969 is the count for the wider bay). Use "Some sixteen hundred" in AB. | https://whc.unesco.org/en/documents/118752 , https://en.wikipedia.org/wiki/H%E1%BA%A1_Long_Bay |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_KAILASH_PEDIA` | "Gang Rinpoche, **precious snow mountain**" | INCONSISTENT | AN: "precious jewel of snow". The standard gloss is "precious jewel of snows". Use that in AB (and AN may add the plural). | https://en.wikipedia.org/wiki/Mount_Kailash |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_MONUMENT_VALLEY_PEDIA` (and AV `TXT_KEY_EVENT_TRIGGER_HZ_AV_MONUMENT_VALLEY_1`) | "**Tse'Bii'Ndzisgaii**" | INCONSISTENT (spelling) | The Navajo name is Tse Bii' Ndzisgaii (Tsé Biiʼ Ndzisgaii): the accent on Tsé is not an apostrophe, and there are three words. AN has it right; AB and AV should copy AN's ASCII form "Tse Bii' Ndzisgaii". | https://en.wikipedia.org/wiki/Monument_Valley |
| same (AB) | "**Since the 1930s** film crews have come to shoot westerns here" | OK-but-imprecise | The first film shot there was The Vanishing American (1925); Ford's Stagecoach (1939) made it famous. Write "Since the 1920s film crews have come here, and after Stagecoach in 1939 the two Mittens became ...". | https://en.wikipedia.org/wiki/The_Vanishing_American , https://www.desertusa.com/desert-activity/monument-valley-films.html |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_SALAR_DE_UYUNI_PEDIA` | "the volcano Tunupa **wept for a lost child**" | INCONSISTENT | AV tells the common version: left by her husband (Kusku), she wept while nursing her child. The stolen-child version exists but is the rarer one. Align with AV: "Tunupa, left by her husband, wept as she nursed her child, and her tears and milk became the salt." | https://en.wikipedia.org/wiki/Salar_de_Uyuni |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_GREAT_GEYSIR_PEDIA` | "**Written records of it begin** in the 1290s, **when earthquakes woke it**" | OVERSTATED + INCONSISTENT | The annals of 1294 record earthquakes and new hot springs in Haukadalur, without naming Geysir. AN: "Written records mention new hot springs in Haukadalur after earthquakes in 1294"; AV says the same. Write "Icelandic annals of 1294 tell of earthquakes that opened new hot springs in the valley." | https://en.wikipedia.org/wiki/Geysir |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_IGUAZU_FALLS_PEDIA` | "**About 275** separate drops" | INCONSISTENT (minor) | AN: "some 150 to 300 separate falls as the water rises and falls". 275 is the common figure at normal flow; align by writing "some 150 to 300 separate drops, as the water rises and falls" or "about 275 at normal flow". | https://en.wikipedia.org/wiki/Iguazu_Falls |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_GRAND_CANYON_PEDIA` | "The Hopi place their emergence ... **in a gorge nearby**" | INCONSISTENT (minor) | AN: "at the Sipapuni within it". The Sipapuni is in the gorge of the Little Colorado, a side canyon just above its mouth. Make both say so: "in the gorge of the Little Colorado, a side canyon". | https://en.wikipedia.org/wiki/Sipapu |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_HEAVEN_LAKE_PEDIA` | "**Korean tradition places the birth of Dangun** ... on this mountain" | DISPUTED | The Dangun story (Samguk yusa) names Taebaeksan; Iryeon himself read it as Myohyang-san, and the identification with Paektu is the modern, now common one. Write "Many Koreans identify it with the mountain of the Dangun myth, where the founder of the first kingdom was born". (notes_AB already flags this.) | https://en.wikipedia.org/wiki/Dangun , https://accesson.kr/rks/assets/pdf/7709/journal-13-4-33.pdf |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_ZHANGJIAJIE_PEDIA` | "visitors found in it the misty mountains of **the country's oldest landscape painting**, made real" | OVERSTATED (unsupported) | I found no source linking Wulingyuan to China's oldest landscape painting (often given as Zhan Ziqian's Spring Outing, about 600). Write "the misty mountains of classical Chinese landscape painting, made real". | https://whc.unesco.org/en/list/640/ |
| `TXT_KEY_BUILDING_HZ_WONDER_OF_NATURE_GALAPAGOS_PEDIA` | "Whalers and sealers stocked their ships with giant tortoises here, **until in 1835** a young Charles Darwin noticed ..." | OK-but-imprecise | "until" reads as if the taking stopped in 1835; whalers took tortoises (some 200,000) through most of the 19th century. Write "Whalers and sealers stocked their ships with giant tortoises here; in 1835 a young Charles Darwin noticed ...". | https://en.wikipedia.org/wiki/Gal%C3%A1pagos_tortoise |
| `TXT_KEY_BUILDING_HZ_LANDSCAPE_PAINTERS_COLONY_PEDIA` | "European painters **of the 1500s** were already putting real Alpine peaks into their backgrounds" | OK-but-imprecise | Konrad Witz painted the real Mont Blanc massif and Lake Geneva in 1444. Write "of the 1400s". | https://en.wikipedia.org/wiki/The_Miraculous_Draught_of_Fishes_(Witz) |

AV-only note (not AB's): `TXT_KEY_EVENT_TRIGGER_HZ_AV_TWELVE_APOSTLES_1` has the 1920s locals proposing "the Twelve
Apostles"; the 1922 renaming was to "The Apostles", and "Twelve" came later. That is optional (the event is a
dramatisation), but "proposes the Apostles" would be exact. Source: https://en.wikipedia.org/wiki/The_Twelve_Apostles_(Victoria)

AB, confirmed (and agreeing across AB / AN / AV): Havasupai at Supai; the nearly 2-billion-year rock record; the
Mittens and Navajo tribal park; Mato Tipila, the 1906 monument and the June climbing closure; Western Mono and
Yokuts, the brittle sequoia wood, 1864 and 1890; Geysir and Strokkur; Torres del Paine (granite, Aonikenk, paine =
blue, park 1959); salt cutting and ICESat calibration at Uyuni; the M'boi legend, the Devil's Throat; the ice-dam
ruptures at Perito Moreno and its earlier stability; Ecuador's park of 1959 and the finch studies; Zermatt / Breuil,
the Theodul Pass, 1865; Moskstraumen, Poe and Verne; Goreme and Derinkuyu; the tsingy gloss and the Vazimba; Richat
(about 40 km, an eroded dome, astronauts' landmark, Ouadane and Chinguetti); Dallol (Danakil field about 120-125 m
below sea level, amole bars as money); Sossusvlei (dunes over 300 m, Nama + vlei, Deadvlei); renala, Grandidier's
baobabs up to 30 m, protection 2007; Zhangjiajie's 3,000 pillars and the 1982 park; Zhangye and the Hexi Corridor;
Kailash in four religions and the 52 km kora; the Ha Long dragon legend; the Chocolate Hills count and legends; the
946 eruption and the Manchu ancestor legend; Purnululu, cyanobacteria, 1983 documentary, park 1987; the Twelve
Apostles' Sow and Piglets, the 1920s renaming, the 2005 collapse, Eastern Maar country and the Loch Ard; Erebus
(3,794 m, Ross 1841, first ascent 1908); the Blue Hole's size and Cousteau 1971. Generic buildings: the Mount
Washington Cog Railway (1869), Vitznau-Rigi (1871), Barbizon and the Hudson River School, Moran and Yellowstone 1872,
the Grants on Daphne Major. The 18 space landmarks and the Rover Trail / Planetary Park texts were outside this brief;
a spot-read found nothing wrong.

---

## Counts

| batch | FALSE | OUTDATED | DISPUTED | OVERSTATED | INCONSISTENT | OK-but-imprecise | total |
|---|---|---|---|---|---|---|---|
| AO | 3 | 0 | 0 | 1 | 0 | 3 | 7 |
| AX | 2 | 1 (Tau Ceti, also overstated) | 0 | 2 | 0 | 3 | 8 |
| AA | 1 | 0 | 0 | 3 (Ise; 2 Eurocentric) | 0 | 3 | 7 |
| AB | 2 (both also inconsistent) | 0 | 1 | 2 | 7 (+2 counted under FALSE) | 3 | 15 |
