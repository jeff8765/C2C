# Review of batch BL "Laboratories" (round 9) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - five subjects replaced (repeats of live buildings on the same or a neighbouring
technology, one of them also a repeat inside BL), two dominated buildings given a second use, five texts corrected.

Final runs (after the changes): `validate_r9.py staging\BL` -> `ERRORS: 0  WARNINGS: 0`; `verify_bl.py` -> `34
buildings, 0 errors`, great-people buildings 6, second use 30 of 34; `names_r9.py --batch BL` -> `0 clash(es)`. All
pedia texts 60-160 words, ASCII.

## Changes (all through `_work\gen_bl.py`; new subjects keep class, technology, cost and effect)

* Interplanetary Network Testbed (`HZ_INTERPLANETARY_NETWORK_TESTBED`) -> **Swarm Networking Laboratory**
  (`HZ_SWARM_NETWORKING_LAB`), Mesh Networks. Reason: delay-tolerant bundle networking with the JPL story is the live
  Bundle Relay Station (Interplanetary Internet, four columns on), and its link to Mesh Networks was weak. New: mesh
  networks for satellite swarms (EDSN lost 3 Nov 2015, Nodes 2016).
* Variable-Gravity Research Centrifuge NW (`HZ_VARIABLE_GRAVITY_CENTRIFUGE`) -> **Space Embryology Institute**
  (`HZ_SPACE_EMBRYOLOGY_INSTITUTE`), Speculative Physiology, Stanford Torus gate kept. Reason: the live Low-Gravity
  Physiology Institute on the same technology studies bodies across gravities with the same +3 health and a Doctor
  slot; BE's Variable-Gravity Resort also spins rings at chosen gravities. New: how mammal life begins in space
  (Kosmos 1514 rats 1983, ISS mouse embryos 2021/2023) - distinct from growth and adult physiology.
* Mind-Machine Coupling Laboratory (`HZ_MIND_MACHINE_COUPLING_LAB`) -> **Brain-to-Brain Interface Laboratory**
  (`HZ_BRAIN_TO_BRAIN_LAB`), Binary Psychokinesis. Reason: steering remote machines is the live Teleoperation Command
  Loft (same technology), and its cortex-implant arm repeated BL's own Neural Interface Laboratory (2012 robotic arm
  in both). New: mind-to-mind links (Rao and Stocco 2013, BrainNet 2019).
* Self-Healing Materials Laboratory (`HZ_SELF_HEALING_MATERIALS_LAB`) -> **Living Materials Laboratory**
  (`HZ_LIVING_MATERIALS_LAB`), Animamaterials. Reason: self-sealing hulls are the live Claytronic Hull Swarm (same
  technology) and Self-Healing Hull Ecology (Artificial Life, next column). New: grown materials (living bricks 2020,
  NIAC myco-architecture 2018).
* Antimatter Gravity Laboratory (`HZ_ANTIMATTER_GRAVITY_LAB`) -> **Antiproton Therapy Laboratory**
  (`HZ_ANTIPROTON_THERAPY_LAB`), Antimatter Production; advisor Science -> Growth, flavour Growth 1 added. Reason (the
  question in the task): the live Deep Space Antimatter Research Center on the same technology "researches its
  properties"; a lab measuring antihydrogen's properties is that idea named, and BM's Annihilation Safety Office tells
  the same ALPHA 2010 fact. New: medicine (PET, CERN's ACE experiment, antiprotons four times as damaging at the end of
  their path, 2006).
* Ultracold Atom Laboratory: was weaker in every respect than the live Habitat Quantum Annex (same technology: 30
  research and 10 percent against 25 and 3) -> **+1 Scientist slot**; pedia re-aimed from "building quantum computers"
  (the Annex) to quantum simulators and atom interferometers; Strategy names the slot.
* Autonomous Discovery Laboratory: weaker in every respect than the live Station Cognition Cluster (40 + 20 percent +
  Scientist against 35 + 3 percent) -> **+5 production** (flavour Production 1); last pedia sentence and Strategy say so.
