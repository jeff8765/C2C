# Batch CM - "the Mine" (mining and geology), round 8 "Crescendo"

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cm.py`; the batch's
own rules are checked by `_work\verify_cm.py`. Re-run after any change:

    python HZ\staging\CM\_work\gen_cm.py
    python HZ\staging\CM\_work\verify_cm.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CM"
    python HZ\content\r8\research\coordinator\names_r8.py --batch CM

State 2026-11-15: verify_cm `0 problems`; validate_r8 `ERRORS: 0 WARNINGS: 0`; names_r8 `batch CM: 0 clash(es)`
(great-people names checked separately with `--exact`: all free).

## Technologies (plan rows, unchanged; texts in the GameText file)

| tech | cost col | advisor | flavours | effect | leads to (named in the pedia) |
|---|---|---|---|---|---|
| Fire-Setting (Anc) | 25 | economy | production 5, gold 2 | `bGoodyTech:1` | Bronze Working |
| Mine Drainage (Med) | 44 | economy | production 6, gold 2, science 2 | - | Coal Mining |
| Silver Amalgamation (Ren) | 53 | economy | gold 7, production 3 | - | Mercantilism |
| Oil Drilling (Ind) | 70 | economy | production 6, gold 4 | - | Plastics (+ Open-Pit Mining) |
| Open-Pit Mining (Ind) | 70 | economy | production 7, gold 3 | `iWorkerSpeedModifier:10` (steam shovels move earth in bulk) | Advanced Metallurgy |
| Ocean-Floor Mining (Inf) | 98 | economy | production 5, gold 4, science 2 | - | Abyss Colonization |
| Mercury Disassembly (Tra) | 122 | science | production 8, science 5 | - | Planet Cracking |

Two effects in seven (cap: a third). Oil Drilling's plan prerequisite is Motorsports (architect's choice; historically
the oil well came before the motor car) - the pedia says the motor car made oil "the fuel of a new age" and does not
claim an order.

## Buildings

Costs: the house table at each technology's cost_col (x1 / x2 / x6), space buildings too (R8-B13). Earth buildings
`iHurryCostModifier` 100; the two space buildings 10000, `MAPCATEGORY_SOLAR_SYSTEM`, the deep-space colony core and a
near-Sun terrain gate (the TD / FB4 pattern).

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Fire-Setting Gallery | ordinary | Fire-Setting | 153 | +1 production, +1 more each with Copper Ore and Tin Ore, -1 health, air pollution 2 | Mining Camp; wood, prime timber or charcoal; obsolete Nitroglycerin |
| Drainage Adit | ordinary | Mine Drainage | 320 | +2 production, +5 percent production, water pollution 3; never obsolete | Mining Camp; hills near the city |
| Upper Harz Water Management System | WW | Mine Drainage | 1920 | +1 production on every hill plot the city works (`PlotYieldChanges` PLOT_HILLS, as the live Ifugao Rice Terraces), +3 production, +2 culture (doubles), Great Engineer 2, tourism 3 | pop 5, Drainage Adit, hills |
| Amalgamation Patio | ordinary | Silver Amalgamation | 440 | makes 1 Silver Ingots, +3 gold, -2 health, water pollution 5 | Silver Ore AND Cinnabar Ore (the mercury) |
| Valenciana Mine | WW | Silver Amalgamation | 2640 | +8 gold, +3 culture (doubles), every Mine (Silver) +2 gold, every Amalgamation Patio +1 gold, Great Merchant 2, tourism 3 | pop 7, Amalgamation Patio |
| Pipeline Pumping Station | ordinary | Oil Drilling | 870 | +4 gold, +10 percent production while the city has Oil, water pollution 2; never obsolete | Oil Derrick / Oil Refinery / Ultrafuel Refinery (the derrick's replacement) |
| Drake Well | WW | Oil Drilling | 5220 | makes 1 Kerosene + 1 Petroleum Products, +6 gold, Great Merchant 2, tourism 2, air and water pollution 5 | pop 6, Oil worked near the city (`VicinityBonus`, as the Oil Derrick) |
| Flotation Mill | ordinary | Open-Pit Mining | 870 | +10 percent production, +2 gold, -1 health, water pollution 5; never obsolete | Mining Camp; Copper, Lead, Zinc or Silver Ore |
| Diamond Cutting Works | ordinary | Open-Pit Mining | 870 | +5 gold, +1 culture, 1 Merchant slot, +1 happiness with Diamond | Diamond; Trading Post or Shopping District |
| Bingham Canyon Mine | WW | Open-Pit Mining | 5220 | +8 production, makes 2 Copper Wires, -2 health, Great Engineer 2, water pollution 10, air 5 | pop 8, Copper Ore, Flotation Mill |
| Royal School of Mines (`BUILDING_HZ_CAPSTONE_MINE`) | NW capstone | Open-Pit Mining (5th of 7) | 1740 | every Drainage Adit +1 gold +1 research, every Flotation Mill +2 research; +4 research, education 10, Great Engineer 2; `PROMOTION_HZ_TRADITION_MINE` (behind `USE_TRADITION`, immediately before MapCategoryTypes) | 3 Drainage Adits + 2 Flotation Mills in the empire (counts scale with map size; neither ever obsoletes, nor does the Mining Camp both need); no ObsoleteTech, bNeverCapture |
| Nodule Processing Plant | ordinary | Ocean-Floor Mining | 2985 | makes 1 Manganese, 1 Nickel Ore, 1 Cobalt Ore, +4 gold, water pollution 10 | coastal; Deep Sea Mine or Ocean Administration (its replacement) |
| Mercurian Mass Driver | ordinary, space | Mercury Disassembly | 7805 | +30 production, +10 percent production, +10 gold | Mercury near the city; deep-space colony core |
| Swarm Feedstock Yard | ordinary, space | Mercury Disassembly | 7805 | +20 production, +15 research, +10 percent production of Swarm Collector Stations in all the player's cities (`GlobalBuildingProductionModifiers`, `CvPlayer.cpp` 7597: each yard adds its 10) | the Sun, Mercury or inner-system space near the city; colony core; one Mercurian Mass Driver in the empire (`bForceNoPrereqScaling`) |

Quotas (T = 7): 9 ordinary (each technology at least one), 4 World Wonders, 1 National Wonder; 0 units. Two space
buildings on the last technology (guide 4.4).

Envelope checks: Mine (Copper), Mine (Coal), Smelter (Silver), Coppice Wood (cols 22-25); Water-Blown Furnace,
Finery Forge, Surveyor's Office, Windmill (43-44); Yerba Mill, Weather-Glass Station, Foundry (52-53); Assembly Plant,
Business School, Coke Ovens (65-70); Deep Sea Mine; space x117-120 (Mirror Furnace Works +30 production +10 percent,
Beamrider Terminal, Ring Shepherd Station); wonders against Las Medulas (+8 production +6 gold, Engineer 2), Mint of
Potosi, Bayan Obo (4 free bonuses), Freiberg Mining Academy (capstone peer). Where unsure I stayed at or below the
comparison.

Decisions:
* Capstone = the Royal School of Mines (1851), not a second Freiberg: round 7's TG already has the Freiberg Mining
  Academy. It sits on Open-Pit Mining (Industrial) so that it stays buildable in any later era; both required buildings
  never obsolete, and the Mining Camp they need has no ObsoleteTech either. It is Earth-only, which is enough for the
  Foundry of the Swarm (it counts the capstone in the empire).
* Wonders: the famous sites the mod lacks - Upper Harz (UNESCO 2010), Guanajuato's Valenciana (UNESCO 1988), Drake
  Well (NHL 1966), Bingham Canyon (NHL 1966). Cerro Rico of Potosi was not made a wonder because the pack's Mint of
  Potosi already tells Potosi's story (and is proposed for re-homing here). No Ancient wonder: Mitterberg / Great Orme
  are not famous enough to justify one of the four.
* Themes (guide 4.2): G41 gas, oil wells, pipelines (Pipeline Pumping Station, Drake Well), G10 gem cutters (Diamond
  Cutting Works), G14 coinage (the Mint of Potosi re-home; the Valenciana Mine pays per silver mine). G59 divers is
  not used - no diving building fits a mining technology without crowding the Inn / Wing / Cloud lists; it stays
  free for another batch.
* No ObsoleteTech on the Amalgamation Patio: Heavy Chemicals (the cyanide process) sits at cost column 57, only four
  columns after Silver Amalgamation; small-scale amalgamation is still practised.
* "Near the Sun" on the Sol map: `TERRAIN_INNER_SOLAR_SYSTEM` also covers the near-Earth and belt plots
  (`PrivateMaps\C2C_Sol.py` 778), so the Feedstock Yard can stand anywhere in the inner system - intended (the swarm's
  catchers orbit there); the Mass Driver needs Mercury itself.
* No units: no mining technology plainly brings a unit the mod lacks (a mine is not a unit; the pack's Survey Party
  and the live Oil Tanker exist). Quota 0 to 2 - 0 chosen.

## Re-home proposals (rehome_CM.tsv)

`tools\rehome_check.py` does not know round-8 technologies: `TECH_HZ_OIL_DRILLING is not a technology of the game or of
the round-7 plan - VERDICT: cannot be answered`. I ran each row against a LIVE technology of the same frozen cost
column (content\r7\cost_columns.tsv) as the new one; the tool's verdicts:

| type | old | new | proxy run | verdict |
|---|---|---|---|---|
| BUILDING_OIL_DERRICK | Refining (65) | Oil Drilling (70) | TECH_MOTORSPORTS (70) | SAFE-LATER, nothing stranded |
| BUILDING_HZ_MINT_OF_POTOSI (round 1, batch HR) | Metallurgy (52) | Silver Amalgamation (53) | TECH_COLONIALISM (53) | SAFE-LATER, nothing stranded |
| BUILDING_DEEP_SEA_MINE | Unmanned Naval Vehicles (89) | Ocean-Floor Mining (98) | TECH_GRAPHENE_ALLOYS (98) | SAFE-LATER, nothing stranded; it still obsoletes later (Launch Arcology, 125) |

Each is exactly the subject of its technology (the derrick is the drilled well; the Potosi mint was founded in the
1570s with amalgamation; the Deep Sea Mine's pedia is nodule and vent mining). None is religious, a palace, on
TECH_DUMMY or named in Python (the tool reports such warnings; none appeared). New buildings do not duplicate them:
Drake Well and the pumping station stand next to the derrick, the Valenciana Mine next to the mint, the processing
plant next to the mine (and requires it). If a re-home is refused nothing breaks: every new building's requirement is
satisfiable on the old technologies.

## Quotations (all read in the primary text or a cited translation)

* Fire-Setting - Diodorus Siculus, Library of History III.12.4, trans. C. H. Oldfather (Loeb, 1935): "The
  gold-bearing earth which is hardest they first burn with a hot fire, and when they have crumbled it in this way they
  continue the working of it by hand; ..." Verified verbatim on LacusCurtius (penelope.uchicago.edu, Diodorus Book III
  1-33). Shown with "..." for the cut.
* Mine Drainage - Georgius Agricola, De re metallica (1556) Book VI, trans. H. C. and L. H. Hoover (1912): "Human
  strength cannot draw water higher than this, because such very heavy labour exhausts not only men, but even horses;
  only water-power can drive continuously a drum of this kind." Verified verbatim in Project Gutenberg ebook 38015.
* Silver Amalgamation - Cervantes, Don Quixote Part II (1615), ch. 71, trans. John Ormsby: "...the treasures of
  Venice, the mines of Potosi, would be insufficient to pay thee." Verified in Gutenberg ebook 996 (the line opens
  "If Sancho," replied Don Quixote, "I were to requite thee as the importance and nature of the cure deserves, ...").
  Not used: the Potosi coat-of-arms motto (Spanish wording and grant date could not be confirmed).
* Oil Drilling - Marco Polo, Book I ch. III "Description of Greater Armenia", trans. Yule / Cordier: "On the confines
  towards Georgiania there is a fountain from which oil springs in great abundance, insomuch that a hundred shiploads
  might be taken from it at one time." Verified in Gutenberg ebook 10636 (the Baku oil springs). Not used: Silliman's
  1855 "raw material" sentence (no primary text reachable).
* Open-Pit Mining - Herbert C. Hoover, Principles of Mining (1909): "The value of low grade mines, especially, is very
  much a factor of the volume of output contemplated." Verified in Gutenberg ebook 26697.
* Ocean-Floor Mining - UNCLOS (1982) Article 136: "The Area and its resources are the common heritage of mankind."
  Verified on un.org (depts/los, Part XI section 2).
* Mercury Disassembly - Freeman Dyson, Science 131 (1960) 1667-1668: "The reader may well ask in what sense can
  anyone speak of the mass of Jupiter or the total radiation from the sun as being accessible to exploitation."
  Verified in the paper's text on fermatslibrary.com.

## Sources of the facts (read 2026-11-14/15)

English Wikipedia unless stated: Fire-setting (Copper Age S France, Bronze Age Alps / Schwaz-Brixlegg, Diodorus about
60 BC, Pliny and vinegar, Dolaucothi ash, Agricola's warning); de.wikipedia Feuersetzen (Rammelsberg until the end of
the 1870s); Agricola, De re metallica (Hoover tr., Gutenberg 38015: fire-setting method, foetid vapour, Bergmeister,
crowbars; Hoover's note 14: German and Norwegian mines to the end of the 19th century; tunnel rights and cost
sharing; rag-and-chain pumps; Schemnitz three pumps, 96 horses, 660 feet); Reverse overshot water-wheel (Rio Tinto 16
wheels in pairs, about 3.5 m each, about 30 m; Dolaucothi bucket about AD 90); Newcomen atmospheric engine (1712
Conygree / Dudley Castle; Savery 1698 "Miner's Friend"); Rammelsberg (968, Bronze Age Old Bed, Rathstiefste medieval
drainage adit with vitriol encrustations, closed 1988, UNESCO 1992); Upper Harz Water Regale (143 ponds, 65 operated,
500 km ditches, 30 km tunnels, 100 km adits, overshot wheels, 1868 inventory 198 wheels about 3,000 hp, Oderteich
1722 largest until 1892, mining ended 1930 then electricity, UNESCO 2010); Patio process (Medina 1554 Pachuca,
harina, magistral, 6-8 weeks, canvas, hood, Huancavelica 1563, Almaden, Idrija, mercury loss 1-2x silver, price drove
output, Andes 1571, Peru x5 1571-1575, Toledo's mita 1572, 13,000 a year at Potosi, Andean stone tanks, three-fifths of
world silver before 1900); Bartolome de Medina (mining specialist: born about 1504 Seville, merchant, Maestro Lorenzo,
Pachuca); Manila galleon (1565-1815, silver to China); Valenciana Mine (1548 mother vein, 1760 loan, 1768 rise,
Humboldt 8 Aug 1803, more than 3,000 workers, Count 1780, San Cayetano 1775-1788 churrigueresque); UNESCO 482 (Historic
Town of Guanajuato and Adjacent Mines, inscribed 1988, "the world's leading silver-extraction centre in the 18th
century", Boca del Inferno 600 m); Oil well (347 CE China, Bibi-Heybat 1846, Semyonov, Bobrka 1854, Oil Springs 1858,
cable tools replaced by rotary); Shenhai well 1835 about 1,001 m, brine and gas (search results: Science and
Technology Daily, secondary sources - the depth is consistent, "first over 1 km" was NOT claimed in the text);
Drake Well (27 Aug 1859, 69.5 ft, William A. Smith salt-well driller, cast-iron drive pipe, 6 hp engine, 12-20
barrels a day, never profitable, NHL 1966, museum); Edwin Drake (1819-1880, railway conductor, "Colonel" from
Townsend, savings lost 1863, 1872 annuity); Spindletop (10 Jan 1901, 1,139 ft, about 100,000 barrels a day estimate);
Pithole, Pennsylvania (Van Sykle's pipeline 9 Oct 1865, 2 in, 5.5 mi, three engines, 81 barrels an hour = 300 teams,
2,500 barrels a day; teamsters overcharged / refused work); Bingham Canyon Mine (1906, Jackling's 1904 decision,
steam shovels and railroad, 1,210 m deep, 4 km wide, largest human-made excavation, 19 million short tons, NHL 1966,
2013 landslide, seen from the space shuttle); Daniel C. Jackling (1869-1956, Utah Copper 1903, 1904); Froth flotation
(Elmore 1897 Glasdir, 1905 patent and Broken Hill, Hyde 1911, Inspiration 1913, US ore 0.6 percent in 1991, bubble
mechanism); Kimberley Mine (1871-1914 hand-dug, 240 m, about 2,720 kg); Diamond cutting (Nuremberg guild 1375, point
cut, India); Antwerp diamond district (since the 15th century, van Berken's scaif, Amsterdam families 1890s, India
from the 1960s); Cullinan Diamond (1905, 3,106 carats, Asscher 1908, 9 major and 96 minor stones); Royal School of
Mines (1851 name, De la Beche, Jermyn Street, Survey officers as lecturers, 1863 rename, 1872 South Kensington, 1907
Imperial, Webb building 1909-1913, Huxley 1854-1885, today's departments); Henry De la Beche (1796-1855, Survey 1835);
Manganese nodule (Kara Sea 1868, Challenger 1872-1876, 10-20 mm per million years, 27-30 percent Mn, 1.25-1.5 Ni,
1-1.4 Cu, 0.2-0.25 Co, CCZ 4,000-6,000 m, late-1970s consortia several hundred tons, environmental concerns); Nature
review 1965 and an ISA document (Mero a mining engineer; more than 1.5 trillion tonnes estimated in 1965);
International Seabed Authority (first met 16 Nov 1994, Kingston, Mining Code unfinished); NORI / Allseas 2022 trial
(company announcements and press: about 3,000 tonnes lifted up a 4.3 km riser); Mercury (0.387 AU, about 70 percent
metallic, escape velocity 4.25 km/s, sunlight 4.6-10.6 times the solar constant); Mass driver (O'Neill 1976-1977,
Kolm and MIT students, lunar material to habitats); Dyson 1960 paper (Jupiter: energy to disassemble = 800 years of
sunlight, shell at 2 AU); Armstrong and Sandberg 2013 (FHI preprint "Eternity in six hours", Acta Astronautica 89;
self-replicating robots dismantle Mercury to build more of themselves and the collectors - from secondary reports,
IEEE Spectrum "in a matter of decades"; the FHI site is offline). Great people: Agricola (1494-1555), Ercker (about
1530-1594, book 1574), Medina, Drake, Lucas (1855-1921), Jackling, De la Beche, Lou Henry Hoover (1874-1944, Stanford
geology 1898, De re metallica translation).

## What I am unsure of

* The Armstrong and Sandberg details come from secondary reports (the paper's host site is offline, the archive
  blocked automated reading): the texts claim only "self-copying machines ... more of themselves and the collectors"
  and "a task measured in decades"; the often-quoted "31 years" was left out.
* "Spanish America produced three-fifths of the world's silver before 1900" and "the flood of bullion shaped the
  thinking of Mercantilism" are the Patio-process article's figure and an interpretive bridge to the next technology.
* Balance: the Upper Harz hill bonus scales with worked hills (as Ifugao's food); the Nodule Processing Plant gives
  three map resources at once (Information era, cost 2985 - below Bayan Obo's four for a wonder); the Feedstock Yard's
  Swarm Collector bonus stacks per yard (10 each; a dozen yards would give +120 percent toward a 15,000-hammer
  building).
* Cinnabar Ore is a map resource; the Amalgamation Patio (and so the Valenciana Mine) needs it in addition to Silver
  Ore - historically right (mercury was the bottleneck), but rarer than one gate.
