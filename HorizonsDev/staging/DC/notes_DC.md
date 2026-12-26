# Batch DC - notes (round 8 "Crescendo": the Concord, an assembly of the whole Solar System)

Author `r8-dc`, 2026-11-15. Guide sections 1-3, 5 (5.1, 5.2 Concord rows, 5.3, 5.6); ENGINE_FACTS_R8_ENDGAME 1-4, 8a-8d,
10; notes_DA section 4; DECISIONS_R8. `SRC` = `HZ\engine\c2c\Sources`.

## 1. Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_DC_CIV4BuildingInfos.xml` | 18 buildings: the helper (General Assembly of Sol), 5 stations, 8 ordinary, 3 World Wonders of the road, the Epilogue's reward |
| `Modules\Horizons\Horizons_DC_CIV4VoteSourceInfos.xml` | `DIPLOVOTE_HZ_SOL_ASSEMBLY` (template 8c) |
| `Modules\Horizons\Horizons_DC_CIV4VoteInfo.xml` | `VOTE_HZ_FIRST_SPEAKER` (the one secretary vote) + six Charter articles `VOTE_HZ_CHARTER_*`; no `bVictory` |
| `Modules\Horizons\Horizons_DC_CIV4ProjectInfo.xml` | the treaty chain, three team projects `PROJECT_HZ_DC_*` |
| `Modules\Horizons\Horizons_DC_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml` | 6 chronicle events + `EVENTTRIGGER_HZ_DC_EPILOGUE` |
| `Modules\Horizons\Horizons_DC_CIV4NewConceptInfos.xml` | `CONCEPT_HZ_DC_CONCORD` "Destiny of the Concord", `CONCEPT_HZ_DC_CONCORD_ROAD` "The Road to the Concord" (PD's exact file shape: XSD-validated) |
| `XML\GameText\Modules\Horizons\Horizons_DC_CIV4GameText.xml` | 129 keys, the four technologies' texts included |
| `techs_DC.tsv`, `art_DC.tsv` | 4 technology rows; 41 art rows (4 tech icons, 18 building icons, 7 wonder splashes, 3 x icon + splash for projects, 7 event pictures) |
| `_work\gen_dc.py` | the ONE table; writes everything above. Element order is read from the live schemas at run time |
| `_work\verify_dc.py` | the batch's checker (reads the generated XML with a real parser) |
| `_work\selftest_dc.py` | damages a temporary copy in 19 ways; each must be caught by verify_dc |

Run order: `python _work\gen_dc.py [--table]` -> `python _work\verify_dc.py` -> `python _work\selftest_dc.py` ->
`python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\DC`.

## 2. What was made

| name | class | technology | cost | effect |
|---|---|---|---|---|
| General Assembly of Sol | WW (helper, vote source) | Weighted Representation | 50,430 | founds the General Assembly of Sol (its builder is always a candidate); +60 culture, +40 espionage, 3 Envoy slots, Great Statesman 3; +5 culture +5 espionage on every Habitat Legation; Earth, city larger than 40 while it is built |
| School of Interplanetary Envoys | NW, station 1 | Commons Governance (CD) | 9,310 | +20 culture, +20 espionage, 4 Envoy slots, Great Statesman 2; +5 espionage per Habitat Legation, +5 culture per Envoys' Quarter; needs capstones SEAL and ALTAR (x1, no scaling) |
| First Speaker of Sol | marker, station 2 | - | -1 | +50 culture, 2 Envoy slots (capital) |
| The Charter of Sol | marker, station 3 | - | -1 | +2 trade routes, +50 gold, +25 culture (capital) |
| Open Skies | marker, station 4 | - | -1 | +25 percent foreign trade routes, +25 culture, +25 espionage (capital) |
| The Concord of Sol | finale WW, station 5 | Perpetual Peace | 150,000 | golden age, +3 happiness everywhere, -50 percent war weariness, +10 percent gold and +25 percent culture everywhere, +500 culture, 3 free Great Statesmen; needs stations 1-4 (x1, no scaling); every Sol map category |
| Habitat Legation | ordinary | Weighted Representation | 8,405 | +10 culture, +15 espionage, +15 percent foreign trade, 2 Envoy slots; space |
| Constituency Office | ordinary | Weighted Representation | 8,405 | happiness = 5 percent of population, +5 culture; space |
| Verification Inspectorate | ordinary | Verification Regimes | 8,755 | +25 percent espionage defence, +20 espionage, +10 research; space |
| Trajectory Monitoring Station | ordinary | Verification Regimes | 8,755 | +25 research, +10 espionage, +2 sight; space |
| Light Rights Registry | ordinary | Stellar Commons | 10,155 | +25 gold, +2 happiness, +1 trade route; space |
| Commons Dividend Office | ordinary | Stellar Commons | 10,155 | +3 happiness, +5 percent gold; Earth |
| Truce Observer Post | ordinary | Perpetual Peace | 10,155 | -25 percent war weariness, +1 happiness, +15 espionage; space |
| Envoys' Quarter | ordinary | Perpetual Peace | 10,155 | +25 culture, +15 gold, +1 trade route, +20 percent foreign trade, 3 Envoy slots; space, beside a Habitat Legation |
| Interplanetary Monitoring System | WW | Verification Regimes | 52,530 | +0.5 research and +0.5 espionage per citizen, +30 culture, free Great Spy; +15 research +10 espionage per Trajectory Monitoring Station, +15 espionage per Verification Inspectorate; deep space, beside a Trajectory Monitoring Station |
| Solar Commons Authority | WW | Stellar Commons | 60,930 | +1 trade route in every city, +40 culture, Great Merchant 2; +15 gold per Light Rights Registry, +10 gold +5 culture per Commons Dividend Office; Earth, beside a Commons Dividend Office |
| Ploughshare Foundry | WW | Perpetual Peace | 60,930 | +0.5 production per citizen, -25 percent war weariness everywhere, -25 percent military production in its city, free Great Engineer; +10 culture per Truce Observer Post; space, city larger than 60 while it is built |
| The Long Peace | event-only (Epilogue) | - | -1 | +2 happiness, +1 trade route, +10 percent gold and research, +25 percent culture in every city, -50 percent war weariness |
| Convention on Representation | project 1 | Weighted Representation | 67,240 | +1 happiness in every city (team) |
| Mutual Inspection Treaty | project 2 (needs 1) | Verification Regimes | 70,040 | -10 percent maintenance (team) |
| Treaty of Perpetual Peace | project 3 (needs 2) | Perpetual Peace | 81,240 | +2 happiness in every city of every civilization |

Votes of `DIPLOVOTE_HZ_SOL_ASSEMBLY` (interval 5, no free specialist, no civic, no religion yields):

| vote | threshold | effect flag |
|---|---|---|
| `VOTE_HZ_FIRST_SPEAKER` | 51 | `bSecretaryGeneral` |
| `VOTE_HZ_CHARTER_NAVIGATION` Freedom of Navigation | 51 | `bOpenBorders` |
| `VOTE_HZ_CHARTER_CUSTOMS_UNION` Customs Union of Sol | 51 | `bFreeTrade` |
| `VOTE_HZ_CHARTER_TRANSIT` Universal Transit | 51 | `iTradeRoutes 1` |
| `VOTE_HZ_CHARTER_NUCLEAR_FREE` A Solar System Free of Nuclear Weapons | 51 | `bNoNukes` |
| `VOTE_HZ_CHARTER_COMMON_DEFENCE` Common Defence | 62 | `bDefensivePact` |
| `VOTE_HZ_CHARTER_COMMON_HERITAGE` Common Heritage of Sol | 51 | `ForceCivics CIVIC_HZ_SOL_COMMONS` (batch VB) |

Events (all `iWeight -1`, not recurring, `bPickCity`, `BuildingsRequired` one DC building, `WorldNewsTexts` for
rivals, no PythonCanDo, three free positive choices each with at least one without gold, culture or technology):
Assembly convenes (great moment 1), First Envoys (station 1), Speaker elected (2), Charter ratified (3), Open Skies
(4), The Last Warhead (great moment 2: the Ploughshare Foundry), and the Epilogue (the finale; one choice that grants
The Long Peace through `Building` + `iBuildingChange 1`). Gold 40,000-60,000 with `bGameSpeedScale` (EV's Stellar
range), culture 20,000-25,000, happy turns 10-20, one free Great Statesman / Great Engineer specialist, permanent
commerce on the station in the picked city (`BuildingExtraCommerces` with `bPickCity` is city-local, EV fact 1).

## 3. Decisions

1. **Display name of `BUILDING_HZ_SOL_ASSEMBLY`: "General Assembly of Sol".** "Sol Assembly" is an EXACT clash
   (`names_r8.py` ignores a leading "The") with the live FutureBuildings National Wonder `BUILDING_SOL_ASSEMBLY` "The
   Sol Assembly" (Colony Governance, x154), whose pedia describes the same kind of body. The vote source takes the
   building's name as the UN does (`Description` = `TXT_KEY_BUILDING_HZ_SOL_ASSEMBLY`). Batch DA's victory text says
   "the elected head of the Sol Assembly" - reads naturally, but DA may want "General Assembly of Sol" there.
2. **Technologies of the helper and the wonders.** The Assembly sits on Weighted Representation (x151, the plan's
   own note: an assembly of worlds cannot sit without such a rule); the live NW "The Sol Assembly" comes later (x154),
   so the two are not chained. Station 1 on Commons Governance as guide 5.2 fixes it.
3. **First Speaker threshold 51** (a majority of ALL possible votes, `getVoteRequired`), between the UN's 40 and route
   B's suggested 75: a large civilization needs some goodwill, a small one a great deal. Charter articles 51 (the UN's
   resolutions), Common Defence 62 (the Pope's and Vienna's pact votes).
