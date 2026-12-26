# Batch BC "Agora" (round 9 "Firmament") - notes

Arts, media, law, self-government, memory and great people for orbital cities. 34 slot buildings: 29 ordinary,
5 National Wonders (Nanotech 13 + 2 NW, Transhuman 10 + 1 NW, Stellar 6 + 2 NW). Every building lists exactly
`MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`. Generator `_work\gen_bc.py` (one table), checker
`_work\verify_bc.py`, written table `_work\table_bc.md` (Types, costs, one-line effects - the authoritative list).

## What was made (name, class, technology, effect)

| name | class | technology | effect |
|---|---|---|---|
| Procession Concourse | REG | Automated Traffic | +15 culture, +2 happy, +10 tourism |
| Connectome Gallery | REG | Connectomics | +15 culture, +10 research, 1 Artist, Great Artist 2 |
| Genome Rights Court | REG | Gene Jurisprudence | +10 culture +5 gold, 1 Statesman slot (Lawyer), -15 crime, stability -5 |
| Hologram Atelier | REG | Holographics | +25 culture, 2 Artists, +6 tourism |
| Registry of Kin | REG | Mainstream Cloning | +10 culture +5 gold, +1 happy, -10 crime, stability -5 |
| Commons Broadcasting Trust | NW | Media Hivemind | +50 culture +15 espionage, +4 pct culture, +2 happy, +15 tourism, GA 3; every Light-Lag Broadcast Relay +5 culture; needs a Light-Lag Broadcast Relay |
| Kinetic Sculpture Court | REG | Nanorobotics | +20 culture, +5 production, +1 happy, +8 tourism |
| Habitat Public Library | REG | Interactive Glass | +15 culture +10 research, +12 education |
| Citizens' Jury Hall | REG | Machine Ethics | +10 culture, +1 happy, -10 crime, stability -10, Great Statesman 2 |
| Robot Repertory Theatre | REG | Robot Leagues | +20 culture, +2 happy, 1 Artist, +6 tourism |
| Guardians' Chamber | REG | Synthetic Personhood | +10 culture +5 gold, 1 Lawyer, -15 crime, stability -5 |
| Strand Library | REG | DNA Computing | +20 culture +5 research, +3 pct culture, +8 education |
| Petition Commons | REG | Cybersocial Integration | +10 culture +5 gold, +2 happy, -5 pct maintenance, stability -10 |
| Oral History Studio | REG | Personal Robots | +25 culture, +1 happy, +5 education |
| Archive of the Hulls | NW | Deep-Time Archives | +50 culture +20 research, +4 pct culture, +20 education, GS 3; needs an Orbital Memory Vault |
| Legislative Drafting Office | REG | Binary Legislation | -5 pct maintenance, +15 gold +10 culture, 1 Lawyer, stability -5 |
| Colour Organ Hall | REG | Synthetic Synesthesia | +35 culture, +2 happy, 2 Artists, +10 tourism, GA 2 |
| Immersion Playhouse | REG | Simulated Reality | +30 culture, +3 happy, 1 Artist, +10 tourism |
| Library of Ideal Commonwealths | REG | Utopia Destiny | +25 culture +15 research, +12 education |
| Translation Commons | REG | Binary Semiotics | +20 culture +15 espionage +10 gold, +3 espionage defence, 1 Envoy |
| Habitat Census Bureau | REG | Smart Dust | -5 pct maintenance, +15 gold +10 espionage, stability -5 |
| Participatory Budget Council | REG | Social Calculus | +20 gold +10 culture, +2 happy, stability -10 |
| The Great Lexicon | NW | Deep-Time Semiotics | +70 culture +30 research, +5 pct culture, +20 education, GA 3; needs Plaque Engravers' Works |
| Plague Column | REG | Apocalyptic Pathogens | +25 culture, +2 happy +1 health, +5 tourism |
| Mythographers' Hall | REG | Mythological Bestiary | +35 culture, 1 Artist, +8 tourism, GA 2 |
| Equal Standing Commission | REG | Transhumanism | +15 culture, +2 happy, -15 crime, stability -10 |
| Chamber of Lots | REG | Weighted Representation | +25 culture +15 gold, +2 happy, stability -10, GS 2 |
| Blue Marble Gallery | REG | Astroethics | +50 culture, +2 happy, 2 Artists, +15 tourism |
| High Court of the Habitats | NW | Interplanetary Federalism | +60 culture +40 gold, -10 pct maintenance, 2 Lawyers, -30 crime, stability -20, GS 4; every Federal Delegation +5 culture; needs a Habitat Council Hall |
| Seedship Inheritance Library | REG | Embryo Colonization | +40 culture +20 research, +15 education |
| Keepers of the Calendar | NW | Millennial Institutions | +80 culture, +5 pct culture, +4 happy, +20 tourism, stability -10 |
| Hall of Ancestral Faces | REG | Ancestral Reconstruction | +50 culture, +1 happy, +12 tourism |
| Gerousia | REG | Gerontocracy | +20 culture +20 gold, -5 pct maintenance, +1 happy, stability -10, GS 2 |
| Museum of the Human Form | REG | Posthumanism | +60 culture, +2 happy, 1 Artist, +15 tourism |

