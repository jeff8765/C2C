# Batch CN - "the Mind" (round 8 "Crescendo"): notes

Author `r8-cn`, 2026-11-15. Thread: the study of mind and the machines that think; destiny fed: the Chronicle.
Reviewer: `r8-rev-threads-4`. All XML, texts and TSVs are written by `_work\gen_cn.py` (one table); this file by hand.

## Files and checks

| file | what |
|---|---|
| `Modules\Horizons\Horizons_CN_CIV4BuildingInfos.xml` | 19 buildings: 12 ordinary (2 for space cities), 5 World Wonders, 2 National Wonders (capstone + AI Safety Institute) |
| `XML\GameText\Modules\Horizons\Horizons_CN_CIV4GameText.xml` | 93 texts (4 per technology, 3 per building) |
| `techs_CN.tsv`, `art_CN.tsv` (35 rows), `rehome_CN.tsv` (3), `gp_names_CN.tsv` (12), `hints_CN.json` (2) | as guide 1.4 / 14 |
| `_work\gen_cn.py`, `_work\verify_cn.py` | generator, batch checker |

Last runs (plan of 2026-11-15, Neurology in the Renaissance): `validate_r8.py staging\CN` -> `ERRORS: 0   WARNINGS: 0`;
`verify_cn.py` -> `verify_cn: 19 buildings (NW 2, REG 12, WW 5; 2 for space cities), 9 technologies, 0 problems`;
`names_r8.py --batch CN --mine CN` -> `batch CN: 0 clash(es)`.

## Technologies

The plan moved two of mine while I wrote; the generator reads it, so costs follow by a re-run, and the texts no longer
depend on arrows (DECISIONS_R8 6): no pedia or strategy says what a technology "grew out of" in the tree, and the
strategies no longer name the technology a tech leads to. Each pedia still names its present successors where that is
plain history (Education, Criminology, Psychology, Propaganda, Neural Networks, Media Psychology, Knowledge Management,
Universal Translator, Mind Uploading, Androids); `verify_cn.py` only reports (info) when a later plan changes them.

| technology | era / cost col (plan) | advisor | flavours | effect | unlocks (CN) |
|---|---|---|---|---|---|
| Memory Arts | Classical / 40 | culture | culture 4, science 4 | bGoodyTech:1 | Mnemonist's School |
| Psychiatry | Renaissance / 60 | growth | growth 4, science 4, culture 2 | - | School for the Deaf, York Retreat, Institut National de Jeunes Sourds (+ Insane Asylum if re-homed) |
| Neurology | Renaissance / 57 (moved from Industrial 70) | science | science 6, growth 3 | - | Braille Press, Neurological Clinic, La Salp&#234;tri&#232;re |
| Psychoanalysis | Industrial / 70 | culture | culture 5, science 3, growth 2 | - | Child Guidance Clinic, Berggasse 19 |
| Artificial Intelligence | Atomic / 85 | science | science 7, production 3, gold 2 | - | Expert Systems Office, Shakey the Robot (+ AI Lab if re-homed) |
| Cognitive Science | Atomic / 85 | science | science 6, growth 3 | - | Cognitive Therapy Clinic, Montreal Neurological Institute (capstone) |
| Language Models | Information / 98 | science | science 7, culture 2, gold 2 | - | Model Training Cluster, Crew Companion (space) (+ Natural Language Algorithms if re-homed) |
| Memory Prostheses | Nanotech / 106 | growth | growth 5, science 5 | - | Memory Clinic, Neuroprotection Ward (space) |
| Machine Ethics | Nanotech / 106 | science | science 5, growth 3, gold 2 | - | Algorithm Audit Office, AI Safety Institute |

## What I made

Costs: the mod's table at the technology's cost column (x1 / NW x2 / WW x6), space buildings too (R8-B13), with
`iHurryCostModifier` 10000 and `iConquestProb` 66 for space. Neurology moved to cost column 57, before the Hospital
(Medicine, 67): the Neurological Clinic therefore also stands on round 7's Infirmary, and La Salp&#234;tri&#232;re was
tempered to the earlier column (+5 research, Great Doctor 2).

