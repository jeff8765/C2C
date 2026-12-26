# Batch RX - "the Helix" (round 11 "Grandeur"): heredity and biotechnology

Author `r11-rx`, 2026-11-28. Generator `_work\gen_rx.py` (ONE table), checker `_work\verify_rx.py`.
Status of the plan: PROVISIONAL (see "Plan status").

**Review 2026-11-28 (r11-rev-t5): read `_work/review_RX.md` first - it supersedes the plan status, numbers, unit and re-home sections below (the Seed Collecting Expedition and the CRISPR Toolkit re-home are withdrawn; the Perchlorate Bioremediation Plant is Mars-only).**

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RX; T = 7):

| tech | era (draft) | content |
|---|---|---|
| TECH_HZ_CELL_THEORY Cell Theory | Industrial | Histology Laboratory; WW Virchow's Pathological Museum |
| TECH_HZ_NATURAL_SELECTION Natural Selection | Industrial | Hall of Evolution; WW Down House |
| TECH_HZ_MENDELIAN_INHERITANCE Mendelian Inheritance | Industrial | Plant Breeding Station; WW Mendel's Garden; capstone NW John Innes Horticultural Institution (BUILDING_HZ_CAPSTONE_HELIX); unit Seed Collecting Expedition |
| TECH_HZ_DNA_SEQUENCING DNA Sequencing | Atomic | Sequencing Centre; WW The Sanger Centre |
| TECH_HZ_GENOME_EDITING Genome Editing | Information | Gene Therapy Clinic; re-home proposal CRISPR Toolkit (HN) |
| TECH_HZ_GENE_DRIVES Gene Drives | Nanotech | Containment Insectary |
| TECH_HZ_EXTREMOPHILE_ENGINEERING Extremophile Engineering | Transhuman | space: Regolith Bioreactor, Perchlorate Bioremediation Plant |

Counts: 8 ordinary buildings (6 Earth + 2 orbital), 4 World Wonders, 1 capstone National Wonder, 1 unit,
1 re-home proposal. Quotas (ROUND11_GUIDE 4.1, T = 7): T+1 = 8 ordinary (>= 2 space, on the last technology),
round(7/2) = 4 WW (one per technology at most), 1 capstone; units: the coordinator asked RX for 1 or 2 "only if
honest" - one is written (section 3 says why not two).

One-line effects (the generator's summary table is authoritative):
- Histology Laboratory: research, health, less disease, education.
- Virchow's Pathological Museum (WW): health, research, culture, Great Doctor points, much less disease, tourism; needs a Histology Laboratory.
- Hall of Evolution: culture, research, education, tourism.
- Down House (WW): research, culture, happiness, Great Scientist points, education, tourism; needs a Hall of Evolution.
- Plant Breeding Station: food, research.
- Mendel's Garden (WW): food, research, culture, Great Scientist points, education; needs a Plant Breeding Station.
- John Innes Horticultural Institution (capstone NW): research, Great Scientist points, education; strengthens every Histology Laboratory, Hall of Evolution and Plant Breeding Station; needs 2 Histology Laboratories and 2 Plant Breeding Stations; Tradition of the Helix.
- Sequencing Centre: research, health, less disease; needs power.
- The Sanger Centre (WW): research, a research percent, health, Great Scientist points, education; needs a Sequencing Centre and power.
- Gene Therapy Clinic: health, research, less disease; needs power.
- Containment Insectary: health, research, much less disease.
- Regolith Bioreactor (orbital): health, production, research, less air pollution.
- Perchlorate Bioremediation Plant (orbital): health, production, gold, research; needs a Regolith Bioreactor.
- Unit Seed Collecting Expedition: recon party (clone of the Survey Party), upgrades to Motorcycle / Long-Range Patrol.

## Plan status

2026-11-28: `TECH_PLAN_R11.tsv` holds round-11 rows of other threads but none of RX; `weave\plan_by_thread_r11.tsv`
does not exist; `TECH_PLAN_R11.final` does not exist. The architect's work file `weave\_place_last.txt` lists all
seven RX technologies as "no cell" yet. Every price is therefore PROVISIONAL: `gen_rx.py` prints
`PROVISIONAL: <type>` for all seven and uses the middle cost_col of the draft era's live technologies (Industrial 66,
Atomic 78, Information 91, Nanotech 104, Transhuman 115). Re-run `python _work\gen_rx.py` once the plan has RX rows
(it reads `TECH_PLAN_R11.tsv`, else `weave\plan_by_thread_r11.tsv`): prices, the technologies' "leads to" sentences
and the verifier's unit window follow automatically. If the final plan DROPS a technology, the generator warns;
move its buildings to the thread neighbour (change `tech=`) and delete its `TECHS[...]` entry (the generator stops
with "techs not matching the draft musts" until the draft and the table agree). No RX spare (Plant Hybridization,
Virology, Population Genetics) is placed; if one is, the generator warns and it needs texts and one building.

