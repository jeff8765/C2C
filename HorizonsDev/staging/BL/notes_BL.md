# Batch BL "Laboratories" (round 9 "Firmament") - notes

> Reviewed 2026-11-15: see content/r9/review/REVIEW_BL.md for the subjects and texts changed in review; where this file and the review differ, the review and _work/table_bl.md are current.

Experimental science for orbital cities: 34 slot buildings, one on every technology whose `slots` names BL in
`content\r9\SLOTS_R9.tsv` - 29 ordinary buildings and 5 National Wonders (Nanotech 13 + 2 NW, Transhuman 9 + 2 NW,
Stellar 7 + 1 NW). Every building lists exactly `MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`.

Files (all written by `_work\gen_bl.py`, except this one):
`Modules\Horizons\Horizons_BL_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_BL_CIV4GameText.xml`,
`art_BL.tsv` (34 icons + 5 splashes), `_work\table_bl.md` (the generated table), `_work\verify_bl.py` (checker).

## What the batch is

Main output research (flat `CommerceChanges` research on all 34). 28 of 34 do something else as well: specialist
slots (Scientist 5 buildings, Doctor 2), education (2), culture (5), health or happiness (11), production (7), gold
(2), espionage (1), lower flammability / disease / air pollution (3), Great Scientist points (6 buildings, the guide's
maximum). Percent research modifiers on 3 ordinary buildings (3 each) and 3 National Wonders (4, 4, 5). No food, no
per-citizen effect, no trade route, no population gate.

Numbers per era (ordinary buildings): research 20-30 in Nanotech (commerce total at most 30 of the cap 40), 30-45 in
Transhuman (at most 45 of 60), 45-70 in Stellar (at most 70 of 90); production 5-10; happiness + health at most 2.
Live orbital laboratories of the same columns give 25-40 research plus a 10-20 percent modifier (Habitat Quantum
Annex, Orbital Lyceum, Orbital Compute Annex, Picoscale Materials Laboratory, read with `showb.py`); round 9's cap of 3
percent makes these weaker per building, as intended ("breadth, not power").

## Table

