# Batch IE - civics part 2 + the new Language rungs (round 11 "Grandeur")

Author r11-ie, 2026-11-28. Generator `_work\gen_ie.py` (ONE table), shared read-only facts `_work\ie_live.py`, verifier
`_work\verify_ie.py` (`--tables` writes `_work\compare_IE.md`), outputs `Modules\Horizons\Horizons_IE_CIV4CivicInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_IE_CIV4GameText.xml` (55 keys), `art_IE.tsv` (18 icons), `_work\table_IE.txt`,
`_work\ladder_IE.txt`. Plan: the 18 IE rows of `content\r11\civics\CIVICS_PLAN_R11.tsv`, decisions 1, 6.4 and 12.

## The list

| Type | name | category | technology (fallback) | col (new grid) | upkeep / anarchy / AI | lines |
|---|---|---|---|---|---|---|
| CIVIC_HZ_HABITAT_GUARANTEE | Habitat Guarantee | Welfare | TECH_HZ_LIFE_SUPPORT_RIGHTS (TECH_HZ_HABITAT_BIOSECURITY 160) | draft, window 154-175 | HIGH / 0 / 0 | happy +2, health +2, anger -10 percent, largest cities happy +1 |
| CIVIC_HZ_BRETTON_WOODS_ORDER | Bretton Woods Order | Currency | TECH_HZ_NATIONAL_ACCOUNTS (TECH_APPLIED_ECONOMICS 100) | draft, 72-100 | HIGH / 1 / 0 | gold +5, trade yields 2/0/2, +1 trade route, foreign routes +15, gold hurry (category) |
| CIVIC_HZ_CRAFT_COLLEGIA | Craft Collegia | Workforce | TECH_HZ_COLLEGIA (TECH_CODE_OF_LAWS) | 45 (29-49) | LOW / 1 / 0 | yields 0/2/1, happy +1, great people +5 |
| CIVIC_HZ_TELEOPERATED_LABOR | Teleoperated Labor | Workforce | TECH_HZ_TELEROBOTICS (TECH_MILITARY_ROBOTICS 134) | draft, 122-147 | MEDIUM / 1 / 0 | production +4, workers +15, other-area maintenance -5; Workforce convention (4 unlimited specialists, free-labour lines) |
| CIVIC_HZ_ASSISTED_PASSAGE | Assisted Passage | Immigration | TECH_HZ_MASS_EMIGRATION (TECH_RAILROAD 80) | draft, 62-87 | MEDIUM / 0 / 0 | growth -10 (faster), other-area maintenance -10, gold -3 |
| CIVIC_HZ_POINTS_BASED_IMMIGRATION | Points-Based Immigration | Immigration | TECH_MINORITY_RIGHTS | 109 (104-139) | HIGH / 0 / 0 | great people +10, production +2, research +3, growth +5 (slower) |
| CIVIC_HZ_CATCH_QUOTAS | Catch Quotas | Agriculture | TECH_HZ_FISHERIES_MANAGEMENT (TECH_AQUACULTURE 121) | draft, 106-129 | MEDIUM / 1 / 0 | yields 2/0/1, health +1, Fishing Boats and Harvest Kelp +1 food |
| CIVIC_HZ_PRODUCER_RESPONSIBILITY | Producer Responsibility | Garbage | TECH_INDUSTRIAL_ECOLOGY | 131 (127-148) | HIGH / 0 / 3 | production -2, health +2, happy +1, air / water pollution -10; Garbage attitude block (category) |
| CIVIC_HZ_PROXENY | Proxeny | Foreign Policy | TECH_HZ_DAUGHTER_COLONIES (TECH_ARISTOCRACY) | 34 (32-68) | LOW / 1 / 0 | +1 trade route, foreign routes +10, culture +2, AI attitude +1 between Proxeny players |
| CIVIC_HZ_PORTO_FRANCO | Porto Franco | Foreign Policy | TECH_HZ_FREE_PORTS (TECH_COLONIALISM 64) | draft, 32-68 | MEDIUM / 1 / 0 | foreign routes +20, trade commerce +3, gold +3, war weariness +5 |
| CIVIC_HZ_HABEAS_CORPUS | Habeas Corpus | Justice | TECH_CONSTITUTION | 71 (64-85) | MEDIUM / 1 / 2 | happy +1, great people +5, culture +2 / espionage -3, crime -2 |
| CIVIC_HZ_INTERGENERATIONAL_JUSTICE | Intergenerational Justice | Justice | TECH_HZ_MILLENNIAL_INSTITUTIONS | 174 (after 153) | HIGH / 1 / 2 | health +2, happy +1, research +3 / culture +3, crime -5 and air pollution -15 (one property line) |
| CIVIC_HZ_SPIRIT_OF_ADVENTURE | Spirit of Adventure | Purpose | TECH_HZ_ANALOG_MISSIONS (TECH_EXOPLANET_DISCOVERY 123) | draft, 100-130 | LOW / 1 / 0 | great people +10, research +2 / culture +4, war weariness -10 |
| CIVIC_HZ_STANDARD_TONGUE | Standard Tongue | Language | TECH_HZ_STANDARD_LANGUAGES (TECH_HUMANISM 62) | 69 (54-70) | LOW / 0 / 0 | 28/29/5/0, happy +1, city-count maintenance -5, RL Language Academy / Hall of Glosses +1 happy, Language block |
| CIVIC_HZ_AUXILIARY_LANGUAGE | Auxiliary Language | Language | TECH_HZ_CONSTRUCTED_LANGUAGES (TECH_TELEGRAPH 82) | draft, 70-88 | MEDIUM / 0 / 0 | 34/35/6/0, foreign routes +10, shared-civic attitude +1, distance maintenance -10, RL Esperanto Society +1 happy, Language block |
| CIVIC_HZ_MACHINE_AIDED_TRANSLATION | Machine-Aided Translation | Language | TECH_HZ_MACHINE_TRANSLATION (none) | draft, 109-127 | MEDIUM / 0 / 0 | 50/50/8/0, happy +2, foreign routes +15, RL Translation Bureau +1 happy, Language block |
| CIVIC_HZ_INTERSPECIES_ACCORD | Interspecies Accord | Language | TECH_HZ_INTERSPECIES_COMMUNICATION (none) | draft, 127-148 | MEDIUM / 0 / 0 | 56/57/4/0, happy +1, city-count maintenance -10, RL Cetacean Listening Station +1 happy, Language block |
| CIVIC_HZ_HABITAT_CREOLES | Habitat Creoles | Language | TECH_HZ_COLONY_DIALECTS (none) | draft, 156-178 | EXTREME / 0 / 0 | 76/80/16/-5, happy +2, other-area maintenance -10, RL Habitat Creole Society / Lingua Franca School +1 happy, Language block |

