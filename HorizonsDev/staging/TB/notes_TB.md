# Batch TB - thread "the Naturalist" (round 7 "Tapestry") - notes

Everything in this folder is written by `_work\gen_tb.py` from one table; `_work\verify_tb.py` checks the written
files. State on 2026-11-14: `python tools\hz_validate.py <abs path>\staging\TB` -> ERRORS 0, WARNINGS 1 (the RISKY
Svalbard re-home, expected); `verify_tb.py` -> 0 problems.

Validator quirk (not a fault of the batch): run with a RELATIVE path (`staging\TB`) the round-7 gp-names / hints check
reports every name and hint as "also in batch TB" - it compares its own relative path with the absolute paths it
lists (`hz_validate_r7.py` `other_gp_names` / `check_hints`). With an absolute path the check is clean. Reported here
for the tools engineer.

## What the batch holds (costs = house table at the plan's cost_col)

| tech (cost col) | building | class | cost | gist |
|---|---|---|---|---|
| Natural History (38) | Root-Cutter's Garden | REG | 261 | +1 health, +1 research, -5 disease, +2 education; never obsolete (capstone anchor) |
| Natural History | Aristotle's Lagoon | WW | 1566 | coastal, pop 4 while building; +3 research +2 culture (doubles), +1 research per Fish/Clam/Crab, GP scientist 2 |
| Physic Gardens (53) | Herbarium | REG | 440 | needs Paper and a Root-Cutter's Garden or University; -1 gold +3 research, scientist slot, +2 research with Scientific Expeditions, +3 more with Conservation Biology |
| Physic Gardens | Botanical Garden of Padua | WW | 2640 | needs University, pop 5; +3 health, -15 disease, +3 research +3 culture, GP doctor 2 |
| Scientific Expeditions (59) | Acclimatization Garden | REG | 555 | needs Herbarium / Arboretum / Agroforest; +1 food, +1 health each with Tea, Spices, Sugar; obsolete with Conservation Biology |
| Scientific Expeditions | Voyage of the Beagle | WW | 3330 | coastal (area 10), Shipyard / Drydock / Naval Yard, pop 6; +6 research +3 culture, 1 free scientist, GP scientist 3 |
| Scientific Expeditions | Linnean Society (capstone) | NW | 1110 | needs 3 Root-Cutter's Gardens and 2 Herbaria in the empire (scaled; review R7: was 1 + 1), pop 6; +4 research +2 culture; every Root-Cutter's Garden +1 research, every Herbarium +2 research +1 culture |
| Radiometric Dating (81) | Radiocarbon Laboratory | REG | 1410 | needs Laboratory; -10 gold +6 research, scientist slot, +2 research with Fossils |
| Plate Tectonics (81) | Seismograph Station | REG | 1410 | needs Geology Lab; -5 gold +5 research, +1 happy, scientist slot, +3 research with Volcanology |
| Plate Tectonics | Lamont Geological Observatory | WW | 8460 | needs Seismograph Station, pop 10; +10 research +3 culture, 2 scientist slots, every Seismograph Station and Radiocarbon Laboratory +3 research |
| Conservation Biology (87) | Seed Bank | REG | 1845 | needs Refrigerators; +2 health, +1 food, -2 gold |
| Conservation Biology | Wildlife Corridor | REG | 1845 | needs Ranger Station or State Park; +1 happy, +2 culture, +3 tourism, -5 air pollution |
| Conservation Biology | Red List of Threatened Species | WW | 11070 | needs Wildlife Corridor, pop 12; +5 culture (doubles), +1 happy, scientist slot, every Seed Bank +3 research, every Wildlife Corridor +3 culture |
| Carbon Capture (106) | Direct Air Capture Plant | REG | 4145 | power + Chemicals; -40 air pollution, +1 health, -4 gold |
| Carbon Capture | Mineral Carbonation Works | REG | 4145 | power + Direct Air Capture Plant; +3 production, -20 air pollution |
| De-Extinction (105) | Ancient DNA Laboratory | REG | 3975 | power + Cloning Laboratory; -10 gold +12 research, scientist slot, +3 research with Fossils |

Quotas of THREADS_R7.tsv met exactly: 10 ordinary, 5 World Wonders, 1 National Wonder, 0 units. Every technology
unlocks at least one ordinary building. Only one technology carries a direct effect: Physic Gardens `iHealth:1`
(the plain meaning of a garden of medicines).