| Type | name | class | technology (cost_col) | cost | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_COSMIC_RAY_GENOMICS_LAB | Cosmic-Ray Genomics Laboratory | REG | Gene Enhancement (101) | 3385 | +25 research, +1 health |
| BUILDING_HZ_INTERPLANETARY_NETWORK_TESTBED | Interplanetary Network Testbed | REG | Mesh Networks (101) | 3385 | +20 research, +10 gold |
| BUILDING_HZ_MACHINE_CONSCIOUSNESS_INSTITUTE | Machine Consciousness Institute | NW | Synthetic Sentience (103) | 7330 | +50 research, +10 culture, +4 percent research, 3 Great Scientist points |
| BUILDING_HZ_EXTREMOPHILE_RESEARCH_STATION | Extremophile Research Station | REG | Biomimetics (104) | 3805 | +25 research, +1 health, 1 Scientist slot |
| BUILDING_HZ_COOL_FLAME_LAB | Cool Flame Combustion Laboratory | REG | Novus Chemistry (104) | 3805 | +25 research, -15 flammability a turn |
| BUILDING_HZ_LAZARUS_INSTITUTE | Lazarus Institute | NW | De-Extinction (105) | 7950 | +40 research, +20 culture, +2 happiness, 2 GS points; needs a Cosmic-Ray Genomics Laboratory |
| BUILDING_HZ_NEURAL_INTERFACE_LAB | Neural Interface Laboratory | REG | Exocortex Networks (106) | 4145 | +25 research, 1 Scientist slot, +10 education |
| BUILDING_HZ_MATERIALS_EXPOSURE_LAB | Materials Exposure Laboratory | REG | Superstrong Alloys (106) | 4145 | +20 research, +5 production |
| BUILDING_HZ_MEMORY_PROSTHESIS_LAB | Memory Prosthesis Laboratory | REG | Memory Prostheses (106) | 4145 | +25 research, +1 health, 1 Doctor slot |
| BUILDING_HZ_CLOSED_ECOLOGY_LAB | Closed Ecology Laboratory | REG | Environmental Economics (107) | 4315 | +25 research, +2 health, -10 air pollution |
| BUILDING_HZ_PROTEIN_CRYSTAL_LAB | Protein Crystal Laboratory | REG | Molecular Machines (107) | 4315 | +30 research |
| BUILDING_HZ_ULTRACOLD_ATOM_LAB | Ultracold Atom Laboratory | REG | Quantum Computing (107) | 4315 | +25 research, +3 percent research |
| BUILDING_HZ_SPACEFLIGHT_IMMUNOLOGY_LAB | Spaceflight Immunology Laboratory | REG | Cyberimmunology (108) | 4485 | +25 research, +1 health, -15 disease |
| BUILDING_HZ_COMPLEX_PLASMA_LAB | Complex Plasma Laboratory | REG | Electromagnetic Voltage (108) | 4485 | +30 research, +5 production |
| BUILDING_HZ_BIOMINING_LAB | Biomining Laboratory | REG | Designer Microbiology (109) | 4655 | +25 research, +8 production |
| BUILDING_HZ_NEURAL_ORGANOID_LAB | Neural Organoid Laboratory | REG | Neuron Engineering (111) | 5055 | +35 research, 2 Scientist slots |
| BUILDING_HZ_COMPARATIVE_COGNITION_LAB | Comparative Cognition Laboratory | REG | Species Uplifting (111) | 5055 | +30 research, +10 culture, +1 happiness |
| BUILDING_HZ_MINIMAL_GENOME_LAB | Minimal Genome Laboratory | REG | Artificial Life (115) | 5905 | +40 research, 2 GS points |
| BUILDING_HZ_AUTONOMOUS_DISCOVERY_LAB | Autonomous Discovery Laboratory | REG | Technological Singularity (115) | 5905 | +35 research, +3 percent research |
| BUILDING_HZ_SELF_HEALING_MATERIALS_LAB | Self-Healing Materials Laboratory | REG | Animamaterials (116) | 6155 | +30 research, +10 production |
| BUILDING_HZ_SUPERHEAVY_ELEMENT_LAB | Superheavy Element Laboratory | REG | Artificial Nucleosynthesis (116) | 6155 | +45 research |
| BUILDING_HZ_VARIABLE_GRAVITY_CENTRIFUGE | Variable-Gravity Research Centrifuge | NW | Speculative Physiology (116) | 12310 | +70 research, +3 health, 1 Scientist + 1 Doctor slot; needs a Stanford Torus |
| BUILDING_HZ_MIND_MACHINE_COUPLING_LAB | Mind-Machine Coupling Laboratory | REG | Binary Psychokinesis (117) | 6405 | +35 research, +10 production |
| BUILDING_HZ_TORPOR_RESEARCH_LAB | Torpor Research Laboratory | REG | Human Transmutation (117) | 6405 | +35 research, +2 health |
| BUILDING_HZ_DIGITAL_EARTH_INSTITUTE | Digital Earth Institute | NW | Terra Computer (117) | 12810 | +80 research, +20 gold, +4 percent research, 3 GS points; needs an Orbital Compute Annex |
| BUILDING_HZ_METAMATERIAL_OPTICS_LAB | Metamaterial Optics Laboratory | REG | Nanomorphics (118) | 6655 | +40 research, +10 espionage |
| BUILDING_HZ_ANTIMATTER_GRAVITY_LAB | Antimatter Gravity Laboratory | REG | Antimatter Production (124) | 8405 | +55 research |
| BUILDING_HZ_SUNSHADE_CRYOGENICS_LAB | Sunshade Cryogenics Laboratory | REG | Planetary Sunshades (126) | 9105 | +55 research, +10 production |
| BUILDING_HZ_SOCIAL_SIMULATION_LAB | Social Simulation Laboratory | REG | Cultural Evolution (127) | 9455 | +45 research, +20 culture, +15 education |
| BUILDING_HZ_ISOLATION_STUDIES_LAB | Isolation Studies Laboratory | REG | Generation Ships (127) | 9455 | +45 research, +2 happiness |
| BUILDING_HZ_LABORATORY_OF_NATIONS | Laboratory of Nations | NW | Perpetual Peace (129) | 20310 | +120 research, +30 culture, +5 percent research, 3 GS points; needs Freefall Institutes |
| BUILDING_HZ_ANALOGUE_GRAVITY_LAB | Analogue Gravity Laboratory | REG | Singularity Stabilization (133) | 11755 | +65 research, 2 GS points |
| BUILDING_HZ_EXOTIC_ATOM_LAB | Exotic Atom Laboratory | REG | Picotechnology (134) | 12155 | +70 research, +10 production |
| BUILDING_HZ_REVERSIBLE_COMPUTING_LAB | Reversible Computing Laboratory | REG | Stellar Computing (134) | 12155 | +60 research, +3 percent research |

