# Batch RL - the Tongue (round 11 "Grandeur"): notes

Author `r11-rl`, 2026-11-28. Thread TONGUE, scout page `content\r11\scout\tongue.md`. Generator `_work\gen_rl.py`
(ONE table; every XML / TSV here is written by it), checker `_work\verify_rl.py`, fact check `_work\factcheck_RL.md`.

## 1. The list (written first; names checked with `tools\names_r11.py --mine RL`)

Technologies (the eight `must` rows of `TECH_DRAFT_R11.tsv`; no spare row placed - the plan had no round-11 rows):

| tech | era | content |
|---|---|---|
| TECH_HZ_LEXICOGRAPHY | Classical | Hall of Glosses (REG), Shuowen Jiezi (WW) |
| TECH_HZ_STANDARD_LANGUAGES | Renaissance | Language Academy (REG), Hunminjeongeum (WW), Dragomans (unit) |
| TECH_HZ_SIGN_LANGUAGES | Renaissance | Deaf Society (REG); re-homes School for the Deaf + Institut National de Jeunes Sourds (round 8, CN) |
| TECH_HZ_DECIPHERMENT | Renaissance (final plan) | Epigraphy Institute (REG), New English Dictionary (capstone NW, was Philological Society), Epigraphic Expedition (unit); re-home Rosetta Stone (core) |
| TECH_HZ_CONSTRUCTED_LANGUAGES | Industrial | Esperanto Society (REG), Esperanto Museum (WW) |
| TECH_HZ_MACHINE_TRANSLATION | Atomic | Translation Bureau (REG) |
| ~~TECH_HZ_INTERSPECIES_COMMUNICATION~~ | DROPPED by the final plan | its two buildings moved to Machine Translation (review) |
| TECH_HZ_COLONY_DIALECTS | Stellar | Habitat Creole Society (REG, space), Lingua Franca School (REG, space) |

| Type | name | kind | tech | gates | one-line effect |
|---|---|---|---|---|---|
| BUILDING_HZ_HALL_OF_GLOSSES | Hall of Glosses | REG | Lexicography | Scrolls, Books or Paper | +2 research, +1 culture, education |
| BUILDING_HZ_SHUOWEN_JIEZI | Shuowen Jiezi | WW | Lexicography | pop 5, Hall of Glosses | research, lasting culture, every Hall of Glosses +1 research, Great Scientists |
| BUILDING_HZ_LANGUAGE_ACADEMY | Language Academy | REG | Standard Languages | Books; University or Academy | +2 research, +2 culture, education |
| BUILDING_HZ_HUNMINJEONGEUM | Hunminjeongeum | WW | Standard Languages | pop 6, Language Academy | +1 happy, culture, every Library +1 culture +1 research |
| BUILDING_HZ_DEAF_SOCIETY | Deaf Society | REG | Sign Languages | - | +1 happy, +1 research, +2 culture |
| BUILDING_HZ_EPIGRAPHY_INSTITUTE | Epigraphy Institute | REG | Decipherment | University or Museum | +4 research, +2 culture, education |
| BUILDING_HZ_CAPSTONE_TONGUE | Philological Society | NW (capstone) | Decipherment | 2 Halls of Glosses + 2 Language Academies | strengthens both everywhere; Tradition of the Tongue |
| BUILDING_HZ_ESPERANTO_SOCIETY | Esperanto Society | REG | Constructed Languages | - | gold, culture, +10 percent foreign trade, Envoy slot |
| BUILDING_HZ_ESPERANTO_MUSEUM | Esperanto Museum | WW | Constructed Languages | pop 8, Esperanto Society | research, culture, foreign trade, every Esperanto Society stronger |
| BUILDING_HZ_TRANSLATION_BUREAU | Translation Bureau | REG | Machine Translation | power | gold, research, +15 percent foreign trade, Envoy slot |
| BUILDING_HZ_CETACEAN_LISTENING_STATION | Cetacean Listening Station | REG | Interspecies Communication | coastal | research, culture, +1 happy |
| BUILDING_HZ_DOMINICA_SPERM_WHALE_RESERVE | Dominica Sperm Whale Reserve | WW | Interspecies Communication | coastal, pop 10, Cetacean Listening Station | research, culture, happiness, every Listening Station +3 research |
| BUILDING_HZ_HABITAT_CREOLE_SOCIETY | Habitat Creole Society | REG space | Colony Dialects | - | culture, gold, +2 happy |
| BUILDING_HZ_LINGUA_FRANCA_SCHOOL | Lingua Franca School | REG space | Colony Dialects | - | research, culture, Envoy slot, education |
| UNIT_HZ_DRAGOMANS | Dragomans | unit (trade mission) | Standard Languages | Language Academy in the city | clone of the foot merchant: a strong trade mission, no hurry action |
| UNIT_HZ_EPIGRAPHIC_EXPEDITION | Epigraphic Expedition | unit (recon) | Decipherment | - | clone of the Survey Party: recon step between Adventurer / Survey Party and Motorcycle |