Counts by era of the technology: Ancient 1 (Proxeny), Classical 1 (Craft Collegia), Renaissance 3 (Porto Franco, Habeas Corpus, Standard
Tongue), Industrial 2 (Assisted Passage, Auxiliary Language), Atomic 4 (Bretton Woods, Points-Based, Catch Quotas,
Machine-Aided), Information 2 (Producer Responsibility, Spirit of Adventure), Nanotech 2 (Teleoperated, Interspecies),
Transhuman 1 (Habitat Guarantee), Stellar 2 (Intergenerational Justice, Habitat Creoles).

## Technologies (resolved by the generator at every run)

The plan is PARTIAL today (no `TECH_PLAN_R11.final`). Placed: Collegia 45, Daughter Colonies 34, Standard Languages 69
(all inside their windows). Eleven civics stand on draft `must` technologies not yet placed: PROVISIONAL (validator
R11-K1 warnings, verifier D warnings). Rule in `gen_ie.resolve`: plan tech if placed inside the window between the
named live neighbours (language: strictly between), PROVISIONAL while it is an unplaced draft and the plan is partial,
else the fallback (checked inside the window), else DROPPED (Machine-Aided Translation, Interspecies Accord, Habitat
Creoles have no live fallback inside their windows). **Re-run `gen_ie.py` and `verify_ie.py` once the plan is final**: the
run prints every fallback / drop / ladder swap as a `LOUD:` line.