In-city requirements (all checked: buildable in both orbital categories and unlocked no later than the building):
Lazarus Institute - Cosmic-Ray Genomics Laboratory (own batch, x125 <= x129); Variable-Gravity Research Centrifuge -
`BUILDING_HZ_STANFORD_TORUS` (round 3 hull, x133 <= x143); Digital Earth Institute - `BUILDING_FB8_COMPUTE_ANNEX`
(Orbital Compute Annex, same technology); Laboratory of Nations - `BUILDING_HZ_FREEFALL_INSTITUTES` (round 3 minds
district, x141 <= x156). The Machine Consciousness Institute was first gated on Ring Colleges, which unlock later
(x129 > x127); the gate was dropped.

## Slot moves

None. Two `fill` slots are close to live subjects and were kept on purpose:
* Antimatter Production already has the Deep Space Antimatter Research Center (general antimatter research). The
  Antimatter Gravity Laboratory is one named experiment (does antihydrogen fall? ALPHA-g 2023), not a second research
  centre. If the coordinator judges it a repeat, the nearest free target within three cost columns is Planetary
  Sunshades (126, cis_n 0) - but BL already holds that slot.
* Generation Ships has the Generation School; the Isolation Studies Laboratory is research into isolated crews
  (Mars-500), not a school.

Subjects avoided because live orbital buildings already cover them (from `orbital_buildings_now_r9.tsv`):
containerless processing (Containerless Processing Bay, Containerless Melt Foundry - hence the Materials Exposure
Laboratory on Superstrong Alloys), genome and seed vaults (Orbital Genome Vault, Cislunar Germline Vault, Kuiper
Cryovault, Embryo Cryobank - hence the Lazarus Institute instead of a gene ark), data vaults (Orbital Memory Vault,
Total History Archive, Trojan Deep-Time Vault - hence the Digital Earth Institute instead of an archive), AI
containment (Mind Containment Vault).

## Sources of the historical claims (by building)

* Cosmic-Ray Genomics: Garrett-Bakelman et al., "The NASA Twins Study", Science 364 (2019), published 12 April 2019
  (Scott Kelly, 340 days, March 2015 - March 2016); Hashimoto et al., "Extremotolerant tardigrade genome and improved
  radiotolerance of human cultured cells by tardigrade-unique protein", Nature Communications 7, 12808 (2016), about
  40 percent less X-ray damage.
* Interplanetary Network Testbed: Interplanetary Internet study at JPL from 1998 with Vinton Cerf; NASA DINET test on
  the EPOXI / Deep Impact spacecraft, October-November 2008; DTN in operation on the ISS since 2016 (NASA SCaN pages
  on delay/disruption tolerant networking).
* Machine Consciousness Institute: A. M. Turing, "Computing Machinery and Intelligence", Mind 59 (1950); G. Tononi,
  "An information integration theory of consciousness", BMC Neuroscience 5:42 (2004); Butlin, Long et al.,
  "Consciousness in Artificial Intelligence: Insights from the Science of Consciousness" (arXiv, August 2023).
* Extremophile Research Station: Joensson et al., "Tardigrades survive exposure to space in low Earth orbit",
  Current Biology 18 (2008), Foton-M3, September 2007 (TARDIS); Sancho et al., Astrobiology 7 (2007), lichens on
  BIOPAN-5 / Foton-M2, 2005 (about 15 days); Kawaguchi et al., Frontiers in Microbiology 11:2050 (2020), Tanpopo,
  Deinococcus radiodurans after three years outside the ISS.
* Cool Flame Combustion Laboratory: Nayagam, Dietrich, Ferkul, Hicks, Williams, "Can cool flames support
  quasi-steady alkane droplet burning?", Combustion and Flame 159 (2012) - FLEX on the ISS, n-heptane; Apollo 1
  fire 27 January 1967; Mir fire 23 February 1997.
* Lazarus Institute: Folch et al., Theriogenology 71 (2009) - bucardo clone born 30 July 2003, died minutes later
  of a lung defect; last bucardo (Celia) died January 2000; UNSW "Lazarus Project" (gastric-brooding frog embryos,
  announced March 2013; species extinct in the 1980s); "Lazarus taxon" coined by Flessa and Jablonski (1983).
* Neural Interface Laboratory: Hochberg et al., Nature 442 (2006) - BrainGate, implant 2004, 96-electrode array;
  Hochberg et al., Nature 485 (2012) - robotic arm, drinking from a bottle; speech neuroprostheses Willett et al. and
  Metzger et al., Nature 2023.