Quotas (ROUND11_GUIDE 4.1, T = 8): 9 ordinary buildings (2 of them space, on the latest technology), 4 World Wonders
(one each on four technologies), 1 capstone, 2 units, 3 re-home proposals.

## 2. Decisions and doubts

- **Plan state.** At hand-back (05:34) `TECH_PLAN_R11.tsv` was a PARTIAL plan (101 round-11 rows, no
  `TECH_PLAN_R11.final` marker) holding three RL rows: Lexicography (x 45, cost_col 40, arrow Poetry, required by
  Printing Press), Standard Languages (x 69, cost_col 56, arrow Scientific Societies, required by Nationalism), Sign
  Languages (x 75, cost_col 60, arrow Psychiatry, required by Compulsory Education). Their prices, Strategy texts and
  pedia endings follow the plan. The other five are PROVISIONAL (cost_col = median cost_col of the draft era's live
  techs: Industrial 67, Atomic 79, Nanotech 105, Stellar 128). The generator re-prices and rewrites each tech's Strategy
  ("it leads to ...") from the plan at every run. The pedias name the DRAFT neighbours (from / also / to); once a tech
  is placed, check its pedia's last sentence against the plan's `or` / `and` / `required_by` (Lexicography's already
  follows the plan). Colony Dialects' provisional 128 is later than its draft successor Cultural Evolution (127): only
  a provisional artefact, the plan decides.