Windows are given by the live neighbour CIVICS (columns read on the new grid at run time), not by numbers, so they
follow the weave. Craft Collegia's fallback is the plan's TECH_CODE_OF_LAWS (37); Bretton Woods' fallback Applied
Economics is Credit's own technology (column 100, the window's inclusive top - accepted: one civic popup per tech).

## The language ladder (decisions 1 and 6.4)

As generated (new grid; `*` = unplaced draft technology, place assumed as decision 6.4 reads it):

Nonverbal 0/0 < Native 6/6 < Trade 13/13 < Interpreters 19/19 < Sacred 22/23 < Vernacular 25/26 < **Standard Tongue
28/29** < Academies 31/32 < **Auxiliary Language 34/35\*** < Codified 38/38 < World Language 44/44 < Multilingualism 47/47 <
**Machine-Aided Translation 50/50\*** < Plain Language 53/53 < **Interspecies Accord 56/57\*** < Universal Translator 61/61 <
Telepathic 70/70 < **Habitat Creoles 76/80\*** < Xenosemiotic 82/90.

- Gold / research of a new rung are NOT in the table: `gen_ie.ladder` sorts all rungs by column and gives each the value
  of its position in decision 6.4. If the final plan puts a new rung on the other side of a neighbour, the two swap
  values and the run prints `LOUD:` lines naming any EXISTING civic whose value then differs from 6.4 (the install
  engineer applies those). Today: no swap.
- Decision 6.4's table labels position 14 "NEW rung between Plain Language and Universal Translator" and position 17
  "NEW rung at Interspecies Communication"; by the civics plan's windows position 14 is Interspecies Accord (Interspecies
  Communication, 123-132 old grid) and position 17 is Habitat Creoles (Colony Dialects, between Telepathic and
  Xenosemiotic). The positional rule settles it; I read 6.4's second label as a slip for Colony Dialects.
- "A new one should be a win": every new rung is at least as good as the rung before in culture, espionage, happiness and
  each maintenance line, upkeep at most one step above (verifier rule N). For that I departed from the civics plan's
  culture of two rungs: Auxiliary Language culture 6 (plan 5; Academies has 6), Machine-Aided Translation culture 8
  (plan 4; Multilingualism has 8) and happiness +2 (Multilingualism has +2); Standard Tongue happiness +1 (Vernacular has
  +1); Auxiliary Language keeps Academies' distance maintenance -10; Interspecies Accord keeps Plain Language's
  city-count -10.
- Existing rungs that are a step DOWN from my rung before them in a minor line (not this batch's to change, decision 1
  keeps their other lines): Academies happiness 0 after Standard Tongue +1; Plain Language happiness +1 / culture 0
  after Machine-Aided +2 / 8; Xenosemiotic happiness +1 after Habitat Creoles +2. Gold and research rise at every step.
- All new rungs: anarchy 0, iAIWeight 0, the live Language attitude block verbatim (8 lines, NO_SPEAK_SAME / SPEAK_SAME).
- Upkeep of every new rung EQUALS the rung before (Standard Tongue LOW like Vernacular, Interspecies Accord MEDIUM like
  Plain Language; plan had MEDIUM / HIGH): decision 14 asks that a later rung wins for 16 AND 160 cities, and an equal
  upkeep makes that true whatever the gold per point.