"stability" = `iRevIdxLocal` (negative lowers the revolution index, as live Habitat Magistracy -5 and Colony
Ombudsman Office -15). Great people: 10 buildings in all (the cap of validator rule R9-BC1 counts National Wonders too): 6 ordinary
(Connectome Gallery, Colour Organ Hall, Mythographers' Hall: Artists 2; Citizens' Jury Hall, Chamber of Lots,
Gerousia: Statesmen 2) and 4 National Wonders (Artists 3 / 3, Statesmen 3 / 4); only Great Artists and Great
Statesmen. No food, no per-citizen effect, no free anything. Batch totals: 965 flat culture, 21 percent
culture modifiers (two ordinary at 3, NWs 4/4/5/5).

## Slot moves

None. Every one of the 34 BC slots of `SLOTS_R9.tsv` holds one building on its own technology. Fill slots and the
link a reader sees: Automated Traffic (self-steering pods let a ring road be closed for festivals), Connectomics
(brain maps shown as art), Mainstream Cloning (kinship records once clones and donors exist), Nanorobotics
(sculpture of moving nanomachines), Robot Leagues (league robots grown nimble enough to act), DNA Computing (a library
written in DNA), Personal Robots (companion robots as patient listeners for oral history), Simulated Reality
(immersive theatre), Smart Dust (sensors that let a census count everything - and the rules that stop it watching),
Apocalyptic Pathogens (an epidemic memorial), Mythological Bestiary (myth-keepers).

## Live Types referenced (all installed, both orbital categories, unlocked no later than the building)

`BUILDING_FB6_LIGHT_LAG_BROADCAST_RELAY` (Media Hivemind), `BUILDING_HZ_ORBITAL_MEMORY_VAULT` (Deep-Time Archives),
`BUILDING_HZ_PLAQUE_ENGRAVERS` (Deep-Time Semiotics), `BUILDING_HZ_HABITAT_ASSEMBLY_HALL` (Habitat Council Hall,
Binary Legislation), `BUILDING_HZ_FEDERAL_DELEGATION` (Interplanetary Federalism; also on planets - its +5 culture
from the High Court applies to every copy you own). Specialists `SPECIALIST_ARTIST`, `SPECIALIST_LAWYER` (shown as
Statesman), `SPECIALIST_HZ_ENVOY`.

## Names

All 34 passed `names_r9.py --mine BC` as free. Changed during the search: "Automaton Theatre" (Hero's automaton theatre
is round 4's QC building) -> Robot Repertory Theatre anchored on R.U.R.; "Earthrise Gallery" (the live Earthrise
Gardens already tells the Earthrise photograph) -> Blue Marble Gallery; "Interpreters' Hall" (House of Interpreters
exists) -> Translation Commons; Voyager Golden Record and Vesalius avoided as anchors (live buildings).