- **No spare placed.** Phonetics and Speech Recognition (spares) are not in the plan; nothing written for them.
- **Re-homes instead of duplicates.** Round 8 (CN, the Mind) already made the School for the Deaf and the Institut
  National de Jeunes Sourds on Psychiatry (`names_r11.py` found the wonder: an exact clash with the scout's idea). They
  ARE the subject of Sign Languages, so they are proposed as re-homes (together; the wonder needs the school) and this
  batch adds only the Deaf Society there and no wonder (one wonder per tech). Rosetta Stone (core, Archeology) is
  proposed for Decipherment. If the coordinator refuses the re-homes, Sign Languages still has its own building.
- **World Wonders** went to Lexicography, Standard Languages, Constructed Languages and Interspecies Communication;
  Decipherment carries the capstone (and perhaps the re-homed Rosetta Stone); Machine Translation only its Bureau
  (the Georgetown demonstration fits a project better - "For other batches").
- **Capstone** `BUILDING_HZ_CAPSTONE_TONGUE` = the Philological Society (1842; it started the OED in 1857-58), on
  Decipherment, the 4th of 8 technologies. Prerequisites: 2 Halls of Glosses + 2 Language Academies, neither ever
  obsolete. Value 28.6 against the 1.5 x rule's 13.0 (verify_rl).
- **Tradition promotion.** `PROMOTION_HZ_TRADITION_TONGUE` is not defined anywhere yet (batch NA has not staged), and
  the validator refuses an unknown Type (ERROR). The generator therefore switches `USE_TRADITION` on BY ITSELF as soon
  as the promotion exists in the installed game or in `staging\NA\Modules\Horizons\*PromotionInfos*`; until then the
  FreePromoTypes block is left out and it prints `USE_TRADITION: False`. At the last run (05:35) NA had staged it:
  `USE_TRADITION: True`, the block is in, and the validator accepts it.
- **No obsolescence** on any building: the capstone needs the two early ones never obsolete, and the rest are
  language institutions that the live game keeps too (Library, University); so no XR replacement target is needed.
- **Units.** Dragomans: clone of the foot merchant `UNIT_EARLY_MERCHANT_C2C`; edits: Type / texts / Capture, PrereqTech
  Standard Languages, ObsoleteTech Machine Translation, PrereqOrBuildings Language Academy, iCost = column median, iMoves
  2, iBaseTrade 90 (Supply Train 60, Mule Train 85 at Colonialism, Freight 120), iTradeMultiplier 2, iCombat 4, Advisor
  ECONOMY; dropped: BonusProductionModifiers (the merchant's trade-good discounts), UnitUpgrades (Trade Caravan, an
  earlier unit), Actions (the caravan's hurry-production; interpreters do not carry goods). UNITAI_MERCHANT: the AI does
  not train it (PRIMER 4.4) - meant for human players. Art: the foot merchant's model, own button.
  Epigraphic Expedition: clone of `UNIT_HZ_SURVEY_PARTY` (UA); edits: texts, PrereqTech Decipherment, iCost = column
  median (650), iCombat 12 -> 14, iWithdrawalProb 65 -> 70, UnitUpgrades Survey Party's {Motorcycle} -> {Motorcycle,
  Long-Range Patrol}. Merge edges INTO it from UNIT_ADVENTURER (live col 54) and UNIT_HZ_SURVEY_PARTY (65): adding a
  target only delays upgrade hiding, never causes it. Upgrade-hiding rule: Motorcycle (live 79) could come with or
  before Decipherment if the weave places it late in the Industrial era; the Long-Range Patrol (90, Atomic) keeps it
  trainable until then (verify_rl warns about Motorcycle, by design). Not in `UNITS_PLAN_R11.tsv` (no plan row in the
  recon gap Adventurer 54 -> Polar Party 72 except UB17 Khabir Guides at 47).
- **Machine Translation civic window.** Not mine to decide, but the civics plan already says the Machine-Aided
  Translation rung needs Machine Translation inside 93-97 or 99-111; my provisional cost_col 79 says nothing about it.

## 3. Sources

Facts re-checked on the web on 2026-11-28 are marked (web); the rest from standard references (encyclopedias,
the institutions' own pages) as named. Details in `_work\factcheck_RL.md`.

- TECH_HZ_LEXICOGRAPHY - Erya, Xu Shen (Britannica "Shuowen jiezi", "Xu Shen"); Zenodotus' Glossai, Philitas'
  Ataktoi glossai (Oxford Classical Dictionary); Pollux, Onomasticon (2nd c., dedicated to Commodus); Amarasimha's
  Amarakosha; al-Khalil, Kitab al-Ayn (Encyclopaedia of Islam); Catholicon, Mainz 1460 (incunabula catalogues).
  Quote: Johnson, Preface to the Dictionary (1755).
- TECH_HZ_STANDARD_LANGUAGES - Hunminjeongeum 1446 (UNESCO Memory of the World, web); Nebrija 1492; Ordinance of
  Villers-Cotterets 1539; Accademia della Crusca 1583 / Vocabolario 1612; Academie francaise 1635 / Dictionnaire 1694;
  Johnson 1755. Quote: Nebrija's prologue ("siempre la lengua fue companera del imperio").
- TECH_HZ_SIGN_LANGUAGES - Ponce de Leon at Ona; Bonet, Reduccion de las letras (Madrid 1620); Epee's school c. 1760,
  national institute 1791; Clerc and Gallaudet, Hartford 1817; Milan congress 1880; Stokoe, Sign Language Structure
  (1960). Quote: Veditz, The Preservation of the Sign Language (1913 film).
- TECH_HZ_DECIPHERMENT - Rosetta Stone 1799, Lettre a M. Dacier 27 Sep 1822 (British Museum pages); Rawlinson at
  Behistun 1835-47; the 1857 Royal Asiatic Society test (Rawlinson, Hincks, Talbot, Oppert); George Smith 1872; Ventris
  1952 (Cambridge Faculty of Classics MycEP pages, web). Quote: Ventris, BBC 1 July 1952 (web).
- TECH_HZ_CONSTRUCTED_LANGUAGES - Wilkins 1668; Schleyer, Volapuk 1879-80; Zamenhof 1887 (pen name Doktoro Esperanto);
  Boulogne 1905; League of Nations report 1922 and the French opposition; Ogden, Basic English 1930 (850 words).
  Quote: Genesis 11:1 (KJV).
- TECH_HZ_MACHINE_TRANSLATION - Weaver memorandum July 1949 (web: mt-archive / aclanthology copy); Georgetown-IBM
  7 Jan 1954 (IBM 701; Hutchins, "The Georgetown-IBM experiment demonstrated in January 1954", 2004); ALPAC 1966;
  METEO 1977; IBM Candide / Hansard c. 1990 (Brown et al. 1990); Vaswani et al., Attention Is All You Need (2017,
  trained and tested on WMT translation). Quote: Weaver to Wiener 4 Mar 1947, in the 1949 memo (web).
- TECH_HZ_INTERSPECIES_COMMUNICATION - von Frisch (Nobel 1973 citation); Payne and McVay, Science 173 (1971);
  Seyfarth, Cheney and Marler, Science 210 (1980); Sharma et al., Nature Communications (2024), sperm whale codas.
  Quote: Wittgenstein, Philosophical Investigations II xi (Anscombe).
- TECH_HZ_COLONY_DIALECTS - Pitcairn 1790, Pitkern; Tristan da Cunha from 1816; Harrington, Gubian, Stevens and Schiel,
  J. Acoust. Soc. Am. 146 (2019) 3327-3332 (scout VERIFIED); Earth-Mars light time 3-22 minutes. Quote: Darwin, Descent
  of Man (1871).
- BUILDING_HZ_HALL_OF_GLOSSES - Philitas of Cos, Zenodotus (OCD); Hesychius' lexicon (about 51,000 entries).
- BUILDING_HZ_SHUOWEN_JIEZI - postface dated AD 100, presented by Xu Chong in 121, 9,353 characters, 540 radicals
  (web: Britannica, Wikipedia, Princeton thesis); Kangxi Dictionary 1716, 214 radicals.
- BUILDING_HZ_LANGUAGE_ACADEMY - Crusca 1583 (name from crusca, bran), Vocabolario 1612; Academie francaise 1635;
  Real Academia Espanola 1713; Swedish Academy 1786.
- BUILDING_HZ_HUNMINJEONGEUM - invented 1443, promulgated 1446; Haerye 1446, rediscovered 1940, Kansong Art Museum,
  UNESCO Memory of the World 1997 (web); 28 letters; Jeong In-ji's postface ("a wise man can learn them before the
  morning is over; a stupid man can learn them in ten days").
- BUILDING_HZ_DEAF_SOCIETY - Berthier's first banquet November 1834 for Epee's birthday (web: deafhistory.eu,
  Gallaudet University Press); National Association of the Deaf (USA) 1880.
- BUILDING_HZ_EPIGRAPHY_INSTITUTE - Lepsius expedition 1842-45, Denkmaeler aus Aegypten und Aethiopien (12 volumes of
  plates); Corpus Inscriptionum Latinarum, vol. I 1863 (Berlin Academy, Mommsen).
- BUILDING_HZ_CAPSTONE_TONGUE - Philological Society, present form 1842, "oldest learned society in Great Britain
  devoted to the scholarly study of language" (web: philsoc.org.uk); Trench's papers November 1857, Coleridge,
  Furnivall, Murray from 1879, Scriptorium, A-Ant 1884, completed 1928 (web: OED history pages, Hertford College).
- BUILDING_HZ_ESPERANTO_SOCIETY - first Esperanto club Nuremberg 1888 (ex-Volapuk Weltsprachverein); Universal
  Esperanto Association, Geneva 1908, delegates.
- BUILDING_HZ_ESPERANTO_MUSEUM - Hugo Steiner 1927, Austrian National Library 1928, opened 1929 in the Hofburg, closed
  1938, reopened 1947, Department of Planned Languages 1990, Palais Mollard 2005 (web: onb.ac.at archive pages).
- BUILDING_HZ_TRANSLATION_BUREAU - Canada's Translation Bureau Act 1934; UN language services from 1945-46; METEO;
  translation memory tools of the 1990s.
- BUILDING_HZ_CETACEAN_LISTENING_STATION - SOSUS hydrophone arrays from the 1950s; Frank Watlington's Bermuda
  recordings given to Roger Payne (Payne's own account; NOAA / Smithsonian pages).
- BUILDING_HZ_DOMINICA_SPERM_WHALE_RESERVE - announced 13 Nov 2023, 788 km2, west coast, corridors, regulated whale
  watching, fishing allowed if harmless, "200 or so" whales (web: National Geographic Society release, CBC, Mongabay);
  Dominica Sperm Whale Project since 2005.
- BUILDING_HZ_HABITAT_CREOLE_SOCIETY - creoles forming within a generation (e.g. Hawaii Creole English, Nicaraguan Sign
  Language); extrapolation, no future claim stated as fact.
- BUILDING_HZ_LINGUA_FRANCA_SCHOOL - the Mediterranean Lingua Franca (Sabir), Middle Ages to the 19th century, mainly
  Romance vocabulary; extrapolation.
- UNIT_HZ_DRAGOMANS - Ottoman dragomans; Grand Dragoman held by Phanariot Greeks from 1661 (Panagiotis Nikousios);
  Venetian giovani di lingua 1551; Colbert's ecole des jeunes de langues 1669.
- UNIT_HZ_EPIGRAPHIC_EXPEDITION - Rawlinson's ropes and ladders at Behistun, the Kurdish boy's squeezes of the Babylonian
  text in 1847 (Rawlinson's own account); Lepsius 1842-45 as far as Meroe.

## 4. For other batches

- **Language civics (batch IE)** - which RL buildings a Language civic could strengthen (BuildingCommerceChanges /
  BuildingHappinessChanges style lines): Standard Tongue -> Language Academy (+1 culture) and Hall of Glosses;
  Auxiliary Language -> Esperanto Society (+1 gold) and Esperanto Museum; Machine-Aided Translation -> Translation
  Bureau (+2 research); the rung at Interspecies Communication -> Cetacean Listening Station (+1 happiness). Decision
  6.4 has no rung at Colony Dialects; if one is ever added, Habitat Creole Society (+5 culture) and Lingua Franca
  School. The live Language Academies civic (VB) is named after the very thing the Language Academy building is - a
  natural pairing.
- **Projects (JB):** "Georgetown Demonstration" (New York, 7 January 1954) on Machine Translation; "International
  Phonetic Alphabet" (1888) if Phonetics is placed.
- **Stories (EA-EC):** the Flood Tablet (George Smith, 3 December 1872, Smith reportedly so excited he began to undress
  - VERIFY before use); the 1857 cuneiform test; the first Esperanto congress (Boulogne, August 1905); Berthier's banquet
  (1834); "The Whale Codas" (Dominica).
- **Improvements (WN):** a Hydrophone Array on ocean tiles for Interspecies Communication (research, happiness).
- **Wonder batches:** Gallaudet College (Washington, 1864, chartered under Lincoln - the player's leader) belongs to
  Sign Languages but this batch put no wonder there because of the re-homed Institut; PG may take it on a live tech.

## 5. Space caps (ROUND9_GUIDE 5, by hand; verify_rl checks the same numbers)

Both space buildings are ordinary buildings of the Stellar era (Colony Dialects): caps commerce 90, production 25,
happiness + health 5, specialist slots 2, at most one percent modifier of 3, no food, no per-citizen effects.
- Habitat Creole Society: commerce 50 (10 gold + 40 culture) / 90, happiness 2 / 5, slots 0, no percent, tourism 10 -
  under the R9 ordinary-building cap (R9-S*/E*-style "flat output" line).
- Lingua Franca School: commerce 50 (35 research + 15 culture) / 90, happiness 0, 1 Envoy slot / 2, no percent,
  education 15 (property sources as live, 10-35) - under the same cap.
Map categories exactly CISLUNAR + SOLAR_SYSTEM, iHurryCostModifier 10000, ratings 1/1/1/1, iConquestProb 66.

## 6. Review (r11-rev-t4, 2026-11-28, final plan)

See `_work\review_RL.md`: Interspecies Communication dropped (texts and techs row gone, its two buildings on Machine Translation, re-scaled to Atomic), capstone renamed New English Dictionary and trimmed to the capstone rule with bForceNoPrereqScaling, Hunminjeongeum trimmed to 1.52 x the Renaissance median, Epigraphic Expedition priced 440, three re-homes SAFE on the final plan, quotation and fact corrections listed there. Tables above are the author's and partly superseded.