- RL pairings (decision 14, RL notes section 4): each rung gives +1 happiness in cities with the Tongue's building of
  its technology - Language Academy and Hall of Glosses (Standard Tongue), Esperanto Society (Auxiliary), Translation
  Bureau (Machine-Aided), Cetacean Listening Station (Interspecies), Habitat Creole Society and Lingua Franca School
  (Creoles; space buildings). As BuildingHappinessChanges (whitelisted, AI-visible); RL's "+culture / +research per
  building" ideas need BuildingCommerceChanges, which is NOT whitelisted. The generator keeps a pairing only if the
  building's technology is the civic's or placed no later (`LOUD:` line otherwise). R11-F4 warnings for them are
  accepted by decision 14; the reviewer checks the names against RL after RL's review. The 13 other civics name no
  thread building (decision 14 allows it; I left it to the reviewer).

## Design notes for the 13 (sidegrades)

- Each has an upkeep, 2-4 effect lines (category conventions not counted), iInflation 0, the category's live anarchy
  weight (0 Welfare / Immigration / Garbage, 1 elsewhere; verifier rule L computes it from the live XML).
- Changes against the plan rows: Bretton Woods gold +5 (plan +4) and trade yields 2/0/2 added so that it is not weaker
  than the earlier Gold Standard (C 5, trY 0/0/3, H +1); Catch Quotas names Fishing Boats AND Harvest Kelp (the plan said
  "the live sea-food improvements"); Habeas Corpus gets crime -2 and AI weight 2, Intergenerational Justice crime -5
  beside air -15 in its one property line - every live Justice civic has a crime line.
- Properties are invisible to the AI: Producer Responsibility weight 3 (plan), Habeas Corpus 2, Intergenerational
  Justice 2 (per city, <= 10).
- No civic names a building of its own era except the Workforce free-labour lines (live since round 7); Catch Quotas'
  improvements arrive with Fishing (verifier rule M).
- Teleoperated Labor's "unlimited Engineers" (plan SV[ENGINEER]) is part of the Workforce convention block (Scientist,
  Engineer, Merchant, Doctor) that every industrial-age Workforce civic carries.

## Checks (2026-11-28)

- `python tools\names_r11.py --batch IE`: 0 clashes.
- `python staging\IE\_work\verify_ie.py --tables`: ERRORS 0, WARNINGS 15 (11 draft technologies, 4 ladder places
  assumed).
- `python tools\validate_r11.py staging\IE`: **ERRORS 11, all one validator defect** (below); WARNINGS 33 (11 R11-K1
  draft techs, 10 "above the sane" commerce values on the language rungs - accepted for language civics by decision 1's
  status - , 4 R11-LANG "no column yet").

### Validator defects found (for the tools engineer; I did not edit shared tools)

1. `hz_validate_r7.py` `live_civic_options()` (line 475) reads only the CORE `CIV4CivicOptionInfos.xml`, and line 578
   treats any `CIVICOPTION_HZ_*` as a NEW option. The pack's installed categories Foreign Policy, Justice and Purpose
   (`Assets\Modules\Horizons\Horizons_TI / TV / VP_CIV4CivicOptionInfos.xml`) are therefore "neither a live option nor a
   staged one", and the first IE civic of each is told to be a tech-less default. All 11 errors are this. Fix: read the
   installed Horizons option files too and set `new_opt = opt in options` (staged in this run) only. My civics are
   right: adding a tech-less civic to a live category would be the real fault (trap 2 / ENGINE_FACTS 6).
2. R11-LANG (`validate_r11.py` 836-883) mixes grids and values: live rungs are placed by `gx` (today's grid: Academies
   65) while round-11 techs use the plan's `x_new` (new grid: Standard Languages 69, Encyclopedism 70), and live rungs
   are judged with their INSTALLED decision-1 values, not decision 6.4's table. Standard Tongue passes only by that
   accident (it is judged as coming after Academies). On the new grid with installed values it would fail
   (Academies 26/28 after Standard Tongue 28/29) - correctly, until the install engineer applies 6.4. Fix: use `x_new`
   of `weave\grid_after.tsv` for live techs and decision 6.4's values for the existing rungs (as `verify_ie.py` does).
   My verifier is the right judge of the ladder today.