* Materials Exposure Laboratory: NASA LDEF - deployed by STS-41-C (Challenger) 7 April 1984, retrieved by STS-32
  (Columbia) January 1990 after 69 months, 57 experiments, 12-sided; MISSE first deployed by STS-105, August 2001.
* Memory Prosthesis Laboratory: Berger et al., J. Neural Eng. 8 (2011) (rats); Hampson et al., J. Neural Eng. 15
  (2018) 036014 - about 35 percent better recall.
* Closed Ecology Laboratory: BIOS-3 Krasnoyarsk, crews of up to three, longest run 180 days (1972-73); Biosphere 2,
  26 September 1991 - 26 September 1993, oxygen added in 1993; Yuegong-1 "Lunar Palace 365", 370 days, May 2017 - May
  2018.
* Protein Crystal Laboratory: Abrahams, Leslie, Lutter, Walker, Nature 370 (1994) (ATP synthase; Walker Nobel 1997);
  Nobel Prize in Chemistry 2009 (Ramakrishnan, Steitz, Yonath, ribosome); Littke and John, Science 225 (1984)
  (Spacelab 1, 1983, larger lysozyme and beta-galactosidase crystals).
* Ultracold Atom Laboratory: Anderson, Ensher, Matthews, Wieman, Cornell, Science 269 (1995); Becker et al., Nature
  562 (2018) - MAIUS-1, 23 January 2017; Aveline et al., Nature 582 (2020) - NASA Cold Atom Lab (launched May 2018).
* Spaceflight Immunology Laboratory: Cogoli, Tschopp, Fuchs-Bislin, Science 225 (1984) 228-230 (Spacelab 1, 1983;
  T-cell activation strongly suppressed - the review in J. Biol. Res. 2003 gives more than 95 percent; the text says
  only "hardly responded"); latent herpes virus reactivation in astronauts (Mehta, Pierson et al., NASA studies);
  review PMC5515533 (2016).
* Complex Plasma Laboratory: Thomas, Morfill et al., Phys. Rev. Lett. 73 (1994), and Chu and I (1994), plasma
  crystals; PKE-Nefedov on the ISS 2001-2005, PK-3 Plus 2006-2013, PK-4 from 2014 (DLR / Max Planck / Russian Academy
  of Sciences).
* Biomining Laboratory: Cockell et al., "Space station biomining experiment demonstrates rare earth element
  extraction in microgravity and Mars gravity", Nature Communications 11, 5523 (2020) - BioRock, ISS, 2019.
* Neural Organoid Laboratory: Lancaster, Knoblich et al., Nature 501 (2013); brain organoids flown on SpaceX CRS-19,
  December 2019 (Muotri, UC San Diego).
* Comparative Cognition Laboratory: Skylab 3 (1973) spiders Arabella and Anita, student experiment of Judith Miles
  (Lexington, Massachusetts); mummichog fish on Skylab 3 swam in loops, fry hatched in orbit swam normally (NASA
  SP-377, Skylab life sciences); Laika, Sputnik 2, November 1957.
* Minimal Genome Laboratory: Gibson et al., Science 329 (2010) (JCVI-syn1.0); Hutchison et al., Science 351 (2016)
  (JCVI-syn3.0, 473 genes, 149 of unknown function).
* Autonomous Discovery Laboratory: King et al., "The Automation of Science", Science 324 (2009) (Adam); Williams et
  al., Royal Society Interface 12 (2015) (Eve).
* Self-Healing Materials Laboratory: White, Sottos et al., "Autonomic healing of polymer composites", Nature 409
  (2001); Toohey et al., Nature Materials 6 (2007) (microvascular networks).
* Superheavy Element Laboratory: Oganessian et al., Phys. Rev. C 74 (2006) - element 118 events of 2002 at JINR
  Dubna with LLNL; name approved by IUPAC November 2016; island of stability (Myers and Swiatecki 1966).
* Variable-Gravity Research Centrifuge: Centrifuge Accommodations Module, built by JAXA, cancelled 2005 (Wikipedia
  "Centrifuge Accommodations Module"; NASA decision September 2005), 2.5 m centrifuge rotor; JAXA MARS / Mouse
  Habitat Unit in Kibo, 2016. The module's present display at Tsukuba is disputed and is NOT claimed.