* Sunshade Cryogenics Laboratory: pedia told the same JWST sunshield facts as BS's Sunshielded Infrared Telescope
  (and the live Halo Orbit Observatory's sunshade); rewritten on Planck's shading and cooling chain (0.1 K on 3 July
  2009, helium out January 2012). Same idea under two names? No - a laboratory vs a telescope; only the text repeated.
* Metamaterial Optics Laboratory: dropped "make a hull harder to see" (the live Deep Space Cloaking is on the same
  technology); the espionage now comes from sharper sensors, said in pedia and Strategy.
* Minimal Genome Laboratory: dropped "cells that repair hulls" (live Self-Healing Hull Ecology on the same technology).
* Comparative Cognition Laboratory: "young that hatched in orbit swam normally" removed - NASA's Skylab fish report
  (MA-161, NTRS 19760016005) says hatchlings in orbit looped as well; the fish now "swam in tight loops".
* Lazarus Institute: "a team at the University of New South Wales" -> "Australian researchers" (the project was
  UNSW with the University of Newcastle), "from preserved tissue" added.
* Culture-percent trim (decision 13): BL has no culture percent modifier - nothing to halve. No "by review" warning.

## Judged and kept

* Machine Consciousness Institute without an in-city requirement: acceptable. One copy per player already bounds it;
  BS's Orbital Sample Receiving Facility has none either; the only live candidates on or before x127 (Cislunar Control
  System) are cislunar-only and would lock deep-space colonies out. Against BY's Tribunal of Minds: science that
  assesses minds vs a court that rules on them - plainly different.
* Spaceflight Immunology Laboratory vs the live Habitat Immunity Bay (same technology): research on immune change in
  free fall vs an epidemic-response service. Memory Prosthesis Laboratory vs the live Neuroprotection Ward (same
  technology): development lab vs clinic. Superheavy Element Laboratory vs Transmutation Assay Ring: element search vs
  isotope trade. Exotic Atom Laboratory vs Picoscale Materials Laboratory: muonic atoms vs isotopic materials. Social
  Simulation Laboratory vs Memetic Conservatory: computer models vs bred songs. All kept.
* BS and BL hold no idea twice after the Sunshade rewrite (Quantum Computing has a telescope in BS and a cold-atom lab
  in BL).
* Research stays at its staged size (decision 13). The two numeric additions are a Scientist slot and +5 production.

## Fact checks (claim - source - verdict)

National Wonders:
* Turing, "Computing Machinery and Intelligence", Mind 1950, imitation game - Wikipedia - true. Tononi IIT 2004 -
  Wikipedia "Integrated information theory" - true. 2023 checklist - Butlin, Long et al., arXiv 2308.08708 (17 Aug
  2023), indicator properties - true.
* Bucardo: last animal found dead 6 January 2000; clone born 30 July 2003, died minutes later, lung defect - Wikipedia
  "Bucardo" - true. Gastric-brooding frog extinct 1980s; Lazarus Project announced March 2013, embryos from preserved
  material - Wikipedia "Gastric-brooding frog" - true, attribution corrected (see above).
* Kosmos 1514: 14-19 December 1983, pregnant rats launched on gestation day 13 of 21, normal litters after return -
  Wikipedia "Kosmos 1514" - true (new text). ISS mouse embryos: frozen two-cell embryos flown 2021, cultured four days,
  some reached blastocysts, iScience October 2023 (Wakayama, Yamanashi/RIKEN) - Science News, phys.org - true (new).
* Gore "The Digital Earth", California Science Center, 31 January 1998 - Wikipedia "Digital Earth" - true. Earth
  Simulator fastest 2002-2004, built for climate models - Wikipedia - true.
* CERN convention in force 29 September 1954, twelve states - Wikipedia "CERN" - true. SESAME opened 16 May 2017 at
  Allan, Jordan; members Cyprus, Egypt, Iran, Israel, Jordan, Pakistan, Palestine, Turkey - Wikipedia "SESAME" - true.

Ordinary buildings (15 of 29):
* Dsup cut X-ray damage in human cells by about 40 percent, Hashimoto et al., Nat. Commun. 2016 - Nature News 2016
  ("about 40%"; other reports say about half) - accepted.
* Tanpopo: Deinococcus pellets alive after three years outside the ISS, Kawaguchi et al., Front. Microbiol. 2020 -
  true.
* FLEX: heptane droplets kept burning in an invisible cool flame after the visible flame went out; Nayagam, Williams -
  NASA ISS research blog 25 Oct 2013, NTRS 20140006750 - true.
* LDEF released by Challenger 7 April 1984, retrieved by Columbia (STS-32) January 1990, 69 months, 57 experiments,
  12-sided - Wikipedia - true.
* Hampson et al., J. Neural Eng. 15 (2018) 036014, recall improved 35-37 percent - PubMed 29589592, USC release - true
  ("about a third").
* BIOS-3 crew of three, 180 days 1972-73 - Wikipedia "BIOS-3" - true. Yuegong-1 370 days - Wikipedia - true.
* Skylab 3 spiders Arabella and Anita, student Judith Miles of Lexington, Massachusetts, ragged webs then better ones -
  NASA / Atlas Obscura - true. Mummichog fry "swam normally" - NTRS 19760016005 - WRONG, removed.
