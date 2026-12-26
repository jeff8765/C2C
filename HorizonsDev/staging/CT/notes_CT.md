# Batch CT - round 8 "Crescendo", thread "the Tale" (literature and the written story)

Author: `r8-ct`, 2026-11-15. Generator `_work\gen_ct.py` (one table; model: round 7's TK), checker `_work\verify_ct.py`.
Everything in `Modules\`, `XML\`, `techs_CT.tsv`, `art_CT.tsv`, `rehome_CT.tsv`, `gp_names_CT.tsv`, `hints_CT.json` is
generated - edit the generator and re-run.

Last runs:
* `python content\r8\tools_wip\validate_r8.py staging\CT` -> `ERRORS: 0   WARNINGS: 0`
* `python staging\CT\_work\verify_ct.py` -> `verify_ct: 16 buildings (NW 2, REG 10, WW 4), 7 technologies, 2 space buildings, Envoy slots 2, 0 problems`
* `python content\r8\research\coordinator\names_r8.py --batch CT` -> `batch CT: 0 clash(es)`

## What I made

Technologies (plan rows; the architect later moved Epic Poetry under Monarchy instead of Linguistics / Writing -
its pedia now names Monarchy): Epic Poetry (Anc, col 31), Historiography (Cla, 37), Translation Movement (Med,
49), The Novel (Ren, 54), Folklore Studies (Ren, 60), Science Fiction (Ind, 70), Deep-Time Archives (Nano, 109). Direct
effects (2 of 7, whitelist): Epic Poetry `bGoodyTech:1`; Translation Movement `iGlobalForeignTradeModifier:5`.

| building | class | technology | cost | effect |
|---|---|---|---|---|
| Rhapsodes' Hall | REG | Epic Poetry | 200 | +1 happy, +2 culture, +2 education; never obsolete |
| Annals Office | REG | Historiography | 252 | +1 research, +2 culture, +4 education; needs Library or School of Scribes; never obsolete |
| Office of the Grand Historian | WW | Historiography | 1512 | +2 research, +4 culture (doubles), +1 happy in every city with an Annals Office (BuildingHappinessChanges), Great Statesman 2; pop 5 + Annals Office |
| House of Interpreters | REG | Translation Movement | 380 | +2 research, +10 percent foreign trade routes, 1 Envoy slot, +3 education |
| Toledo School of Translators | WW | Translation Movement | 2280 | +10 percent research, +3 culture (doubles), 1 Envoy slot, +10 education, Great Scientist 2; pop 6 + House of Interpreters |
| Circulating Library | REG | The Novel | 455 | +1 happy, +1 gold, +2 culture, +5 education; Books + Library |
| Gazette Office | REG | The Novel | 455 | +2 gold, +1 culture, +2 espionage; Paper |
| Don Quixote | WW | The Novel | 2730 | +5 culture (doubles), +2 happy, every Book Store +1 gold +1 culture, Great Artist 2; pop 6 + Circulating Library or Book Store |
| Academie francaise (`BUILDING_HZ_CAPSTONE_TALE`) | NW capstone | The Novel | 910 | every Annals Office +1 research +1 culture, every Circulating Library +1 gold +1 culture; +4 culture, +10 education, Great Artist 2; tradition promotion; needs 3 Annals Offices + 2 Circulating Libraries |
| Folk Tale Archive | REG | Folklore Studies | 580 | +1 research, +3 culture, +3 education, +2 tourism |
| Finnish Literature Society | NW | Folklore Studies | 1160 | +3 culture (doubles), every Folk Tale Archive +2 culture, +6 education, Great Artist 1; Folk Tale Archive in city |
| Pulp Magazine Press | REG | Science Fiction | 870 | +1 happy, +1 gold, +2 research, +1 culture, +3 education; Paper |
| Villa Diodati | WW | Science Fiction | 5220 | +3 research, +5 culture (doubles), every Pulp Magazine Press +1 research, Great Artist 2; pop 8, fresh water, Pulp Magazine Press or Circulating Library |
| Glass Memory Vault | REG | Deep-Time Archives | 4655 | +8 research, +12 culture, +6 education; needs power (Earth) |
| Orbital Memory Vault | REG (space) | Deep-Time Archives | 4655 | CISLUNAR + SOLAR_SYSTEM: +0.10 research and +0.20 culture per citizen (CommercePerPopChanges 10/20), +6 education; hurry 10000 |
| Lunar Archive | REG (space) | Deep-Time Archives | 4655 | LUNAR: +10 research, +15 culture, +6 education, +3 tourism; hurry 10000 |

Counts: 10 ordinary (quota round(1.3 x 7) = 9; one more because the thread owns theme G52 newspapers - the Gazette
Office - and needed two space buildings on its one Nanotech technology), 4 World Wonders (quota 4), 2 National Wonders
(capstone + the Finnish Literature Society as the thread's famous non-world institution). Units: none (no technology
of the thread plainly brings a unit the mod lacks). Every technology unlocks at least one ordinary building.

Costs: the cost table (`hz_refs.json` cost_base) at the plan's `cost_col`, x1 / x2 / x6, also for the two space
buildings (rule R8-B13). Space buildings: `iHurryCostModifier` 10000, `iConquestProb` 66, sizes 1/1/1/1.

## Hooks (guide section 3)

* Capstone `BUILDING_HZ_CAPSTONE_TALE` = "Academie francaise" on The Novel (4th of 7 technologies; the Chronicle's Hall
  of the Ages needs it together with the Brush's capstone). No ObsoleteTech, no replacement, `bNeverCapture`, needs
  3 Annals Offices + 2 Circulating Libraries (both never obsolete; counts scale with map size as live National Wonders
  do - no `bForceNoPrereqScaling`), strengthens exactly those two everywhere (`GlobalBuildingExtraCommerces`).
  Tradition block `PROMOTION_HZ_TRADITION_TALE` immediately before `<MapCategoryTypes>`, behind `USE_TRADITION = True`.
* Envoy (`SPECIALIST_HZ_ENVOY`): 1 slot on the House of Interpreters, 1 on the Toledo School of Translators.
* Preparedness: not a Tale hook - none used.
* Space: Orbital Memory Vault (orbital cities) and Lunar Archive (Moon) - guide 4.4 asks two for a thread ending in
  Nanotech or later.

## Decisions and doubts

* Display name: coordinator's decision (2026-11-15) - "Acad&#233;mie fran&#231;aise" with numeric entities in the
  name and every text that names it (GameText, hints); everything else stays plain ASCII. The generator's `esc()`
  now keeps numeric entities and turns any other `&` into "and"; `art_CT.tsv` uses the plain spelling for painters.
* The Novel carries three buildings and the capstone; the Academie (1635) belongs to the age of the first novels and
  is a real institution of the written language (its Dictionary, 1694). Alternative capstone, if wanted: PEN
  International (1921) on Science Fiction - weaker fit.
* Gazette Office (G52 newspapers) sits on The Novel: the first printed newspaper (Strasbourg 1605) and Don Quixote
  (1605) are of one year and one printed market; Journalism (live) holds the Press Agency later.
* Villa Diodati's gate `bFreshWater` stands for the lake shore.
* Orbital Memory Vault scales with population (0.10 research / 0.20 culture per citizen: about +34 / +68 at 340
  citizens) - modest beside round 3's districts (50-100 per citizen); the lunar one is flat.
* Effects of the House of Interpreters: `iForeignTradeRouteModifier` 10 (41 live uses; 10 is the second most common
  value).
* Folk Tale Archive avoids the prefix "Folklore" (the mod has ~230 "Folklore - ..." buildings; scout's warning).
* Epic of Gilgamesh (round 2, HA) is NOT proposed for Epic Poetry: `rehome_check.py` (proxy at column 31) says RISKY -
  round 2's House of Tablets (HL) needs it through `PrereqAmountBuildings` and would wait 4 columns longer.
* Epic Singers (round 4 troupe, QP) is not proposed: oral epic singers predate the written epic the technology is
  about.

## Re-home proposals (`rehome_CT.tsv`)

**Tool gap (for `main`):** `tools\rehome_check.py` only knows round-7 plan technologies; for every round-8 technology
it answers "VERDICT: cannot be answered (unknown technology ...)". I therefore ran it with a LIVE technology at the
same cost column as the round-8 one (proxy) - the stranding analysis is by column, so the verdicts below are the
tool's own, read at the right column:

| type | old tech | new tech | proxy (same cost column) | verdict |
|---|---|---|---|---|
| BUILDING_HEROIC_EPIC | Literature (34) | Epic Poetry (31) | TECH_LINGUISTICS (31) | SAFE-EARLIER; GreatPeopleUnitType must be restated by rehome_apply |
| BUILDING_HOUSE_OF_WISDOM | Theology (42) | Translation Movement (49) | TECH_ALGEBRA (49) | SAFE-LATER (nothing stranded); refs: BUILDING_CULTURE_PERSIAN production modifier, EVENTTRIGGER_HZ_SA_LIBRARY_C3 (not stranded); ObsoleteTech Scientific Method (55) stays later |
| BUILDING_HZ_ROSETTA_PROJECT (round 1, FW) | Universal Translator (108) | Deep-Time Archives (109) | TECH_DESIGNER_MICROBIOLOGY (109) | SAFE-LATER (nothing stranded); still needs a Universal Translation Exchange in the city |

The Rosetta Project is a pack building (round 1): coordinator's decision (2026-11-15) - the re-home is CT's; batch DK
builds beside it.

## Quotations (all checked against the source named)

| tech | quotation | source |
|---|---|---|
| Epic Poetry | "Sing, O goddess, the anger of Achilles son of Peleus, that brought countless ills upon the Achaeans." - Homer | Iliad I.1, trans. Samuel Butler (1898); Project Gutenberg 2199, line checked verbatim |
| Historiography | "In fine, I have written my work, not as an essay which is to win the applause of the moment, but as a possession for all time." - Thucydides | I.22, trans. Richard Crawley (1874); Gutenberg 7142, checked verbatim |
| Translation Movement | "We ought not to be ashamed of appreciating the truth and of acquiring it wherever it comes from, even if it comes from races distant and nations different from us." - al-Kindi | On First Philosophy, trans. Alfred L. Ivry, Al-Kindi's Metaphysics (SUNY 1974), p. 58, as given by Wikiquote "Al-Kindi" (book itself not seen) |
| The Novel | "...only some work in which the greatest powers of the mind are displayed, in which the most thorough knowledge of human nature... are conveyed to the world in the best-chosen language." - Jane Austen | Northanger Abbey (1817) ch. 5; Gutenberg 121, checked verbatim (the elision drops "the happiest delineation of its varieties, the liveliest effusions of wit and humour,") |
| Folklore Studies | "...it is more a Lore than a Literature, and would be most aptly described by a good Saxon compound, Folk-Lore, the Lore of the People." - William Thoms | letter as "Ambrose Merton", The Athenaeum, 22 August 1846, as quoted by S. Winick, Library of Congress Folklife Today, 22 Aug 2014; the original has a dash before "the Lore", left out (ASCII rule) |
| Science Fiction | "By 'scientifiction' I mean the Jules Verne, H. G. Wells and Edgar Allan Poe type of story - a charming romance intermingled with scientific fact and prophetic vision." - Hugo Gernsback | editorial, Amazing Stories no. 1 (April 1926), as quoted in The Encyclopedia of Science Fiction, "Definitions of SF" |
| Deep-Time Archives | "Books permit us to voyage through time, to tap the wisdom of our ancestors." - Carl Sagan | Cosmos (1980), ch. 11, p. 282, as given by Wikiquote "Carl Sagan" |

## Sources of the facts (fetched 2026-11-15; Wikipedia = en.wikipedia.org article of that title)

* Epic: Wikipedia "Epic of Gilgamesh" (Sumerian poems possibly Ur III c. 2100 BC; Standard Babylonian version; best
  copies in Ashurbanipal's library), "Mahabharata" (over 100,000 shlokas/couplets), "Rhapsode" (Pindar's two
  etymologies, Ion), "Panathenaic Games" (prizes for rhapsodic recitation of Homer); Plato, Ion, trans. Jowett
  (Gutenberg 1635: first prize at Epidaurus; "if I make them cry I myself shall laugh ... when the time of payment
  arrives").
* Historiography: Wikipedia "Sima Qian" (taishi three years after his father's death; Li Ling affair 99 BC;
  castration chosen to finish the work; palace eunuch), "Shiji" (Sima Tan d. 110 BC; completed before c. 86 BC;
  130 chapters; 2,500 years), "Annales maximi" (pontifex maximus, whitened board at the Regia/Domus Publica; eighty
  books; P. Mucius Scaevola), "Spring and Autumn Annals" (Lu, 722-481 BC; c. 10 characters an entry; Confucius by
  tradition), "Thomas Hobbes" (Thucydides translation, Eight Bookes ..., 1629).
* Translation: Wikipedia "Hunayn ibn Ishaq" (809-873; 129 Galen works; search for manuscripts; his method),
  "History of paper" (paper in Baghdad by 793), "Toledo School of Translators" (1085; Archbishop Raymond 1126-1151;
  Mozarabs, Jewish scholars, Cluniac monks; Alfonso X into Castilian), "Gerard of Cremona" (c. 1114-1187; 87 books;
  Almagest), "Robert of Chester" (al-Khwarizmi's algebra 1145, Segovia), "Hanlin Academy" (Bureau of Translators
  1407, after Zheng He's first voyage), "Dragoman" (first imperial dragoman to Venice 1479), "Translation Office
  (Ottoman Empire)" (1821).
* Novel: Wikipedia "Don Quixote" (1605/1615; Shelton 1612; Avellaneda 1614), "Miguel de Cervantes" (1547-1616;
  Lepanto 1571, left hand; five years captive; tax collector), "Journey to the West" (earliest surviving edition
  Nanjing 1592), "Uncle Tom's Cabin" (300,000 copies in the US in the first year), "Circulating library" (Ramsay
  1725, Leake 1728), "Three-volume novel" (ended 1894 with Mudie's and Smith's circulars), "Johann Carolus"
  (Relation 1605, WAN recognition), "La Gazette" (Renaudot, 30 May 1631; Richelieu and Louis XIII contributors),
  "The London Gazette" (Oxford Gazette 7 Nov 1665; Pepys' diary 22 Nov 1665), "Academie Francaise" (salons of the
  Hotel de Rambouillet; letters patent 22 Feb 1635; forty immortals; abolished 1793, restored 1803; Louvre 1672-1805,
  Quatre-Nations since 1805), "Dictionnaire de l'Academie francaise" (1694; ninth edition completed 2024).
* Folklore: Wikipedia "Reliques of Ancient English Poetry" (1765), "Volkslied" (Volkslieder 1778/79),
  "Grimms' Fairy Tales" (1812, 1815; tales from friends and acquaintances in Kassel), "Elias Lonnrot" (district
  doctor of Kajaani; Kalevala 1835, Kanteletar 1840), "Kalevala" (national epic; independence 1917), "William Thoms"
  (1846; Athenaeum column 1846-49; some 3,000 notes in Notes and Queries), "Irish Folklore Commission" (1927 society,
  1935 commission, informant name/age/provenance, Ediphone cylinders, UCD), "Finnish Literature Society" (1831;
  promote literature in Finnish; Kalevala among first publications); juminkeko.fi Lonnrot pages via search
  (founding meeting 16 Feb 1831 at K. N. Keckman's home, Lonnrot secretary, society supported his collecting).
* Science fiction: Wikipedia "Villa Diodati" (Byron 10 June - 1 Nov 1816; Polidori; Shelleys nearby; June 1816
  stories; The Vampyre), "Year Without a Summer" (Tambora April 1815), "Mary Shelley" (married 30 Dec 1816),
  Frankenstein 1831 introduction (Gutenberg 42324: "We will each write a ghost story," said Lord Byron),
  "Pulp magazine" / "Argosy (magazine)" (1896, 135,000 words, a few thousand to half a million; until c. 1955),
  "R.U.R." (word robot), "Hermann Oberth" (Verne at 11), "Robert H. Goddard" (War of the Worlds at 16),
  "Konstantin Tsiolkovsky" (inspired by Verne); SFE "Definitions of SF" and "Scientifiction".
* Deep time: Wikipedia "Rosetta Project" (nickel disk, three inches, 13,000 pages, 1,500 languages, 2,000-year life),
  "Memory of Mankind" (Hallstatt salt mine, ceramic tablets, 2012), "Arctic World Archive" (27 March 2017, steel vault
  in Store Norske mine 3, silver-halide film), "5D optical data storage" (Southampton, demonstrated 2013; billions of
  years claimed), "DNA digital data storage" (Harvard 2012, a book), "Arch Mission Foundation" (Lunar Library 2019 on
  Beresheet, 30 million pages, 25 nickel layers; Odysseus 2024).

Living people: none named (the Southampton and Harvard researchers and the Memory of Mankind founder are left
unnamed on purpose).

## Open

* `rehome_check.py` cannot judge round-8 technologies (see above) - the coordinator may want the tool taught the
  round-8 plan before `rehome_apply.py` runs.
* (settled 2026-11-15: accents as entities; Rosetta Project stays with CT.)