## Sources (fact check: `content\r11\research\factfetch\`, one helper call; summary below when it lands)

- Habitat Guarantee: Biosphere 2 (first closure 26 Sep 1991, eight people, two years; oxygen about 20.9 -> 14.5
  percent; oxygen injected January 1993).
- Bretton Woods: conference 1-22 July 1944, 44 Allied nations, Mount Washington Hotel; IMF and IBRD; dollar at 35 dollars
  an ounce; convertibility suspended 15 August 1971.
- Craft Collegia: Plutarch, Numa 17 (the eight crafts); Lanuvium inscription AD 136 (collegium of Diana and Antinous);
  Pliny, Letters 10.33-34 (Trajan refuses a fire brigade of 150 at Nicomedia).
- Teleoperated Labor: Goertz, Argonne master-slave manipulators (late 1940s); Lunokhod 1 (landed 17 Nov 1970, about ten
  months of driving); Operation Lindbergh (7 Sep 2001, New York -> Strasbourg).
- Assisted Passage: Wakefield, A Letter from Sydney (1829, Newgate); South Australia 1836; Assisted Passage Migration
  Scheme 1945-72, ten pounds, over a million migrants.
- Points-Based Immigration: Immigration and Nationality Act 1965; Canada's points system 1967; Australia later (year not
  stated in the text).
- Catch Quotas: maximum sustainable yield; 200-nautical-mile zones from the 1970s, UNCLOS 1982; Canadian cod moratorium
  2 July 1992; ITQs New Zealand 1986, Iceland 1990.
- Producer Responsibility: Lindhqvist 1990 (Swedish Ministry of the Environment); German Packaging Ordinance 1991; EU
  ELV Directive 2000, WEEE Directive 2002.
- Proxeny: Menekrates epitaph, Corcyra, about 600 BC; Kimon proxenos of Sparta (Plutarch, Cimon); proxeny decrees.
- Porto Franco: Leggi Livornine 1591 / 1593 (Ferdinando I de' Medici); Singapore 1819 (Raffles); Hong Kong 1841.
- Habeas Corpus: Magna Carta cl. 39 (1215); Habeas Corpus Act 1679; US Constitution art. I sec. 9; Lincoln 1861, Ex parte
  Merryman (Taney).
- Intergenerational Justice: Oposa v. Factoran (Philippines 1993); Colombian Supreme Court, Amazon as subject of rights
  (April 2018); German Federal Constitutional Court, climate order (March 2021, published April 2021).
- Spirit of Adventure: Everest 1953; Trieste, Challenger Deep 1960; IGY 1 Jul 1957 - 31 Dec 1958, 67 countries;
  Antarctic Treaty 1959; Devon Island Mars analogue station 2000; Mars-500 (2010-11, 520 days, six men, Moscow).
- Language rungs: the facts are the Tongue thread's, verified by RL (`staging\RL\notes_RL.md` section 3,
  `staging\RL\_work\factcheck_RL.md`): Hunminjeongeum 1446 (28 letters), Nebrija 1492, Villers-Cotterets 1539, Crusca
  1612, Johnson 1755; Schleyer / Volapuk 1879, Zamenhof 1887, Boulogne 1905, League of Nations report 1922, Ogden 1930
  (850 words); Weaver memo July 1949, Georgetown-IBM 7 Jan 1954, ALPAC 1966, METEO 1977, Transformer 2017; von Frisch
  (Nobel 1973), Payne and McVay 1971, Seyfarth / Cheney / Marler 1980, sperm-whale codas 2024; Pitcairn 1790 (Pitkern),
  Tristan da Cunha 1816, Harrington et al. JASA 2019 (Antarctic accent), Earth-Mars light time 3-22 minutes.