Envelope (live buildings read with `showb.py`): research labs of columns 58-88 (Entomology / Ornithology Lab,
Geology Lab, Paleontology Lab, Deep Sea Lab, Stem Cell Lab, Gene Farming Lab: -10..-30 gold, +5 research, one
scientist slot, tech-scaled research), Herbalist / Pharmacy (health 1-2, disease -10..-20), Green Belts / Rain
Garden / Carbon Exchange / Chemosynthesis Plant Farm (pollution -5..-50), Cell Repair Center; wonders Copernicus'
Observatory, Magellan's Voyage, Challenger Expedition, La Brea Tar Pits, WWF, Mission to Challenger Deep, ArXiv, Kew
Gardens, Linnaean Garden; NW Botanical Gardens. The numbers above sit inside those ranges; where unsure I went lower.

## Decisions and doubts

* Capstone = **Linnean Society** at Scientific Expeditions (third of eight technologies, the middle of the thread's
  pre-modern half). It is natural history's own institution (founded 1788 around Linnaeus's collections, Darwin and
  Wallace 1858). TU owns "the Royal Society, academies of science"; a natural-history society is not on that list,
  but the coordinator may want to look. Both required buildings never go obsolete, so the requirement is never waived.
  Counts scale with map size (no `bForceNoPrereqScaling`), as live National Wonders do.
* No unit: none of the thread's technologies brings a unit the mod lacks.
* No space building: Carbon Capture and De-Extinction are Earth subjects.
* Seismograph Station's +1 happiness ("a little calm from knowing when the ground will shake") is a light touch;
  remove it if the reviewer finds it a stretch.
* Acclimatization Garden goes obsolete with Conservation Biology: the history (acclimatization faded once the harm of
  introductions was understood). It is in no other building's sole requirement (checked by verify_tb.py).
* `UNIT_DOCTOR` as the Padua wonder's great person (a garden for training physicians) - accepted by the validator.
* The thread note's wonder ideas I did NOT use: Jardin des Plantes and Humboldt's Chimborazo (quota 5; Padua and the
  Beagle tell those stories), a frozen zoo ("Frozen Zoo" is a registered name of the San Diego zoo - a brand), a
  direct-air-capture works and Pleistocene Park (both already exist and are proposed as re-homes, below).

## Re-homes (`rehome_TB.tsv`, all run through `tools\rehome_check.py` on 2026-11-14)

| Type | old -> new | verdict |
|---|---|---|
| Gigaton Air Capture (FW) | Novus Chemistry -> Carbon Capture | SAFE-LATER (104 -> 106.5, nothing stranded) |
| Pleistocene Park (core WW) | Mainstream Cloning -> De-Extinction | SAFE-LATER (102 -> 105, nothing stranded); De-Extinction still requires Mainstream Cloning |
| Svalbard Global Seed Vault (core WW) | Genetics -> Conservation Biology | RISKY alone (84 -> 87.5): strands World Conservation Trust - propose ONLY as a pair with the next row |
| World Conservation Trust (HL) | Genetics -> Conservation Biology | SAFE-LATER (84 -> 87.5, nothing stranded) |

Checked and NOT proposed: Botanical Gardens -> Physic Gardens (SAFE-EARLIER, but it needs an Arboretum, which exists
only from Botany: the move would change nothing in play; Botany, which Physic Gardens leads to, is its right home);
Zoo -> Scientific Expeditions (RISKY, 7 stranded; and a zoo is not an expedition); Panspecies Gene Bank and DNA
Archive Vault -> Conservation Biology (SAFE-EARLIER by 20+ columns, but they carry +20 research, far outside the
Information-era envelope); Animal Preserve (would obsolete 30 breeding programmes 20 columns early); Paleo Park ->
De-Extinction (it would still wait for BUILDING_PTERADACTYL_BREEDER at column 112); Naturalist's Specimen House (HA) -> Natural
History (SAFE-LATER by 17 columns, but Taxonomy is its proper home). The pack's "Frozen Ark" named in the thread row
does not exist in Assets (grep for "Frozen Ark" / FROZEN_ARK: no hit); the nearest are The Lunar Ark (AO) and Triton
Cryostasis Vaults (IG), space buildings outside this thread.

## Quotations (all checked 2026-11-14)