* JCVI-syn1.0 2010 (Gibson et al., Science); JCVI-syn3.0 2016, 473 genes, 149 unknown - Wikipedia "Mycoplasma
  laboratorium" - true.
* Mars-500: 3 June 2010 - 4 November 2011, six men, IBMP Moscow; sleep problems in four; one crew member with
  depressive symptoms most weeks (Basner et al., PNAS 2013; PLOS ONE 2014) - Wikipedia, PLOS ONE abstract - true.
* Muonic hydrogen, Pohl et al. 2010 at PSI, proton about 4 percent smaller; resolved by about 2019-2022 - Wikipedia
  "Proton radius puzzle" - true ("took a decade").
* Swarm networking: EDSN (eight satellites) lost in the ORS-4 / Super Strypi failure of 3 November 2015; Nodes (two
  CubeSats) released from the ISS 16 May 2016 to test swarm command and data exchange - NASA "Small satellites to
  demonstrate swarm communications", Wikipedia "Super Strypi", spaceref/phys.org - true (new text; the text claims
  the aims, not the results).
* Rao and Stocco, University of Washington, 12 August 2013, EEG to TMS, finger pressed the key to fire a cannon - UW
  News 27 Aug 2013 - true. BrainNet: three people, two senders and a receiver, Tetris-like game, Scientific Reports
  9:6115, April 2019 - PMC6467884 - true (new text).
* Living building material: sand, gelatin and Synechococcus; halves regrow; one brick became eight in three
  generations; Heveran et al., Matter 2020, CU Boulder - CU Boulder release 15 Jan 2020 - true. NIAC myco-architecture
  Phase I 2018 (Rothschild) - NASA NIAC page - true (new text).
* ACE at CERN: hamster cells in gelatine; antiprotons four times as damaging at the end of the beam for equal damage at
  the entrance; Radiotherapy and Oncology 2006 - CERN Courier Dec 2006, ScienceDaily 31 Oct 2006 - true (new text;
  a start year 2003 could not be confirmed and is not stated).
* Planck launched 14 May 2009; detectors 0.1 K on 3 July 2009; HFI helium exhausted January 2012 - Wikipedia "Planck
  (spacecraft)" - true (new text).
Not rechecked (author's sources stand): Twins Study 2019, TARDIS 2007, BrainGate 2006, Littke and John 1984, MAIUS-1
2017 / Cold Atom Lab, Cogoli 1984, PKE-Nefedov, BioRock 2020, organoids 2013/2019, Adam 2009, oganesson 2002/2016,
Dausmann 2004, NIAC torpor 2013, Veselago / Duke cloak 2006, Schelling / Axelrod, Hawking / Unruh / Steinhauer,
Landauer / Bennett / Berut, Alvarez 1956.

## For the coordinator

1. Five Types changed (`HZ_SWARM_NETWORKING_LAB`, `HZ_SPACE_EMBRYOLOGY_INSTITUTE`, `HZ_BRAIN_TO_BRAIN_LAB`,
   `HZ_LIVING_MATERIALS_LAB`, `HZ_ANTIPROTON_THERAPY_LAB`); nothing referred to the old ones; `art_BL.tsv` has their
   new icon (and one splash) rows. `notes_BL.md` still shows the authors' table - this file supersedes it.
2. The "weaker than a live building of the same technology" test cannot be applied against Pepper2000 entries (research
   +400 to +1000 on another scale); I judged against the FutureBuildings / Horizons entries only.

## To see in the game

* Space Embryology Institute needs a Stanford Torus in the city (round-3 hull, x133 <= x143) - confirm it shows.
* Ultracold Atom Laboratory's new Scientist slot and Autonomous Discovery Laboratory's +5 production show in the
  city screen.

## Follow-up by r9-rev-b (2026-11-15, decision 22)

* Cool Flame Combustion Laboratory: flammability -15 moved from `PropertyManipulators` / `PROPERTYSOURCE_CONSTANT`
  (added every turn without limit - flammability has no decay and is not source-drain) to the static `Properties`
  form, same size (-15; live late buildings use -10 to -25). New helper `static_props` in `_work\gen_bl.py`; summary
  "-15 flammability a turn" -> "flammability -15".
* `_work\verify_bl.py`: the "second use" count now also sees static `Properties` (else the lab dropped out, 30 -> 29).
  Nothing else changed.
* Runs: `verify_bl: 34 buildings, 0 errors`, second use 30 of 34; `validate_r9.py staging\BL` ERRORS: 0 WARNINGS: 0;
  `names_r9.py --batch BL` 0 clashes.