* Mind-Machine Coupling Laboratory: Collinger et al., The Lancet 381 (2013) - 7-degree-of-freedom arm, 2012,
  University of Pittsburgh (the participant is a private person and is not named); Kontur-2 (DLR / Roscosmos),
  2015-2016, force-feedback joystick on the ISS.
* Torpor Research Laboratory: Dausmann et al., "Hibernation in a tropical primate", Nature 429 (2004); NIAC Phase I
  "Torpor Inducing Transfer Habitat for Human Stasis to Mars" (award July 2013, final report 2014,
  nasa.gov/.../Bradford_2013_PhI_Torpor.pdf); ESA hibernation studies (2019 onward).
* Digital Earth Institute: Al Gore, "The Digital Earth", speech at the California Science Center, 31 January 1998;
  Earth Simulator (JAMSTEC) top of the TOP500 June 2002 - June 2004; EU Destination Earth initiative (2020s).
* Metamaterial Optics Laboratory: Veselago, Sov. Phys. Usp. (1968; Russian 1967); Pendry, Schurig, Smith, Science
  312 (2006); Schurig et al., Science 314 (2006) (Duke University microwave cloak, October 2006).
* Antimatter Gravity Laboratory: Andresen et al. (ALPHA), Nature 468 (2010); Anderson et al. (ALPHA-g), Nature 621
  (2023).
* Sunshade Cryogenics Laboratory: JWST launch 25 December 2021, five-layer sunshield, cold side below about 50 K, hot
  side up to about 85 C (NASA JWST pages); Planck HFI at 0.1 K (ESA).
* Social Simulation Laboratory: T. Schelling, "Dynamic Models of Segregation", J. Math. Sociology 1 (1971); R.
  Axelrod, J. Conflict Resolution 24 (1980) (tournament, TIT FOR TAT by Anatol Rapoport); Axelrod, "The Dissemination
  of Culture", J. Conflict Resolution 41 (1997).
* Isolation Studies Laboratory: Mars-500, 3 June 2010 - 4 November 2011, 520 days, six men, IBMP Moscow; Basner et
  al., PNAS 110 (2013); Basner et al., PLOS ONE 9 (2014) (one crew member with depressive symptoms much of the time).
* Laboratory of Nations: CERN convention in force 29 September 1954, twelve founding states; SESAME inaugurated May
  2017 at Allan, Jordan (members Cyprus, Egypt, Iran, Israel, Jordan, Pakistan, Palestine, Turkey); ISS continuously
  crewed since November 2000.
* Analogue Gravity Laboratory: Hawking, Nature 248 (1974); Unruh, Phys. Rev. Lett. 46 (1981); Steinhauer, Nature
  Physics 12 (2016) and Munoz de Nova et al. (Steinhauer group), Nature 569 (2019).
* Exotic Atom Laboratory: Pohl et al., "The size of the proton", Nature 466 (2010) (PSI; 0.84 fm against 0.877);
  Alvarez et al., Phys. Rev. 105 (1957) - muon-catalysed fusion seen in 1956 in a liquid-hydrogen bubble chamber.
* Reversible Computing Laboratory: Landauer, IBM J. Res. Dev. 5 (1961); Bennett, IBM J. Res. Dev. 17 (1973); Berut
  et al., Nature 483 (2012).

Web checks made while writing (2026-11-15): NIAC torpor award dates, Cogoli 1984, Centrifuge Accommodations Module
cancellation. The rest are standard published facts recorded above.

## Validation (2026-11-15)

`validate_r9.py staging\BL`: `ERRORS: 0  WARNINGS: 0` (the five R9-T4 warnings of the first run - National Wonder
strategies with a third label sentence - were fixed in the generator). `_work\verify_bl.py`: `34 buildings, 0 errors`.
`names_r9.py --batch BL`: 0 clashes.

## Doubts / for the coordinator

* The 40-percent research test of guide 5 cannot be checked inside one batch: BL adds about 1,500 flat research and
  +25 percent research modifiers (3 x 3 ordinary + 4 + 4 + 5 NW) to a city that holds everything. If the test, together
  with BS, comes out too high, cut the modifiers first (the generator has them in one place each).
* The guide's art rule says "a splash for every wonder"; round 8 gave National Wonders splashes too, so all five NWs
  have one.
* Text style: pedia texts are 95-140 words; most buildings are built on real experiments and are written to the
  90-160 rule.

## For a later round

* An event chain "First Light of a Lazarus Species" (a revived species leaves its sealed habitat) would suit the
  Lazarus Institute - events are outside this round's scope.
