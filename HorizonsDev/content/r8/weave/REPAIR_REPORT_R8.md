# Round 8 - repair of the arrow sources (2026-11-15, r8-architect-2)

Rule (coordinator): the OR (arrow) source of a round-8 technology must have come BEFORE it in real history (the game's own order for future-era rows) and a sentence must honestly connect them; loose but earlier stays. Compared with the 00:12 plan (`weave\_valid_0012\TECH_PLAN_R8.tsv`). Method: no re-placement - single rows edited by hand (`_rep_edits.py`, `_rep_edits_b.py`, applied by `_rep_apply.py` on top of the 00:12 source; `./_rep_run.sh` = apply + build + layout + check; `_rep_explore.py` lists the cells a row could take with a given source). `place_r8.py` now refuses to overwrite `weave_src_r8.py`.

Proof: `techweave.py check` 0 violations (`check_last.txt`); `regress_r7.py` PASS; `freeze_selftest.py` 17 of 17; 316 techs (141 round 7 unchanged, 175 round 8); pictures and `TECH_WEAVE_REPORT_R8.md` regenerated.

## (a) Rows whose ERA or COST_COL changed

| tech | era before -> after | cost_col before -> after | cell before -> after | cost before -> after |
|---|---|---|---|---|
| Historiography | CLASSICAL | 37 -> 36 | 40,3 -> 39,3 | 679 -> 646 |
| Public Baths | ANCIENT | 31 -> 28 | 33,19 -> 29,1 | 374 -> 242 |
| Theme Parks | ATOMIC | 85 -> 83 | 102,5 -> 99,1 | 16834 -> 14870 |
| Mineral Acids | MEDIEVAL | 48 -> 49 | 53,13 -> 54,19 | 1820 -> 1960 |
| Periodic Law | INDUSTRIAL | 69 -> 70 | 79,7 -> 81,17 | 7356 -> 7975 |
| Petrochemicals | ATOMIC -> INDUSTRIAL | 85 -> 70 | 102,7 -> 82,13 | 16834 -> 8241 |
| Kites | MEDIEVAL | 48 -> 42 | 53,11 -> 46,3 | 1820 -> 1132 |
| Aerodynamics | INDUSTRIAL -> RENAISSANCE | 70 -> 60 | 81,3 -> 68,13 | 7975 -> 4174 |
| Provincial Administration | CLASSICAL | 36 -> 38 | 39,3 -> 41,3 | 646 -> 749 |
| Modern Policing | INDUSTRIAL -> RENAISSANCE | 70 -> 60 | 83,15 -> 69,11 | 8516 -> 4534 |
| Climatology | INDUSTRIAL -> RENAISSANCE | 70 -> 60 | 81,17 -> 69,19 | 7975 -> 4534 |
| Suburbia | ATOMIC -> INDUSTRIAL | 85 -> 70 | 102,1 -> 81,3 | 16834 -> 7975 |
| Memory Arts | CLASSICAL | 36 -> 40 | 39,1 -> 44,5 | 646 -> 970 |
| Neurology | INDUSTRIAL -> RENAISSANCE | 70 -> 57 | 81,7 -> 65,3 | 7975 -> 3484 |

14 rows. Moved cell without an era or cost-column change: Variety Theatre, Seaside Resorts, Open-Pit Mining, Window Glass. Round-7 rows: unchanged (freeze).

## (b) Changed sources (arrow) and other changed prerequisites

| tech | arrow before -> after | ANDs after | reason |
|---|---|---|---|
| Electronic Games | 3D Modelling -> Guided Weapons | - | Tennis for Two, 1958, ran on an analog computer of the kind built to compute the flight of missiles and shells |
| Comics | Variety Theatre -> Variety Theatre | Journalism | side effect, source kept; AND icons - -> Journalism (no longer implied through a repaired source) |
| Variety Theatre | Radio -> Mass Transit | - | the music halls and vaudeville houses filled with audiences that omnibus, tram and underground brought into town |
| Epic Poetry | Linguistics -> Monarchy | - | the Sumerian Bilgamesh poems are court poetry about a king of Uruk; Shulgi of Ur, 21st century BC, called Gilgamesh his brother |
| Historiography | The Codex -> Geography | Literature | history began as Ionian inquiry into lands and peoples: Herodotus used and corrected the Journey round the Earth of Hecataeus of Miletus, c. 500 BC |
| Public Baths | Water Clocks -> Leisure | - | bathing as public leisure: the bath was where the city spent its free hours |
| Theme Parks | Urban Culture -> Astronautics | Animation | Disneyland opened in 1955 with Tomorrowland's Rocket to the Moon, and Disney's television film Man in Space (1955) was made with Wernher von Braun |
| Spectroscopy | Gas Lighting -> Gas Lighting | - | side effect, source kept;  (dependents: Quantum Physics, Cosmology -> Quantum Physics, Cosmology, Periodic Law) |
| Perfumery | Glass Blowing -> Monarchy | - | Tapputi was a perfumer of the Assyrian royal palace: scented oils were made for kings and temples |
| Mineral Acids | Crucible Steel -> Banking | Distillation | aqua fortis parted gold from silver in the assay offices and mints of the banking cities |
| Periodic Law | X-Rays -> International Organizations | Spectroscopy | chemistry's first international congress, Karlsruhe 1860, settled the atomic weights Mendeleev ordered in 1869 |
| Petrochemicals | Composites -> Oil Drilling | - | ERA moved from Atomic to Industrial: Burton's thermal cracking (1913) stands with the last Industrial technologies (Radio, Cubism, Motorsports); crude oil is the feedstock of every petrochemical (dependents: 3D Printing -> Plastics) |
| Oil Drilling | Motorsports -> Motorsports | - | source kept (LOOSE, see c);  (dependents: Plastics, Open-Pit Mining -> Petrochemicals, Open-Pit Mining) |
| Kites | Woodblock Printing -> Medieval Lifestyle | - | the first dated kite flew at the siege of Taicheng, 549 |
| Aerodynamics | Motorsports -> Hot Air Balloon | - | ERA moved from Industrial to Renaissance: George Cayley separated lift, drag and thrust in 1799; the Montgolfier brothers' flights of 1783 began the age of flight that Cayley set on a science |
| Census | Treaties -> Monarchy | - | the count was the king's: Egypt dated reign years by the royal count of the herds, Palermo Stone |
| Provincial Administration | Meritocracy -> Siege Warfare | - | Tiglath-Pileser III made the cities his siege trains took into provinces under appointed governors, 745-727 BC |
| Chancery | Parliaments -> Education | - | the chancery was staffed by the schooled clerks, clerici, of the realm (dependents: Political Philosophy -> Political Philosophy, Castle Building) |
| Resident Embassies | Divine Right -> Jurisprudence | Cryptanalysis | the canon lawyers wrote the law of legation: Bernard du Rosier's treatise on ambassadors, 1436 |
| International Organizations | Foreign Policy -> Foreign Policy | Telegraph | side effect, source kept;  (dependents: Globalization -> Globalization, Periodic Law) |
| Modern Policing | Radio -> Representative Democracy | - | ERA moved from Industrial to Renaissance: the Paris lieutenancy of police (1667), the Thames River Police (1798) and Glasgow (1800) came before the Industrial era; the Metropolitan Police of 1829 was created by Act of Parliament as a civilian force answerable to the law (dependents: Forensics -> Criminology) |
| Castle Building | Tournaments -> Chancery | - | kings ruled the private castles by written act: Charles the Bald's Edict of Pitres (864) ordered unlicensed castles razed, and English licences to crenellate were chancery letters |
| Quarantine | Anatomy -> Compass | Plague Medicine | quarantine kept open the ports of the sea-trading republics, Ragusa and Venice, whose ships sailed by the compass |
| Climatology | Mechanical Computation -> Scientific Expeditions | - | ERA moved from Industrial to Renaissance: Hadley explained the trade winds (1735) and Humboldt drew his isotherms (1817) from the measurements of his American expedition (1799-1804); Humboldt's voyage |
| Window Glass | Paved Roads -> Mosaic Working | - | coloured glass set into the walls of a building: the mosaicist's glass tesserae, then the glazier's panes of the Roman baths and houses |
| Suburbia | Urban Culture -> Mass Transit | - | ERA moved from Atomic to Industrial: Riverside, Illinois (1869) and the streetcar suburbs came long before the Atomic era; draft: the streetcar and the commuter railway made the suburb (dependents: Megacities -> Franchises, New Urbanism) |
| Memory Arts | Meritocracy -> Poetry | - | the method of loci is credited to the poet Simonides of Ceos, c. 500 BC (dependents: Philosophy -> Education) |
| Neurology | Radio -> Scientific Method | - | ERA moved from Industrial to Renaissance: Thomas Willis named neurology in his Cerebri Anatome (1664) and Galvani found animal electricity (1791); Willis worked in the experimental Oxford circle, Wren drew his plates (dependents: Neural Networks -> Psychology) |

28 rows.

## (c) LOOSE rows: source kept although it came later (or only marginally earlier)

Why they could not be repaired: an arrow may not cross a cell, and the era ends are full - in the Industrial era column 80 is occupied in all ten rows, so every tech in x81-84 must take its arrow from x80-83; in the Atomic and Information eras the free cells are reachable only from the last two or three columns, whose technologies are mostly later. The draft `from` stays required in each of them (an AND icon, or implied through the kept source), so the real requirement stands; only the drawn arrow is loose. Options for the coordinator: accept; drop or merge some of these technologies; or let the arrow come from the era gateway.

| tech | kept source | why |
|---|---|---|
| Fortification | Monarchy | Jericho's wall (c. 8000 BC) is older than kingship; the honest source (Sedentary Lifestyle) reaches only column 20, which would drop Masonry and 11 columns of cost. Uruk's royal wall (c. 2900 BC) is the link |
| Science Fiction | Mechanical Computation | marginal: Frankenstein (1818) is four years older than Babbage's engine (1822); Verne and Wells came after |
| Oil Drilling | Motorsports | Drake 1859 vs. motor racing 1894; Industrial column 80 is full, so a tech at x81-84 can only take its arrow from x80-83, and none of those came before 1859 and leads to oil |
| Home Appliances | Radio | electric iron 1882 vs. radio 1895 (the electric home of the 1920s is contemporary); same reason |
| Psychoanalysis | Expressionism | Studies on Hysteria 1895 vs. Die Bruecke 1905 (contemporaries in Vienna and Berlin around 1910); same reason |
| Comparative Religion | Psychoanalysis | Max Mueller 1873 vs. Freud 1895; same reason |
| Spiritism (leaf) | Psychoanalysis | Kardec 1857 vs. Freud 1895; same reason |
| Electron Microscopy | Composites | Ruska 1931 vs. glass-fibre composites from the late 1930s; the Atomic era ends in full columns: only x97-103 sources reach the free cells, all of them later; an Information move fails too |
| Artificial Intelligence | Robotics | Dartmouth 1956 vs. Unimate 1961; same Atomic reason |
| Immersive Cinema | Urban Culture | Cinerama 1952 vs. the urban gang culture of the pedia; same reason |
| Airlines | Urban Culture | KLM 1919 vs. Urban Culture; same reason (an Industrial move is impossible: Flight is Atomic) |
| Traffic Control | New Urbanism | traffic lights 1914-20 vs. New Urbanism (1980s); same reason (moving it would also cut High-Speed Rail's arrow) |
| Civil Defense | New Urbanism | Air Raid Precautions 1924-37 vs. New Urbanism (1980s); same reason |
| Ethology | Astrobiology | Lorenz 1935 vs. exobiology 1959; Ecology (the vetted source) reaches no free cell |
| Gene Banks | Ethology | Vavilov's seed collection 1920s vs. Lorenz 1935; Genetics reaches no free cell |
| Atmospheric Chemistry | Astrogeology | Chapman 1930 vs. astrogeology 1960s; Long-Range Forecasting (the vetted source) reaches no free cell |
| Upper-Air Soundings | Atmospheric Chemistry | Teisserenc de Bort 1902 vs. Chapman 1930; same Atomic reason |
| Generative Art | Streaming Media | computer art 1965 vs. streaming 2000s; no earlier source reaches a free cell at the Information end (Machine Learning included) |
| Adaptive Optics | Metamaterials | Babcock 1953 / ESO 1989-90 vs. metamaterials 2000; same reason |
| Home Automation | Streaming Media | ECHO IV 1966 / X10 1975 vs. streaming 2000s; same reason |
| Reusable Launchers | Graphene Alloys | Space Shuttle 1981 vs. graphene 2004 (the boosters that land, 2015, come after); same reason |
| Language Models | Brain-Machine Interface | marginal: Shannon's statistics of English 1951 vs. the first brain-computer interfaces of the 1970s; the models the tech is about (2013-2018) come after; same reason |

Every other non-draft source of the audit (about 100 rows, `_rep_orlist.txt`) came earlier and has an honest link (loose but earlier: kept). Rows of the Nanotech, Transhuman and Stellar eras were judged by the game's own order.