## 2. Decisions and numbers

- **Distinct from the live Genetics technology** (the scout's doubt): Mendelian Inheritance is the classical science
  (Mendel, rediscovery, Bateson, Morgan) and its content is breeding and the garden; Genetics' pedia stays genetic
  engineering. Nothing of RX touches Genetics or its Human Genome Project (core project on Genetics; projects never
  re-home).
- **Neighbours searched before every name** (names_r11 and the registry). Taken subjects avoided: Zoological Station
  (CZ, Naples), Biomining Laboratory and Extremophile Research Station (BL: BioRock, tardigrades, Tanpopo),
  Cosmic-Ray Genomics Laboratory (BL: Dsup), Pioneer Strain Library (CG: Chroococcidiopsis, lichens), Microgravity
  Bioreactor Module (RS), Vavilov Institute and Field Genebank (CG), Pasteur Institute and Isolation Hospital (TM),
  Rothamsted, IRRI, High-Yield Seed Farm (TF), Voyage of the Beagle, Linnean Society, Seed Bank, Ancient DNA
  Laboratory (TB), CRISPR Toolkit (HN), Livestock Genomics (RH, round 11). Not used: the Natural History Museum in
  London (better a region wonder) and the Broad Institute (a living organisation named after living donors).
- **No obsolescence** on any RX building: laboratories, museums and clinics stay useful, so no XR fold is needed.
- **Gates**: each World Wonder needs its thread building in the city (PrereqInCityBuildings, construction-only) and
  population 8-10; the genome buildings need power (bPrereqPower, as live laboratories).
- **Tags** all live-used in buildings: `iHealth`, `iHappiness`, `CommerceChanges`, `YieldChanges`,
  `CommerceModifiers`, `SpecialistCounts` (SPECIALIST_DOCTOR / SPECIALIST_SCIENTIST), `GreatPeopleUnitType`
  (UNIT_DOCTOR for Virchow's museum, UNIT_SCIENTIST), `PropertyManipulators` with PROPERTY_DISEASE (-10 to -30, TM uses
  -5 to -50), EDUCATION, TOURISM, AIR_POLLUTION, WATER_POLLUTION.
- **World Wonders** pass the core era median per 1,000 hammers (verify_rx.py prints the table) at the provisional
  costs: Virchow's Pathological Museum 9.3, Down House 8.1, Mendel's Garden 6.8 (Industrial 5.63), the Sanger Centre
  6.6 (Atomic 5.24). A different plan cost changes the ratio; re-run the verifier.
- **Capstone** John Innes Horticultural Institution (`BUILDING_HZ_CAPSTONE_HELIX`) on Mendelian Inheritance (third of
  seven; the thread's heart, and the institution was the first home of the new science): needs 2 Histology
  Laboratories and 2 Plant Breeding Stations (neither ever obsoletes; counts scale with map size), strengthens them
  and every Hall of Evolution (`GlobalBuildingExtraCommerces`, at most 3 per copy), value 62 against the capstone
  target 12.5. `FreePromoTypes PROMOTION_HZ_TRADITION_HELIX` is switched on automatically by `tradition_known()`:
  batch NA is staged and holds it (`staging\NA\Modules\Horizons\Horizons_NA_CIV4PromotionInfos.xml`).
- **Technology effects**: none (all seven empty). Flavours SCIENCE 6-7 with GROWTH 2-4 (CULTURE / PRODUCTION on
  two); advisors Science, or Growth for the breeding and mosquito technologies.

### Space buildings (ROUND9_GUIDE 5 by hand; the validator does not check round-11 space caps)

Both on Extremophile Engineering (Transhuman, the thread's last technology); map categories exactly CISLUNAR +
SOLAR_SYSTEM; ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | cap (Transhuman ordinary) | used |
|---|---|---|
| Regolith Bioreactor | flat commerce <= 60 / production <= 15 / happy+health <= 5 / slots <= 2 / one percent modifier <= 3 / no food / no per-citizen | commerce 12 (research), production 6, health 3, slots 0, no percent modifier, no food; air pollution -20 |
| Perchlorate Bioremediation Plant | same | commerce 18 (10 gold, 8 research), production 5, health 2, slots 0, no percent modifier, no food; water pollution -15 |

No food on either (the cyanobacteria feed other microbes and workshops, not people: round 9's food rule). Property
sources inside the live range (10-35). Neither repeats BL / CG / RS / IG content (checked above).

## 3. Units (PRIMER 4.4; ENGINE_FACTS_R8_UNITS 3 and 11.1)

One unit. The coordinator asked for "1 or 2 only if honest"; the thread's technologies produced field science, not
armies. The one honest unit is the plant-collecting expedition of the new genetics (Vavilov's expeditions were
planned from his genetic theory of centres of origin). Refused: an Epidemic Response Team exists (UA, Bioinformatics)
and a Mobile Sequencing Lab would repeat it; a Field Ecologist or a space Bioprospector would be invented roles with no
live line to join.

| unit | clone | tech | edits (justified) | upgrades to | from |
|---|---|---|---|---|---|
| Seed Collecting Expedition | UNIT_HZ_SURVEY_PARTY (UA; recon, x65, 400, str 12) | Mendelian Inheritance | iCost 560, iCombat 14 (between Polar Party 450 / 13 and Motorcycle 630 / 18; RL's Epigraphic Expedition 650 / 14 is the same step); ObsoleteTech none (as the clone) | UNIT_MOTORCYCLE (x79), UNIT_HZ_LONG_RANGE_PATROL (x90) | none (no merge edge) |

Art donor ART_DEF_UNIT_HZ_SURVEY_PARTY (the clone's own define; new Type and button). `_work\diff_RX.txt` lists every
differing tag (texts, PrereqTech, UnitUpgrades, iCost, iCombat, the art define).

**Upgrade hiding** (CvCity.cpp 2301): hidden only while BOTH targets are trainable, i.e. from live column 90.
Mendelian Inheritance's draft window is live 68-92 (after Selective Breeding / Botany, before Green Revolution 93 and
Molecular Biology 96); an Industrial placement (live 70-84) leaves the unit open for at least six columns. **Open:**
if the plan puts Mendelian Inheritance at live 86 or later, the reviewer replaces the targets by
[UNIT_HZ_LONG_RANGE_PATROL, UNIT_UNMANNED_TRIKE] (x119; one line in `UNIT_SPEC`) or drops the unit (verify_rx.py WARNs
about it). No merge edge, so nothing live can be hidden by RX; its targets are the same two live targets RL's
Epigraphic Expedition uses. Gate check (DECISIONS_R11 7.4): the clone has no resource or building gate; the
Motorcycle needs tires and fuel, the Long-Range Patrol automobiles and fuel - a city without them keeps the
expedition trainable, the intended fallback. The unit is not in `UNITS_PLAN_R11.tsv` (checked).

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RX.md`)

Technologies:
- TECH_HZ_CELL_THEORY: Hooke, Micrographia (1665); Schleiden 1838 and Schwann 1839 (Britannica "cell theory");
  Remak and Virchow, cell division, "omnis cellula e cellula" (Virchow 1855, Archiv 8; earlier Raspail 1825); Die
  Cellularpathologie (1858) (Wikipedia "Rudolf Virchow"). Quote: Virchow 1855.
- TECH_HZ_NATURAL_SELECTION: Darwin home 2 October 1836, Malthus read 1838; Wallace's letter from the Malay
  Archipelago 1858; Linnean Society reading 1 July 1858; Origin 24 November 1859; Oxford debate 30 June 1860 (Darwin
  Correspondence Project; Britannica "Charles Darwin"). Quote: Origin, last paragraph (1859).
- TECH_HZ_MENDELIAN_INHERITANCE: pea experiments 1856-1863, paper read 1865, printed 1866 (Wikipedia "Gregor
  Mendel"); rediscovery 1900 by de Vries, Correns, Tschermak; Bateson's word "genetics" 1905 (letter kept by the John
  Innes Centre, Wikipedia "John Innes Centre"); Morgan's fly room at Columbia (1910-1915). Quote: Mendel 1866, Bateson
  translation (mendelweb.org text, checked word for word).
- TECH_HZ_DNA_SEQUENCING: Sanger's insulin Nobel 1958; chain termination 1977 (Sanger, Nicklen, Coulson, PNAS);
  Maxam and Gilbert 1977 (PNAS); phi X 174 genome 1977 (Nature); Human Genome Project 1990 to April 2003; massively
  parallel sequencing from 2005; the thousand-dollar genome about 2014-2015 (NHGRI cost data). Quote: Sanger,
  "Sequences, Sequences, and Sequences", Annu. Rev. Biochem. 57 (1988) 1-29, opening (the article is cited in
  Wikipedia "Wellcome Sanger Institute"; the wording is found by Europe PMC in three papers that quote it, among them
  "Fred Sanger: a memorial tribute", 2014).
- TECH_HZ_GENOME_EDITING: zinc-finger nucleases 1996 (Kim, Cha, Chandrasegaran, PNAS); TALENs 2010; CRISPR-Cas9 2012
  (Jinek et al., Science); Nobel Prize in Chemistry 2020; base editing 2016, prime editing 2019 (Komor et al.,
  Anzalone et al., Nature); first CRISPR medicine approved by the UK MHRA on 15-16 November 2023 for sickle-cell
  disease and beta thalassaemia (Wikipedia "Exagamglogene autotemcel", MHRA product document of 15 November 2023);
  the 2018 embryo editing in China condemned, the researcher sentenced in 2019 (unnamed in the text). Quote: Nobel
  citation 2020 (nobelprize.org).
- TECH_HZ_GENE_DRIVES: Burt, "Site-specific selfish genes as tools for the control and genetic engineering of natural
  populations", Proc. R. Soc. B 270 (May 2003) (Wikipedia "Gene drive"); 2015 drives: Gantz and Bier (UC San Diego,
  Drosophila, Science), Gantz et al. (A. stephensi, PNAS), Hammond et al. (Imperial College London, A. gambiae, Nature
  Biotechnology, online December 2015); Kyrou et al., Nat. Biotechnol. 2018 (PubMed 30247490: 100 percent prevalence
  within 7-11 generations, total collapse); WHO Guidance framework for testing genetically modified mosquitoes,
  second edition (2021). Quote: Convention on Biological Diversity Art. 8(h) (cbd.int PDF, checked word for word).
- TECH_HZ_EXTREMOPHILE_ENGINEERING: Deinococcus radiodurans 1956, Anderson, Oregon, canned food sterilised by gamma
  rays; 5,000 Gy against about 5 Gy that can kill a human (Wikipedia "Deinococcus radiodurans"); tardigrades on
  Foton-M3, September 2007, ten days (Joensson et al., Current Biology 2008); Verseux et al., "Sustainable life
  support on Mars - the potential roles of cyanobacteria", Int. J. Astrobiology 15 (online 2015, print 2016;
  Crossref); Verseux et al. 2021, Front. Microbiol. (PubMed 33664714: ZARM Bremen, 100 hPa N2/CO2, Anabaena sp.,
  MGS-1 regolith analogue). Quote: Outer Space Treaty Art. IX, first sentence, excerpt (unoosa.org text, checked;
  "the moon" in lower case as there).

Buildings and wonders:
- BUILDING_HZ_HISTOLOGY_LABORATORY: microtome, formalin, aniline dyes, haematoxylin and eosin; Golgi's black reaction
  1873 (Britannica "Camillo Golgi").
- BUILDING_HZ_VIRCHOW_PATHOLOGICAL_MUSEUM: opened 27 June 1899 (Virchow, "Die Eroeffnung des Pathologischen Museums
  ... am 27. Juni 1899", Berlin 1899); 23,066 preparations on five floors; open to lay visitors until 1914; about
  1,800 specimens survived the Second World War; Berliner Medizinhistorisches Museum der Charite opened 1998
  (de.wikipedia "Berliner Medizinhistorisches Museum", citing bmm-charite.de "Geschichte des Museums").
- BUILDING_HZ_HALL_OF_EVOLUTION: Huxley's visit to Marsh at Yale 1876 and the horse series, Marsh's drawing (Wikipedia
  "Othniel Charles Marsh", citing Grinnell 1910); Boehm's statue of Darwin, 1885 (Wikipedia "Joseph Edgar Boehm");
  Owen as the museum's promoter and Darwin's critic (Wikipedia "Natural History Museum, London").
- BUILDING_HZ_DOWN_HOUSE: Emma moved in 14 September, Charles 17 September 1842; Darwin died there 19 April 1882;
  opened as a museum 7 June 1929 (Wikipedia "Down House", citing the Darwin Correspondence Project).
- BUILDING_HZ_PLANT_BREEDING_STATION: Svaloev institute established 1886 (Wikipedia "Herman Nilsson-Ehle"); Biffen,
  Little Joss 1910, first director of the Plant Breeding Institute (Wikipedia "Rowland Biffen"); hybrid maize in the
  corn belt in the 1930s (Britannica "corn").
- BUILDING_HZ_MENDELS_GARDEN: entered St Thomas's Abbey 1843; Napp sponsored his Vienna studies (1851); some 28,000
  plants 1856-1863; abbot 1868; died 6 January 1884; the Mendel Museum (Wikipedia "Gregor Mendel", mendelmuseum.cz
  cited there).
- BUILDING_HZ_CAPSTONE_HELIX (John Innes Horticultural Institution): founded 1910 at Merton Park, Surrey, with funds of
  the merchant John Innes; Bateson first director 1910; John Innes compost developed in the 1930s; moved to
  Bayfordbury 1945 and to Norwich 1967 (Wikipedia "John Innes Centre"); Vavilov's stay with Bateson 1913-1914
  (Wikipedia "Nikolai Vavilov").
- BUILDING_HZ_SEQUENCING_CENTRE: general description of genome centres (no dated claim beyond the 1990s).
- BUILDING_HZ_SANGER_CENTRE: established 1992, staff into Hinxton Hall 1993, Wellcome Trust and MRC, founding
  director John Sulston, Sanger's "had better be good", largest single contribution to the human genome (Wikipedia
  "Wellcome Sanger Institute", citing the Sulston interview in the CSHL archive); C. elegans genome 1998 (Science
  282); Bermuda principles 1996 (24-hour release).
- BUILDING_HZ_GENE_THERAPY_CLINIC: first trial 14 September 1990, Ashanthi DeSilva, ADA-SCID, aged four (unnamed in
  the text); Jesse Gelsinger 1999 (unnamed); leukaemias in the French X-SCID trial (Wikipedia "Gene therapy").
- BUILDING_HZ_CONTAINMENT_INSECTARY: Hammond et al., "Gene-drive suppression of mosquito populations in large cages as
  a bridge between lab and field", Nat. Commun. 2021 (PubMed 34321476: Polo d'Innovazione di Genomica, Genetica e
  Biologia, Terni, Italy); containment practice (Benedict et al., guidance for contained use of arthropod vectors).
- BUILDING_HZ_REGOLITH_BIOREACTOR: Verseux et al. 2016 and 2021 (above).
- BUILDING_HZ_PERCHLORATE_BIOREMEDIATION_PLANT: Phoenix 2008, about 0.4-0.6 percent perchlorate (Hecht et al.,
  Science 2009; Wikipedia "Phoenix (spacecraft)"); Davila, Willson, Coates et al., "Perchlorate on Mars: a chemical
  hazard and a resource for humans", Int. J. Astrobiology 12 (2013) (Crossref).

Units:
- UNIT_HZ_SEED_COLLECTING_EXPEDITION: first expedition 1916 to Iran; 115 expeditions to 64 countries (Science History
  Institute, "The tragedy of the world's first seed bank"); centres of origin scheme 1924 / 1926; arrested in Ukraine
  in August 1940 while collecting, died in prison 26 January 1943 (Wikipedia "Nikolai Vavilov"); the staff who starved
  in the siege without eating the collection (Science History Institute, same article).

Great people (gp_names_RX.tsv): dates from Britannica / Wikipedia biographies; none in `names_existing_r11.tsv` or in
another staged gp file (searched: Schleiden, Schwann, Virchow, Mendel, Bateson, Stevens, Morgan, de Vries, McClintock,
Sanger; present already and therefore NOT used: Charles Darwin, Alfred Russel Wallace, Ernst Haeckel, Rosalind
Franklin, Nikolai Vavilov).

## 5. Re-home (rehome_RX.tsv)

BUILDING_HZ_CRISPR_TOOLKIT (HN World Wonder on Gene Manipulation, live 106) -> Genome Editing: its pedia IS CRISPR-Cas9
(2012). `rehome_check.py` cannot judge a round-11 technology; against TECH_BIOINFORMATICS (Genome Editing's
also-technology): SAFE-LATER, nothing stranded. Not proposed: the Pioneer Strain Library (CG) to Extremophile
Engineering (a round-8 pack Type on Ecopoiesis, which the check cannot see, and Ecopoiesis is an honest home too);
the Human Genome Project (projects never re-home); the Epidemic Response Team (unit lines).

## 6. Doubts

- All prices provisional (no plan rows for RX).
- The Seed Collecting Expedition is one more Industrial recon party (Survey Party UA, Polar Party, RL's Epigraphic
  Expedition, RZ's two expeditions): honest but not new in play. The reviewer may drop it; nothing depends on it.
- Three World Wonders sit on the three Industrial technologies; if the plan spreads them over two eras the values
  change (re-run the verifier).
- Sanger's quotation was checked against secondary quotations (Europe PMC hits), not the 1988 printing.
- The first CRISPR drives appeared online in 2015 and in print partly in 2016; the text says 2015.

## 7. For other batches

- Projects (JB): the Human Genome Project exists (core, Genetics), the Earth BioGenome Project too (FW): nothing.
- Stories (EA-EC): the Oxford evolution debate of 30 June 1860; the rediscovery of Mendel in 1900 (three men in one
  spring); the Leningrad seed guardians of 1941-1942.
- Civics (ID): a "Bioethics Council" civic at Genome Editing (the scout's idea); a "Seed Improvement Boards"
  agriculture civic at Mendelian Inheritance.
- Resources (WM): "Hybrid Seed" as a manufactured resource at Mendelian Inheritance (scout).

## 8. Review sources (2026-11-28)

- Helper reports `content/r11/research/factfetch/fetch_005_a23d99b005.md`, `fetch_006_a00e8b539c.md`,
  `fetch_008_a23d99b005.md`; pages fetched by the reviewer: mendelweb.org (Bateson's translation, section 2), PNAS
  2014 memorial tribute to Sanger (PMC3903207, prints the 1988 quotation), PubMed 30247490 (Kyrou 2018) and 34321476
  (Hammond 2021, Terni), PubMed 33664714 (Verseux 2021), Crossref abstract of Davila et al. 2013, Wikisource Outer
  Space Treaty of 1967 (Art. IX), nobelprize.org 2020 chemistry summary, en.wikipedia C. elegans / Bermuda Principles /
  Tardigrade / Herman Nilsson-Ehle / Robert Remak / Gene therapy / Exagamglogene autotemcel, de.wikipedia Berliner
  Medizinhistorisches Museum. Details in `_work/review_RX.md`.