| name | class | technology | cost | effect (one line) |
|---|---|---|---|---|
| Mnemonist's School | REG | Memory Arts | 280 | +2 research, +1 culture, +5 education; obsolete with Compulsory Education |
| School for the Deaf | REG | Psychiatry | 580 | +1 happiness, +1 research, +1 culture, +8 education (G27) |
| York Retreat | WW | Psychiatry | 3480 | +2 health, +3 culture (doubles), +1 happiness in every city with an Insane Asylum, Great Doctor 2; pop 6 + Insane Asylum or Infirmary (G28) |
| Institut National de Jeunes Sourds | WW | Psychiatry | 3480 | +4 research, +2 culture, every School for the Deaf +1 research +1 culture, +15 education, Great Scientist 2; pop 6 + School for the Deaf (G27) |
| Braille Press | REG | Neurology | 515 | +1 research, +3 culture, +6 education; needs Paper (G27) |
| Neurological Clinic | REG | Neurology | 515 | +2 health, +2 research, -3 gold, Doctor slot, -5 disease; Infirmary, Hospital or Megacomplex |
| La Salp&#234;tri&#232;re | WW | Neurology | 3090 | +5 research, 2 free Doctors, +10 education, Great Doctor 2; pop 8 + Neurological Clinic (G28) |
| Child Guidance Clinic | REG | Psychoanalysis | 870 | +1 happiness, -2 gold, -15 crime, +3 education; needs Courthouse (G28) |
| Berggasse 19 | WW | Psychoanalysis | 5220 | +3 research, +5 culture (doubles), +1 happiness in every city with a Child Guidance Clinic, Great Artist 2; pop 8 + Psychology Lab or Child Guidance Clinic |
| Expert Systems Office | REG | Artificial Intelligence | 1685 | +3 gold, +1 research, +5 percent production; power + Computers |
| Shakey the Robot | WW | Artificial Intelligence | 10110 | +8 research, every Robotics Lab and AI Lab +2 research, +10 education, Great Engineer 2; pop 10, power, Robotics Lab or Expert Systems Office |
| Cognitive Therapy Clinic | REG | Cognitive Science | 1685 | +2 happiness, -4 gold, Doctor slot; Medical Clinic / Hospital / Megacomplex (G28) |
| Montreal Neurological Institute (`BUILDING_HZ_CAPSTONE_MIND`) | NW capstone | Cognitive Science | 3370 | every Neurological Clinic +2 research, every Cognitive Therapy Clinic +1 gold +1 research; +6 research, +2 culture, +15 education, Great Doctor 2; tradition promotion; needs 3 Neurological Clinics + 2 Cognitive Therapy Clinics |
| Model Training Cluster | REG | Language Models | 2985 | +8 research, +10 percent research, -10 gold; power, Computers, AI Lab or AI Core |
| Crew Companion | REG space | Language Models | 2985 | +2 happiness, +3 research (all seven Sol categories) |
| Memory Clinic | REG | Memory Prostheses | 4145 | +2 health, +1 happiness, +4 research, -8 gold, Doctor slot; Neuroimplants + Medical Clinic / Hospital / Megacomplex (G28) |
| Neuroprotection Ward | REG space | Memory Prostheses | 4145 | +2 health, +1 happiness, +2 research, Doctor slot |
| Algorithm Audit Office | REG | Machine Ethics | 4145 | +1 happiness, -3 gold, -20 crime; AI Lab / AI Core / Natural Language Algorithms |
| AI Safety Institute | NW | Machine Ethics | 8290 | +10 research, +25 espionage defence, +1 happiness in every city with an Algorithm Audit Office, +10 education, Great Scientist 2; Algorithm Audit Office in the city |

Quotas (guide 4.1, T = 9): ordinary 12 (one or more per technology), World Wonders 5, National Wonders 2 (the
capstone, and the AI Safety Institute - every nation founds its own, so it is naturally national). Units: none (no
technology of the thread plainly brings a unit the mod lacks). No new specialists, no Preparedness (not a thread of
guide 3). Space: no per-citizen effects (DECISIONS_R8 8).