| tech | quotation | source / check |
|---|---|---|
| Natural History | "We therefore must not recoil with childish aversion from the examination of the humbler animals. Every realm of nature is marvellous." - Aristotle | Parts of Animals I.5 (645a), tr. William Ogle; wording verified on ellopos.net (Ogle translation, Parts of Animals page 17) |
| Physic Gardens | "The Lord hath created medicines out of the earth; and he that is wise will not abhor them." - Ecclesiasticus 38:4 | King James Version 1611 (1611 spelling "abhorre"; modern KJV spelling used); verified on biblegateway / freely-given.org KJB-1611 |
| Scientific Expeditions | "The voyage of the Beagle has been by far the most important event in my life, and has determined my whole career." - Charles Darwin | Autobiography (1876/1887); verified on monadnock.net transcription (the original puts Beagle in quotation marks; dropped because the text format forbids inner quotes) |
| Radiometric Dating | "We find no vestige of a beginning, no prospect of an end." - James Hutton | Theory of the Earth (Trans. RSE vol. 1, 1788, p. 304); the core phrase is constant in every source (Smithsonian, hutton.ac.uk, EBSCO); the lead-in differs between transcriptions, so only the core clause is used. "We find" opens the clause in the EBSCO / Wikipedia rendering |
| Plate Tectonics | "The vestiges of the rupture reveal themselves if someone brings forward a map of the world and considers carefully the coasts of the three." - Abraham Ortelius | Thesaurus Geographicus (1596), English as quoted by Kious and Tilling, This Dynamic Earth (USGS), via Wikipedia "Continental drift" note 12. The source adds "[continents]" after "three"; omitted (no brackets allowed). The well-known Wegener "torn newspaper" passage could not be verified today (search budget exhausted), so it was not used |
| Conservation Biology | "To keep every cog and wheel is the first precaution of intelligent tinkering." - Aldo Leopold | essay "Conservation" (c. 1938), in Round River (ed. Luna B. Leopold, 1953); verified on Wikiquote |
| Carbon Capture | "Human beings are now carrying out a large scale geophysical experiment of a kind that could not have happened in the past nor be reproduced in the future." - Roger Revelle and Hans Suess | Tellus 9(1), 1957, 18-27; verified on Wikipedia "Roger Revelle" (the sentence begins "Thus human beings ..."; "Thus" dropped, first letter capitalised) |
| De-Extinction | "When the last individual of a race of living beings breathes no more, another heaven and another earth must pass before such a one can be again." - William Beebe | The Bird: Its Form and Function (1906); verified on Wikiquote "William Beebe" ("living beings", not the often-misquoted "living things"); the sentence begins "...but when", shortened to its last clause |

## Sources of facts in the texts (WebFetch / WebSearch, 2026-11-14)

* Aristotle on Lesbos about two years, Pyrrha lagoon = Gulf of Kalloni, about 500 species, octopus hectocotylus
  confirmed in the 19th century, Darwin's 1882 "mere schoolboys to old Aristotle": Wikipedia "Aristotle's biology".
* Theophrastus (Enquiry into Plants, father of botany, Lyceum garden): Wikipedia "Theophrastus". The root-cutters'
  rituals (night cutting, the sword circles round the mandrake) are from Enquiry into Plants book IX ch. 8 - from my
  knowledge of the text, not re-fetched today (UNVERIFIED in this session; standard Loeb content). Pliny: Natural
  History 37 books dedicated AD 77, death at the eruption AD 79 - from knowledge (UNVERIFIED in this session).
* Padua garden (June 1545 by the Venetian Senate, simples, square-in-circle about 84 m, wall against night thefts,
  Pisa 1544 but moved twice, palm of 1585, Goethe, UNESCO 1997): Wikipedia "Orto botanico di Padova". Leiden 1590 and
  Chelsea 1673: from knowledge (UNVERIFIED in this session).
* Herbarium, Luca Ghini, Gherardo Cibo's surviving herbarium: Wikipedia "Luca Ghini" (it dates Ghini's first
  herbarium 1544 but Cibo's to about 1532, so the text says only "1530s and 1540s").
* Acclimatisation societies (Paris 10 May 1854, Geoffroy Saint-Hilaire; Jardin d'Acclimatation early 1860s; London
  1860; Victoria 1861; rabbits, sparrows, starlings): Wikipedia "Acclimatisation society".
* Beagle (27 Dec 1831 Plymouth Sound, FitzRoy, survey + chronometric chain, 22 chronometers, Darwin aged 22, Punta
  Alta fossils 1832, return 2 Oct 1836): Wikipedia "Second voyage of HMS Beagle". Chilean earthquake 1835, Galapagos,
  Origin 1859: knowledge. Cook / Banks / Solander 1768, La Perouse 1785, Humboldt and Bonpland 1799-1804, Chimborazo
  1802: knowledge (UNVERIFIED in this session).