## Sources of the historical claims (Wikipedia articles unless stated)

- Procession Concourse: "Samba school" (yearly parade contests from the early 1930s), "Sambadrome Marques de Sapucai"
  (opened 1984, Oscar Niemeyer).
- Connectome Gallery: "Santiago Ramon y Cajal" (Nobel 1906 with Golgi; drawings exhibited), "Connectome" (C. elegans,
  White et al. 1986), FlyWire whole adult fly brain connectome, Nature, October 2024.
- Genome Rights Court: UNESCO "Universal Declaration on the Human Genome and Human Rights" (11 November 1997, art. 1
  "heritage of humanity", art. 6 discrimination); "Genetic Information Nondiscrimination Act" (2008).
- Hologram Atelier: "Dennis Gabor" (holography 1947, Nobel 1971), "Laser" (1960); Museum of Holography, New York,
  opened December 1976 (Wavefront 1986/1992; Optica OPN; closed 1992, collection to the MIT Museum).
- Registry of Kin: "Parish register" (Cromwell's injunction 1538); "Dolly (sheep)" (born 5 July 1996).
- Commons Broadcasting Trust: "BBC" (Royal Charter from 1 January 1927; Reith, first director-general; "inform,
  educate and entertain").
- Kinetic Sculpture Court: Tate, Naum Gabo "Kinetic Construction (Standing Wave)" 1919-20; Calder Foundation / "Mobile
  (sculpture)" (named by Duchamp, 1931).
- Habitat Public Library: "Carnegie library" (2,509 libraries, 1883-1929).
- Citizens' Jury Hall: "Planning cell" (Peter Dienel, 1970s); "Citizens' Assembly (Ireland)" (99 members, 2016-2018,
  Eighth Amendment, referendum 2018).
- Robot Repertory Theatre: "R.U.R." (premiere National Theatre Prague, 25 January 1921; robots played by actors).
- Guardians' Chamber: Christopher D. Stone, "Should Trees Have Standing?", Southern California Law Review 1972;
  "Te Awa Tupua (Whanganui River Claims Settlement) Act 2017" (two guardians, Crown and iwi).
- Strand Library: Church, Gao, Kosuri, Science 337 (2012) (Harvard, a book in DNA); Goldman et al., Nature 494 (2013)
  (EBI: 154 sonnets, a photograph, 26 s of "I Have a Dream").
- Petition Commons: "Bill of Rights 1689"; "First Amendment to the United States Constitution" (ratified 1791);
  "e-petitions (UK)" (from 2011, 100,000 signatures considered for debate).
- Oral History Studio: Library of Congress, "Born in Slavery: Slave Narratives from the Federal Writers' Project,
  1936-1938" (more than 2,300 first-person accounts).
- Archive of the Hulls: "Archives nationales (France)" (1790); "Public Record Office" (Act of 1838).
- Legislative Drafting Office: "Office of the Parliamentary Counsel (United Kingdom)" (1869); Merigoux, Chataing,
  Protzenko, "Catala: a programming language for the law", ICFP 2021 (Inria).
- Colour Organ Hall: "Louis Bertrand Castel" (ocular harpsichord, 1725); "Prometheus: The Poem of Fire" (1910;
  premiere Moscow 1911 without light; with light, Carnegie Hall, 20 March 1915).
- Immersion Playhouse: "Panorama" / "Robert Barker (painter)" (patent 1787, Leicester Square rotunda 1793);
  "Sensorama" (Morton Heilig, patent 1962).
- Library of Ideal Commonwealths: Henry Morley (ed.), Ideal Commonwealths, Morley's Universal Library, Routledge 1885
  (Project Gutenberg 18638; SF Encyclopedia "Morley, Henry") - also holds Plutarch's Lycurgus and Hall's Mundus
  Alter et Idem, not mentioned.
- Translation Commons: "Nuremberg trials" / "Simultaneous interpretation" (four languages); "Georgetown-IBM experiment"
  (7 January 1954, New York, more than sixty sentences).
- Habitat Census Bureau: "United States census" (decennial since 1790); "Herman Hollerith" (1890 census).
- Participatory Budget Council: "Participatory budgeting" (Porto Alegre, 1989).
- The Great Lexicon: "Oxford English Dictionary" (Philological Society 1857, completed 1928).
- Plague Column: "Plague Column, Vienna" (vowed by Leopold I after the plague of 1679, finished 1693-94); "NAMES
  Project AIDS Memorial Quilt" (National Mall, October 1987).
- Mythographers' Hall: "Physiologus" (Greek, Alexandria, 2nd-4th century), "Bestiary"; "Kalevala" (1835, Lonnrot).
- Equal Standing Commission: "Universal Declaration of Human Rights" (10 December 1948, Article 1); "Julian Huxley" /
  "Transhumanism" (essay "Transhumanism" in New Bottles for New Wine, 1957).
- Chamber of Lots: "Kleroterion" (Athenian Agora finds), "Boule"; "Doge of Venice" (election procedure from 1268).
- Blue Marble Gallery: "The Blue Marble" (7 December 1972), "Pale Blue Dot" (14 February 1990, about 6 billion km).
- High Court of the Habitats: "Judiciary Act of 1789", "Marbury v. Madison" (1803); "High Court of Australia" (first
  sat 1903; federation 1901).
- Seedship Inheritance Library: "Orbis Pictus" (Comenius, Nuremberg 1658).
- Keepers of the Calendar: "Julian calendar" (in force 45 BC), "Gregorian calendar" (Inter gravissimas, 1582,
  4 October followed by 15 October).
- Hall of Ancestral Faces: "Mikhail Gerasimov" (facial reconstruction; Timur, Gur-e Amir, Samarkand, 1941).
- Gerousia: "Gerousia" (28 over sixty plus the two kings, life members chosen by acclamation; probouleusis and
  capital trials; Plutarch, Lycurgus 26).
- Museum of the Human Form: "Polykleitos" (Canon, Doryphoros "Spear-Bearer"), "Vitruvian Man" (c. 1490).

## Validation

`python content9	ools_wipalidate_r9.py staging\BC`: ERRORS: 0, WARNINGS: 2 - both R9-E13 (by review) on
`GlobalBuildingExtraCommerces`: the Commons Broadcasting Trust gives +5 culture to every Light-Lag Broadcast Relay you
own, the High Court +5 culture to every Federal Delegation; live precedent Orbital Heritage Trust (+15 culture per
cislunar colony core). It scales with the number of cities, not with population. `_workerify_bc.py`: BC CHECK: 0
problems. The first validator run found 14 great-people buildings (NWs counted) and -10 maintenance on an ordinary
building; both fixed in the generator.

## Doubts and points for the coordinator

- `iEspionageDefense` (Translation Commons 3) is treated as this building's one percent modifier; if the validator
  counts it otherwise, nothing else changes.
- `SPECIALIST_LAWYER` is the live specialist whose pedia is the Great Statesman's (texts call the slot "Statesman").
- `iRevIdxLocal` values (-5 to -20) follow the live orbital Magistracy / Ombudsman; the High Court's -20 is the
  strongest.
- Culture is the batch's main output: 965 flat and 21 percent over 34 buildings; the 40 percent test of guide 5 is
  for the coordinator's model across all batches.
- For a later round (outside scope): a "Festival" event chain for the Keepers of the Calendar.

## Review (2026-11-15)

Reviewed and changed through the generator: see `content\r9\review\REVIEW_BC.md` (culture percent halved to 10;
Plague Column -> Epidemic Memorial, Hall of Ancestral Faces -> Hall of Lost Works; "Statesman" slots are named "Lawyer",
as the game shows them). The tables above are the author's and predate the review; `_work\table_bc.md` is current.