4. **`FreeSpecialist NONE`**: `CvCity::processVoteSourceBonus` (CvCity.cpp 14995-15012) gives the source's free
   specialist to EVERY city of every loyal member - 161 free specialists in the player's game. verify_dc warns on it.
5. **Space house rules**: every building with a space category has `iHurryCostModifier 10000` (the finale too);
   Earth-only buildings 100. Costs strictly by the cost table at `cost_col` (124 / 125 / 129; station 1 at 109),
   x1 / x2 / x6 / x8; finale 150,000. Per-citizen effects are 50 (half the round-3 standard of 100) - DECISIONS 8.
6. **Great people in space**: space wonders give free great SPECIALISTS (AO's rule: great-person units are Earth-only);
   Earth wonders give `GreatPeopleUnitType` points.
7. **Projects are team projects** (`iMaxTeamInstances 1`) so every civilization on the road can sign its treaties;
   each carries exactly one effect from ENDGAME 4b. Map categories Earth + both orbital ones. `Strategy` is read for
   every info by `CvInfoBase::read` (CvInfos.cpp 179) - the round-7 tool's "not used by any live ProjectInfo" is only
   its whitelist; `iWorldHappiness` is read by `CvProjectInfo::read` (CvInfos.cpp 17068).
8. **Markers carry modest effects** (they are kept for good once granted); the reward of the Epilogue is the strong
   one. The reward lists every Sol category (`changeHasBuilding` from an event does not check them, CvCity.cpp
   18740-18747, but the list keeps the help screen honest).
9. **Pedias do not depend on arrows** (DECISIONS 6): no "leads to" in technology strategies; where a pedia names a
   later technology it says why the world needs the idea, not where the tree draws it.
10. **The forced civic**: texts say that Common Heritage, while it holds, replaces the Foreign Affairs civic of EVERY
    civilization, member or not - `CvPlayer::canDoCivics` asks the game-wide `isForceCivicOption` (CvPlayer.cpp
    8553-8555, CvGame.cpp 5057-5075).
11. **Facts dropped because they could not be verified now** (web search exhausted, DECISIONS 9): California's Solar
    Shade Control Act (1978) and the date 16 September 2009 for the Montreal Protocol's universal ratification; the
    texts say only what Wikipedia's pages state ("first universally ratified treaty in UN history").
12. **Art defines** (after the review, `content\r8\review\REVIEW_DC.md`): the Assembly's splash define is
    `ART_DEF_MOVIE_HZ_SOL_ASSEMBLY_DC` - `ART_DEF_MOVIE_HZ_SOL_ASSEMBLY` is already the live splash of FutureBuildings'
    "The Sol Assembly" (`Assets\Modules\Horizons\Horizons_CIV4ArtDefines_Movie.xml` 546), and the install tools give a
    round-8 define that an earlier item uses the suffix `_<BATCH>` (r8-tools-int, 2026-11-15); the art id stays
    `hz_sol_assembly`. `verify_dc.py` now refuses any DC art or movie define that exists in a live `*ArtDefines*.xml`.
    The reviewer set the projects' defines to `ART_DEF_MOVIE_HZ_DC_*` (what `art\build_art.py` makes) and the finale's
    `iConquestProb` to 0 (a captured finale is destroyed, as the other finales and the Dyson Swarm Coordinator).

## 4. Engine facts read (SRC)

* Secretary election: `CvGame::doVoteSelection` (CvGame.cpp 9463-9551): a session every `iVoteInterval` x speed
  percent / 100 turns; a secretary vote when `getSecretaryGeneralTimer <= 0`, then the timer is set to
  `DIPLO_VOTE_SECRETARY_GENERAL_INTERVAL` (4, GlobalDefines.xml 1124) and counted down one per session -> elections
  at the first session and every fifth session after; a failed election resets the timer to 0 (`doVoteResults`
  9455-9458) -> another election next session. Sessions without an election: the secretary proposes one resolution
  (human popup / `AI_chooseElection`).
* Candidates: `isTeamVoteEligible` (2757-2806): the builder (`bForceTeamVoteEligible`) plus full members with the most
  votes up to `TEAM_VOTE_MIN_CANDIDATES` 2. A team vote passes at `iPopulationThreshold` percent of ALL possible votes
  (`getVoteRequired` 2865-2868, `doVoteResults` 9307-9349). `getSecretaryGeneral` (2871-2908) returns the outcome of
  the source's secretary vote; without one it would return the building's owner (notes_DA 4).
* Resolutions: a passed yes/no vote stays YES (`isVotePassed` 5103-5112); it is offered again marked "passed" and is
  repealed if the new vote fails (`addVoteSelection` 9171-9183, `doVoteResults` 9408). Open borders / defensive pact
  articles are not offered once every pair of full members already has them (`isValidVoteSelection` 4156-4204);
  open borders need no war among voting members, a defensive pact `canSignDefensivePact` with every voting member
  (`CvPlayer::canDoResolution` 24073-24114).
* `PrereqAmountBuildings` counts the PLAYER's buildings (`CvPlayer::canConstruct` 6851-6862, 6916-6923).
* Event building grant: `CvCity::applyEvent` -> `changeHasBuilding` (CvCity.cpp 18740-18747), no map-category test;
  refused if the city already has the building (`canApplyEvent` 18544-18552).

## 5. For the coordinator / DA

1. **Team games**: HzCrescendo grants a marker in the capital of the first team member with a capital, but
   `PrereqAmountBuildings` counts per player. In a team of two, the member without the markers cannot build The Concord
   of Sol. Harmless in the player's game (one-player teams); DA may grant in the capital of the player who is most
   advanced on the road, or note it.
2. DA's victory pedia names the "Sol Assembly"; the in-game name is "General Assembly of Sol" (decision 1).
3. `validate_r8.py`: 2 errors, both the tools not knowing the install tools' `_<BATCH>` rule for a taken define
   (decision 12): `tools\hz_validate.py` 816 "MovieDefineTag must be ART_DEF_MOVIE_HZ_SOL_ASSEMBLY" and R8-A1 "no splash
   row hz_sol_assembly_dc" (the art build keeps the id `hz_sol_assembly`); 1 warning, the finale's `iConquestProb 0`
   (deliberate, review finding 1). The round-7 `tools\hz_validate.py` alone reports 43 errors, all of them round-8
   Types it does not know
   (`DIPLOVOTE_HZ_SOL_ASSEMBLY`, `VICTORY_HZ_CONCORD`, `SPECIALIST_HZ_ENVOY`, plan technologies) and its whitelist
   (project `Strategy`, `iWorldHappiness`: both read by the DLL, decision 7).
4. Game tests wanted (ENDGAME 9): D1 (module vote source loads, `isDiploVote` after the Assembly), D3 (Speaker:
   `getSecretaryGeneral` = winner), the Common Heritage article switching every player's Foreign Affairs civic, P1
   (project chain), the Epilogue granting The Long Peace in a space city.

## 6. Sources of the facts in the texts (fetched 2026-11-15)

Technologies
* Weighted Representation: Connecticut (Sherman) Compromise adopted 16 July 1787, 5-4 with Massachusetts divided, Senate
  equal / House by population (en.wikipedia.org/wiki/Connecticut_Compromise); Penrose, "The Elementary Statistics of
  Majority Voting", J. Royal Statistical Society 109 (1946), square-root weights (en.wikipedia.org/wiki/Penrose_square_root_law);
  Jagiellonian compromise, Slomczynski and Zyczkowski 2004, Jagiellonian University, for the Council of the EU
  (en.wikipedia.org/wiki/Jagiellonian_compromise); Treaty of Lisbon signed 13 December 2007, in force 1 December 2009
  (en.wikipedia.org/wiki/Treaty_of_Lisbon). **Quote**: TEU Article 14(2), first subparagraph, third sentence, verbatim
  (legislation.gov.uk/eut/teu/article/14/data.htm?view=plain).
* Verification Regimes: IAEA statute in force 29 July 1957, Atoms for Peace address 1953, safeguards verify state
  declarations (en.wikipedia.org/wiki/International_Atomic_Energy_Agency); Treaty on Open Skies signed Helsinki 24 March
  1992 (en.wikipedia.org/wiki/Treaty_on_Open_Skies); CTBT opened for signature 24 September 1996, not in force
  (en.wikipedia.org/wiki/Comprehensive_Nuclear-Test-Ban_Treaty); IMS 321 stations + 16 labs, North Korean tests 2006,
  2009, 2013 (en.wikipedia.org/wiki/International_Monitoring_System); Sagan and Ostro, "Dangers of asteroid deflection",
  Nature 368, 501 (1994), doi 10.1038/368501a0. **Quote**: "Trust, but verify." - Russian proverb ("doveryai, no
  proveryai"), used by Reagan at the INF signing, 8 December 1987 (en.wikipedia.org/wiki/Trust,_but_verify).
* Stellar Commons: Pardo, Malta's first Permanent Representative, First Committee 1 November 1967
  (en.wikipedia.org/wiki/Arvid_Pardo); UNCLOS signed Montego Bay 10 December 1982, in force 16 November 1994
  (en.wikipedia.org/wiki/United_Nations_Convention_on_the_Law_of_the_Sea); ISA first meeting Kingston 16 November 1994,
  the Enterprise (en.wikipedia.org/wiki/International_Seabed_Authority); Moon Agreement 1979, Art. 11 (VB's source:
  en.wikipedia.org/wiki/Moon_Treaty); Prescription Act 1832 s.3, twenty years
  (en.wikipedia.org/wiki/Prescription_Act_1832); "Ancient Lights" signs in London (en.wikipedia.org/wiki/Ancient_lights).
  **Quote**: UNCLOS Article 136, verbatim (un.org/depts/los/convention_agreements/texts/unclos/part112.htm).
* Perpetual Peace: Kant 1795, the preliminary and definitive articles
  (en.wikipedia.org/wiki/Perpetual_Peace:_A_Philosophical_Sketch); Concert of Europe from the Congress of Vienna,
  ended by 1914 (en.wikipedia.org/wiki/Concert_of_Europe); Montreal Protocol agreed 1987, "first universally ratified
  treaty" in UN history (en.wikipedia.org/wiki/Montreal_Protocol). **Quote**: Second Definitive Article in M. Campbell
  Smith's translation (1903) as given by Wikipedia; the "extend gradually over all states" passage used in the finale and
  the Epilogue is verbatim in the same translation (gutenberg.org/files/50922/50922-h/50922-h.htm).

Buildings, projects, events
* General Assembly: first session 10 January 1946, Methodist Central Hall, London, 51 nations, one vote each
  (en.wikipedia.org/wiki/United_Nations_General_Assembly); plenipotentiaries had full powers because envoys could not
  consult home (en.wikipedia.org/wiki/Plenipotentiary).
* School of Interplanetary Envoys: Pontifical Academy for Noble Ecclesiastics, Rome 1701, trains the Holy See's
  diplomats (en.wikipedia.org/wiki/Pontifical_Ecclesiastical_Academy); Oriental Academy founded by Maria Theresa 1 January
  1754, Consular Academy, refounded 1964 as the Diplomatic Academy (en.wikipedia.org/wiki/Diplomatic_Academy_of_Vienna).
  Jupiter is at least about 33 light-minutes from Earth (known: 588 million km at closest).
* First Speaker of Sol: Thomas Hungerford 1377, the dragging custom and its reason
  (en.wikipedia.org/wiki/Speaker_of_the_House_of_Commons_(United_Kingdom)).
* The Charter of Sol: UN Charter signed San Francisco 26 June 1945, in force 24 October, preamble "We the peoples of the
  United Nations" (en.wikipedia.org/wiki/Charter_of_the_United_Nations).
* Open Skies: Eisenhower's 1955 Geneva proposal, Helsinki 1992, Baker and 23 other states, US out 2020, Russia 2021
  (en.wikipedia.org/wiki/Treaty_on_Open_Skies); the Soviet refusal of 1955 (known).
* Habitat Legation: legations, ministers, last ones the Baltic legations 1991 (en.wikipedia.org/wiki/Legation); Vienna
  Convention on Diplomatic Relations 1961, Art. 22 inviolable premises
  (en.wikipedia.org/wiki/Vienna_Convention_on_Diplomatic_Relations).
* Constituency Office: Burke, Speech to the Electors of Bristol, 3 November 1774, paraphrased
  (en.wikiquote.org/wiki/Edmund_Burke).
* Verification Inspectorate and Mutual Inspection Treaty: INF Treaty signed 8 December 1987 at the White House, 2,692
  missiles destroyed by 1 June 1991, on-site inspections (en.wikipedia.org/wiki/Intermediate-Range_Nuclear_Forces_Treaty);
  Gorbachev's reply "You repeat that at every meeting" (en.wikipedia.org/wiki/Trust,_but_verify).
* Trajectory Monitoring Station: IMS as above; US Space Surveillance Network, objects about 10 cm
  (en.wikipedia.org/wiki/Space_Surveillance_Network).
* Interplanetary Monitoring System: IMS station counts 170 / 11 / 60 / 80 + 16 labs, IDC Vienna, Chelyabinsk 2013
  infrasound (en.wikipedia.org/wiki/International_Monitoring_System).
* Light Rights Registry: Prescription Act and Ancient Lights as above.
* Commons Dividend Office: Alaska Permanent Fund 1976 (constitution Art. 9 s.15), first dividend 1982, equal to every
  qualified resident (en.wikipedia.org/wiki/Alaska_Permanent_Fund).
* Solar Commons Authority: ISA as above.
* Truce Observer Post: UNTSO founded 29 May 1948, first UN peacekeeping operation, still active
  (en.wikipedia.org/wiki/United_Nations_Truce_Supervision_Organization). Envoys' Quarter: Embassy Row (Massachusetts
  Avenue, Washington) and Islamabad's Diplomatic Enclave (known).
* Ploughshare Foundry and The Last Warhead: Megatons to Megawatts, agreement 1993, completed December 2013, 500 tonnes
  HEU, about 20,000 warheads, up to 10 percent of US electricity (en.wikipedia.org/wiki/Megatons_to_Megawatts_Program);
  Vuchetich's bronze, Soviet gift 1959 (en.wikipedia.org/wiki/Let_Us_Beat_Swords_into_Plowshares); its place in the UN
  garden in New York (known).
* Convention on Representation: as Weighted Representation. Treaty of Perpetual Peace: signed 24 January 1502, Henry VII
  and James IV, Margaret Tudor, broken 1513, Flodden 9 September 1513 (en.wikipedia.org/wiki/Treaty_of_Perpetual_Peace).
* The Long Peace: Gaddis, "The Long Peace: Elements of Stability in the Postwar International System", International
  Security 10(4), 1986 (en.wikipedia.org/wiki/Long_Peace).

## 7. Validation (last runs)

* `python _work\verify_dc.py`: `verify_dc: ERRORS 0   WARNINGS 0`.
* `python _work\selftest_dc.py`: `selftest_dc: 20 OK, 0 FAIL (19 cases + the undamaged copy)`.
* `python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\DC`: `ERRORS: 2   WARNINGS: 1` - the two errors are the
  validator not knowing the `_DC` define rule (section 5 item 3), the warning the finale's deliberate `iConquestProb 0`.
* `python HZ\content\r8\research\coordinator\names_r8.py --batch DC --mine DC --exact`: 0 clashes.

## 8. Revert

Delete `Assets\Modules\Horizons\Horizons_DC_*` and `Assets\XML\GameText\Modules\Horizons\Horizons_DC_CIV4GameText.xml`.
ENDGAME 1e says vote sources, votes and projects are remapped by Type in saves, which makes ADDING them save-safe;
loading a save made with them after a revert has not been tested.