* Linnean Society (1788, Smith, Banks, charter 26 March 1802, Burlington House since 1857, 1 July 1858 Darwin-Wallace
  via Lyell and Hooker, motto, oldest extant biological society, Linnean Medal 1888): Wikipedia "Linnean Society of
  London". Linnaeus the Younger died 1783: knowledge.
* Radiocarbon (Libby, Chicago, Science Dec 1949, Djoser and Sneferu tombs, Nobel 1960, about 50,000 years,
  half-life now 5,700 +- 30, "radiocarbon revolution"): Wikipedia "Radiocarbon dating". Accelerator mass
  spectrometry from the late 1970s, Boltwood 1907, Holmes 1913: knowledge (UNVERIFIED in this session).
* Patterson 4.55 billion years, Canyon Diablo, 1956: Wikipedia "Clair Cameron Patterson".
* Wegener 1912 lecture (6 Jan 1912, Frankfurt): Wikipedia "Alfred Wegener". Hess 1960 report / 1962 paper: Wikipedia
  "Harry Hammond Hess". Vine-Matthews 1963 and "plates mapped by the end of the 1960s": Wikipedia "Plate tectonics"
  / "Continental drift" (papers 1959-1963; theory defined 1965-1967); the year 1963 for Vine and Matthews is from
  knowledge.
* WWSSN (first station October 1961, about 120 stations, test-ban verification, identical short/long-period
  instruments, radio-synchronised clock, focal mechanisms, plate tectonics): Wikipedia
  "World-Wide Standardized Seismograph Network".
* Lamont (estate given 1948 by Florence Lamont, Palisades, Ewing director 1949-1972, Doherty name 1969, core
  repository): Wikipedia "Lamont-Doherty Earth Observatory"; "Lamont Geological Observatory", Tharp barred from ships,
  Vema, 1957 North Atlantic map, rift valley: Wikipedia "Marie Tharp". Vema as a schooner: knowledge.
* Red List (IUCN Red List founded 1964, first Red Data Lists 1966, categories, 150,388 assessed / 42,108 at risk in
  2023, criteria systems 1994 and 2001): Wikipedia "IUCN Red List". IUCN founded at Fontainebleau 1948: knowledge.
* Conservation biology (island biogeography, Soule 1985 "crisis discipline", condor and Przewalski's horse
  returns): knowledge (UNVERIFIED in this session).
* Seed banks (Vavilov 1920s, Leningrad, 28-month siege and the botanists who starved, about -20 C, about 1,300 gene
  banks and 6 million accessions in 2006, Svalbard first seeds 26 Feb 2008): Wikipedia "Seed bank". "Five
  continents" for Vavilov's expeditions: knowledge.
* Wildlife corridors (definition, Banff crossings from the 1980s, more than 200,000 uses, 80 percent fewer
  collisions, Yellowstone to Yukon): Wikipedia "Wildlife corridor".
* Direct air capture (solvent / sorbent, 0.04 percent of air, 1-2.5 MWh per tonne, Hinwil May 2017, about 900 t a
  year to a greenhouse): Wikipedia "Direct air capture". Sleipner since 1996: knowledge (UNVERIFIED in this session).
* Carbfix (Hellisheidi, first injection 2012, 2016 Science: about 95 percent mineralised within two years, about 25 t
  water per t CO2): Wikipedia "Carbfix".
* Ancient DNA (quagga 1984 Berkeley, Paabo mummies 1985 and Nobel 2022, PCR, mammoth DNA over a million years 2021,
  Greenland two million years 2022, sterile handling and contamination statistics): Wikipedia "Ancient DNA".
* De-extinction (Pyrenean ibex: Celia died 2000, clone 2003 died shortly after birth of a lung defect; cloning,
  back-breeding, genome editing; elephant for the mammoth): Wikipedia "De-extinction".

The session's shared web-search budget ran out part-way (other agents use the same budget); the remaining checks
were done by fetching the named Wikipedia / Wikiquote pages directly. Items marked UNVERIFIED above are standard
facts I am confident of but did not re-check today - a fact checker may want to confirm them.

## Great people (`gp_names_TB.tsv`)

Luca Ghini, Joseph Banks, Alexander von Humboldt, Aime Bonpland, Alfred Russel Wallace, Willard Libby, Alfred Wegener,
Harry Hess, Nikolai Vavilov, Rachel Carson (scientists) and Robert FitzRoy (admiral). None living; none in
names_existing_r7.tsv (checked; the game already has Aristotle, Theophrastus, Pliny, Darwin, Hutton, Lamarck,
Audubon, and the pack Marie Tharp, Mary Anning, Maria Sibylla Merian).