Envelope: ordinary buildings sized against the live round-7 neighbours of the same cost columns (TU Stoa, Subscription
Library, Kindergarten, Normal School; TM Infirmary, Radiology Clinic, Operating Theatre, Transplant Center, Nanotherapy
Clinic, Radiation Repair Ward) and the live Insane Asylum, Psychology Lab, AI Lab, Natural Language Algorithms; wonders
against TM's Ether Dome, Pasteur Institute, Radium Institute, Groote Schuur and TU's Jixia Academy. Mechanics vary:
happiness for every city with a building (York Retreat, Berggasse 19, AI Safety Institute), commerce on a building class
(Jeunes Sourds, Shakey, capstone), free specialists (Salp&#234;tri&#232;re), crime (Child Guidance, Audit Office),
espionage defence (AI Safety Institute), percent production / research (Expert Systems, Training Cluster).

### Capstone

`BUILDING_HZ_CAPSTONE_MIND` = **Montreal Neurological Institute** ("The Neuro", 1934) on Cognitive Science (6th of 9).
It crowns the thread's arc of memory: Penfield's stimulated recollections and Milner's work with H.M. located memory in
the brain, between the orators' memory palaces and the hippocampal implants. Requires 3 Neurological Clinics and 2
Cognitive Therapy Clinics (neither ever obsoletes), strengthens exactly those, no ObsoleteTech, `bNeverCapture`, the
block `PROMOTION_HZ_TRADITION_MIND` immediately before `MapCategoryTypes` behind `USE_TRADITION = True`.

### Names (DECISIONS_R8 2)

All display names checked with `names_r8.py`. Living bodies named: the Montreal Neurological Institute (a public
university institute since 1934), La Salp&#234;tri&#232;re (public hospital since 1656), the Institut National de
Jeunes Sourds (public since 1791), the York Retreat (a Quaker charity since 1796; "York Retreat" is the historians' name
of the 1796 foundation) - public or charitable bodies of long standing, no companies, no private schools. "AI Safety
Institute" is the generic name of the national public bodies (UK 2023, US, Japan, Canada, Korea), not one
organisation's brand. Accented letters are numeric entities in the game texts (Salp&#234;tri&#232;re, Bic&#234;tre,
Abb&#233; de l'&#201;p&#233;e, M&#233;ni&#232;re, Ha&#252;y, Ram&#243;n y Cajal, Andr&#233; Breton,
Piti&#233;-Salp&#234;tri&#232;re); the art table keeps plain ASCII for the painters.

### Themes G27 / G28 and ownership

* G27 (disability, sign and touch): School for the Deaf and the Paris institute on Psychiatry (the Enlightenment that
  reformed the asylums also opened the first free school for the deaf, c. 1760; the texts say plainly that deafness is
  not an illness), Braille Press on Neurology (the senses, reading by touch). Not used: Paralympic Games (sport, CA),
  Guide Dog School (dogs, CZ), Prosthetics Workshop (the live Medical Prosthetics Lab).
* G28 (medicine of the mind): York Retreat, La Salp&#234;tri&#232;re, Child Guidance Clinic, Cognitive Therapy Clinic,
  Memory Clinic; the live Insane Asylum is proposed for Psychiatry. Asylum texts speak of patients and reform, quote a
  reformer (Dix) for the people confined, and credit Pussin beside Pinel.
* Left to their owners: game-playing machines and the AlphaGo Match (CA), translation bureaus and dictionaries (CT),
  deep-time archives (CT / DK), bioethics bodies and Asilomar 1975 (CP), existential-risk institutes (CU), alignment
  research and "Alignment" names (DF), kindergartens and pedagogy (round 7 TU).
* Stories of this thread (batch ZG) keep their anecdotes (DECISIONS_R8 5); my texts no longer tell them: Simonides and
  the fallen hall (Memory Arts now only credits the method to him), Hannah Mills (York Retreat opens with Tuke), the
  talking cure of Breuer's patient (Psychoanalysis cites Studies on Hysteria only), ELIZA's confidants (AI keeps a bare
  mention of ELIZA), the 2016 translation switch (Language Models says "from 2016 the large translation services moved
  to neural networks"), the 2018 implant trial (one clause only). `verify_cn.py` flags these anecdotes if they return.

## Re-homes (`rehome_CN.tsv`) - judged by hand (DECISIONS_R8 1)

`tools\rehome_check.py` answers "cannot be answered" for every round-8 technology. The verdicts are a manual check:
every reference to the building in the live XML (core, modules, installed pack) and the staged batches (comments
blanked), the frozen cost columns of `content\r7\cost_columns.tsv`, the bonuses' `TechCityTrade`, and `Assets\Python`
(none of the three is named there). None moves a building centuries before its subject.

| building | old -> new | manual verdict |
|---|---|---|
| Insane Asylum | Psychology (69) -> Psychiatry (60) | SAFE-EARLIER: Furniture (Carpentry 12) and Bricks (Masonry) / Cement met earlier; the only dependant, the Psychology Lab (OR prerequisite), gains; trait bonuses only; obsolescence and replacement unchanged. Its live iCost 830 stays. |
| Artificial Intelligence Lab | Neural Networks (91) -> Artificial Intelligence (85) | SAFE-EARLIER: still needs a Computer Network in the city (82) and power; the only dependant, the live AlphaGo Match (CA proposes Game-Playing Machines, 90), gains. |
| Natural Language Algorithms | Ubiquitous Computing (100) -> Language Models (98) | SAFE-SAME: its AND technology Thought Scanning (100) and Intuitive Algorithms (95) keep it at 100; the building appears under its true subject. |

Not proposed: Neuroscience Center (a modern centre; moving it to 17th-19th century neurology would be centuries too
early), Speech Recognition Software (not language models), Memory Transfer Station (transfers memories between people,
not a prosthesis), School of Rhetoric (Oratory's subject), Psychology Lab (Psychology's own laboratory).

## Quotations

| technology | quotation | source |
|---|---|---|
| Memory Arts | "Now let me turn to the treasure-house of the ideas supplied by Invention, to the guardian of all the parts of rhetoric, the Memory." - Rhetorica ad Herennium | III.xvi.28, trans. H. Caplan, Loeb 403 (1954); checked on laits.utexas.edu/memoria/Ad_Herennium_Passages.html |
| Psychiatry | "I proceed, Gentlemen, briefly to call your attention to the present state of Insane Persons confined within this Commonwealth... Chained, naked, beaten with rods, and lashed into obedience." - Dorothea Dix | Memorial to the Legislature of Massachusetts (1843), p. 2, as quoted in Wikipedia "Dorothea Dix" (fn. 17); the ellipsis replaces the list of places ("in cages, stalls, pens!" there) |
| Neurology | "Swiftly the head mass becomes an enchanted loom where millions of flashing shuttles weave a dissolving pattern, always a meaningful pattern though never an abiding one." - Charles Sherrington | Man on His Nature (1940), ch. 7, pp. 224-225; checked on Wikiquote |
| Psychoanalysis | "The interpretation of dreams is the royal road to a knowledge of the unconscious activities of the mind." - Sigmund Freud | The Interpretation of Dreams (1900), ch. VII, Strachey (Standard Edition); checked on Wikiquote |
| Artificial Intelligence | "...every aspect of learning or any other feature of intelligence can in principle be so precisely described that a machine can be made to simulate it." - McCarthy, Minsky, Rochester and Shannon | Dartmouth proposal (31 August 1955); checked on Wikipedia "Dartmouth workshop" |
| Cognitive Science | "My problem is that I have been persecuted by an integer. For seven years this number has followed me around..." - George A. Miller | Psychological Review 63 (1956), 81-97, first sentences; checked on psychclassics.yorku.ca/Miller/ |
| Language Models | "You shall know a word by the company it keeps." - J. R. Firth | Studies in Linguistic Analysis (1957), p. 11; checked on Wikipedia "John Rupert Firth" |
| Memory Prostheses | "A cortical neural prosthesis for restoring and enhancing memory." - Theodore Berger and others, 2011 | title of the founding paper, Journal of Neural Engineering 8 (2011) 046017; checked in Wikipedia "Hippocampal prosthesis". It replaces a Vannevar Bush memex quotation whose opening words I could not verify at a fetched source (DECISIONS_R8 4). |
| Machine Ethics | "...for the good of all, AI should be designed, developed, deployed, and used, in a manner that is safe, in such a way as to be human-centric, trustworthy and responsible." - The Bletchley Declaration | 1 November 2023, gov.uk policy paper; checked there |

Wiener's 1960 sentence is not used as a quotation (DF's Value Alignment draws on it).

## Sources of the facts (fetched 2026-11-15; Wikipedia unless named)

* Memory Arts / Mnemonist's School: "Art of memory" (Simonides via Cicero; the Dialexis c. 400 BC; Ad Herennium; Quintilian
  on Metrodorus' 360 places; Aquinas and prudence; Ricci's Treatise on Mnemonics for examinations; Erasmus' criticism),
  "Method of loci", the UT Austin Ad Herennium pages. Ricci's 1596 is from the plan note and Spence (1984).
* Psychiatry: "History of psychiatric institutions" (Ibn Tulun 872, Bethlem, Pussin 1797, York Retreat 1796, County Asylums
  Act 1808), "Vincenzo Chiarugi", "Jean-Baptiste Pussin", "Johann Christian Reil" (1808), "Dorothea Dix".
* Deaf and blind: "Institut National de Jeunes Sourds de Paris", "Charles-Michel de l'Epee", "American School for the
  Deaf", "Second International Congress on Education of the Deaf", "William Stokoe", "Louis Braille", "American Printing
  House for the Blind".
* Neurology: "Thomas Willis" (Cerebri anatome 1664, Wren, circle of Willis, coined neurology, Royal Society), "Paul
  Broca", "Neuron doctrine", "Jean-Martin Charcot", "National Hospital for Neurology and Neurosurgery", "Pitie-Salpetriere
  Hospital".
* Psychoanalysis / Berggasse 19 / child guidance: "International Psychoanalytical Association", "Vienna Psychoanalytic
  Society", "Edward Bernays", "Surrealist Manifesto", "Sigmund Freud Museum (Vienna)" and the German article, "Institute
  for Juvenile Research", "Child guidance", Wikiquote "Sigmund Freud".
* Cognitive science / therapy: G. A. Miller, "The cognitive revolution: a historical perspective", Trends in Cognitive
  Sciences 7 (2003) 141-144 (read in full); "Cognitive revolution"; "Aaron T. Beck".
* AI: "Dartmouth workshop", "Logic Theorist", "ELIZA", "Expert system", "Xcon", "Shakey the robot", "A* search algorithm".
* Language models and space: "John Rupert Firth", "Markov chain", "Transformer (deep learning architecture)",
  "Environmental impact of artificial intelligence" (IEA 415 TWh in 2024), "Cimon (robot)", "Effect of spaceflight on the
  human body" (Cherry 2012, Parihar 2016, Roberts 2017).
* Memory prostheses: "Hippocampal prosthesis", "Henry Molaison", "Brenda Milner", "Wilder Penfield", "Montreal
  Neurological Institute and Hospital", DARPA's Restoring Active Memory page, "Memory clinic".
* Machine ethics: gov.uk Bletchley Declaration, "AI Safety Institute", "Algorithmic bias".

## Doubts

1. Common knowledge not on a fetched page: Tuke as a tea merchant and Samuel as his grandson; the oriental rug and the
   ancient figures in Freud's practice; Freud's book appearing in November 1899; the M'Naghten rules (1843); the 2016
   date of the risk-score investigation; Ricci's 1596.
2. Living public scientists are named in pedias (Chomsky, Milner, Berger, Wallach, Allen); none private. The great-people
   list holds only the dead.
3. The capstone's promotion comes from batch NT (`PROMOTION_HZ_TRADITION_MIND`).

## For the coordinator

* DF's crisis "a machine mind that will not be switched off" could ask for the AI Safety Institute or the Algorithm Audit
  Office.
