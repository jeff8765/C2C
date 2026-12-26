# Batch VA - fourteen civics in seven live categories (round 8 "Crescendo")

Author: agent r8-va, 2026-11-14/15. This file is assembled by `_work\verify_va.py --tables` from `_work\notes_VA.src.md`;
the two tables marked "generated" are rebuilt from the staged XML each time. Edit the source, not `notes_VA.md`.

## What is here

| file | content |
|---|---|
| `Modules\Horizons\Horizons_VA_CIV4CivicInfos.xml` | 14 civics: Government, Rule, Power, Military, Religion, Society, Justice - two each. No civic option file: every category is live (Justice is round 7's, installed) |
| `XML\GameText\Modules\Horizons\Horizons_VA_CIV4GameText.xml` | 44 keys: 14 x (name, pedia, strategy), one celebration message, one attitude reason |
| `art_VA.tsv` | 14 `icon` rows, ids `hz_civic_<name>` |
| `_work\gen_va.py` | the ONE table (every name, number, text, icon brief) and the writer of the three files above |
| `_work\verify_va.py` | the checker (reads the generated files, not the table); `--tables` writes the comparison tables and this file |
| `_work\live_va.py`, `explore_va.py`, `lookup_va.py` | read-only helpers: index of the live XML (rounds 1-7 included), dump of the live civics of the seven categories (`live_VA.txt`), look-ups (Rev tags, specialists, entries) |
| `_work\census.txt`, `live_VA.txt`, `compare_VA.txt`, `compare_VA.md`, `table_VA.txt` | the census of the core civics; the live civics of the seven categories; the full and the short comparison tables; the short table of the batch |

Every Type, display name, category and technology is the plan's (`content\r8\CIVICS_PLAN_R8.tsv`, rows VA); no
technology was changed. Two technologies are round-8 plan technologies (now in `TECH_PLAN_R8.tsv` round 8):
`TECH_HZ_E_GOVERNMENT` (Open Government) and `TECH_HZ_EXISTENTIAL_RISK_STUDIES` (Trustees of Posterity); the other
twelve are live, enabled core technologies of the stated era. No round-8 building, unit or specialist is named; every
type in every list is live (checker rule C).

## The 14 civics (generated)

F/P/C = food / production / commerce; G/R/C/E = gold / research / culture / espionage. Maintenance numbers above zero
are costs. Every civic has `iAnarchyLength` 1 (rule 2 below).

| category | civic | technology | era | upkeep | effect lines |
|---|---|---|---|---|---|
| Government | Futarchy | TECH_CYBERSOCIAL_INTEGRATION | Nanotech | Medium | C 8/7/0/0; maintenance +0/+10; WW +25; happy +2 (Futarchy Market) |
| Government | Demarchy | TECH_SOCIAL_CALCULUS | Transhuman | High | Y 0/-2/0; maintenance +10/+0; happy +3; AI weight 4; crime -8 |
| Rule | Open Government | TECH_HZ_E_GOVERNMENT | Information | Medium | C 0/3/0/-10; maintenance -10/+0; happy +1; AI weight 4; crime -6 |
| Rule | Polycentric Governance | TECH_COLONY_GOVERNANCE | Galactic | High | capital C -5/-5/-5/0; maintenance -15/-15; routes +1 |
| Power | Trustees of Posterity | TECH_HZ_EXISTENTIAL_RISK_STUDIES | Information | Medium | health +2; WW +20; military -15; AI weight 4; air_pollution -10, water_pollution -10 |
| Power | Franchise of Minds | TECH_SAPIENTROIDS | Transhuman | High | maintenance +0/+10; happy -1; GP +15; free 1 Scientist |
| Military | Deterrence | TECH_FISSION | Atomic | High | C -5/0/0/0; WW -25; XP +3; free military upkeep 25 |
| Military | Meaningful Human Control | TECH_ADVANCED_WARMACHINES | Transhuman | High | XP +5; military -10 |
| Religion | Interfaith Dialogue | TECH_GLOBALIZATION | Atomic | Medium | C 0/0/5/0; other religions happy +1; SR GP -10; state religion |
| Religion | Ecotheology | TECH_ENVIRONMENTAL_ECONOMICS | Nanotech | Medium | Y 0/-5/0; health +2; SR happy +1; AI weight 4; state religion; air_pollution -15, water_pollution -10 |
| Society | Morphological Freedom | TECH_TRANSHUMANISM | Transhuman | High | C 0/0/-5/0; happy +2; GP +15; food to grow -10% |
| Society | Plural Personhood | TECH_POSTHUMANISM | Galactic | Extreme | C 0/0/10/0; maintenance +0/+20; happy +1; 1 free specialist |
| Justice | Restorative Justice | TECH_COMPUTATIONAL_SOCIOLOGY | Information | Medium | C -3/0/0/0; maintenance +0/-5; anger -5%; AI weight 4; crime -5 |
| Justice | Cognitive Liberty | TECH_NEURON_ENGINEERING | Transhuman | High | C 0/6/0/-10; happy +2; AI weight 2; crime -2 |

## What each civic is for, and its price

Neighbours = the live civics (core and round 7) of the same category within two eras. The full lines of every
neighbour are in the comparison tables below and in `_work\live_VA.txt`.

* **Futarchy** (Government, Nanotech). Rich and shrewd: gold +8, research +7 and +2 happy in every city with the live
  Futarchy Market (a Nanotech building of the same technology, so the two belong together). Price: war weariness +25
  (markets price a losing war at once), city-count maintenance +10, medium upkeep. Between Liquid Democracy (culture,
  great people) and Gestalt Mind (research, espionage): neither has its gold. Upkeep MEDIUM, not the Nanotech HIGH:
  markets replace part of the bureaucracy, and with HIGH the AI's rating fell below every live neighbour (table).
* **Demarchy** (Government, Transhuman). Citizens chosen by lot: +3 happy, crime -8 (nobody knows whom to bribe).
  Price: production -2 (citizens serve on panels), distance maintenance +10 (panels sit in every place), high upkeep.
  Celebration message reuses round 7's live "We love the Assembly." (`TXT_KEY_CIVIC_HZ_WE_LOVE_ASSEMBLY`).
* **Open Government** (Rule, Information). Crime -6, +1 happy, research +3 (open data), distance maintenance -10.
  Price: espionage -10 (secrets are hard to keep), medium upkeep. Next to Subsidiarity (yields, cheap cities) it is the
  crime-and-trust choice.
* **Polycentric Governance** (Rule, Stellar). City-count and distance maintenance -15 each, +1 trade route per city
  (many centres trade and contract with each other). Price: capital gold, research and culture -5 each (a weaker
  capital), high upkeep. Against Phronesis (commerce, anger -25) and Polystate (city-count -50, war weariness +75) it is
  the moderate choice for a far-flung Solar System.
* **Trustees of Posterity** (Power, Information). +2 health, air and water pollution -10 each per turn per city.
  Price: military production -15 and war weariness +20 (war is hard to justify to an ombudsman for the unborn),
  medium upkeep. Single Party and Plutocracy, its neighbours, have nothing for health.
* **Franchise of Minds** (Power, Transhuman). One free Scientist in every city (synthetic citizens) and great people
  +15. Price: -1 happy (the born resent it), city-count maintenance +10 (every new mind must be tested for
  personhood), high upkeep. My first version had -2 happy; the AI's rating at the happiness limit then fell to -427 at
  40 cities, below the default (`compare_VA.txt`), so it is -1 with a maintenance price added.
* **Deterrence** (Military, Atomic). War weariness -25, +3 experience (forces on permanent alert), free military
  upkeep for 25 units per 100 citizens (the standing deterrent carried by the national budget; review finding 2,
  replacing my +20 production for Bomb Shelters and Bunkers, which left the civic dominated by round 7's Standing Army).
  Price: gold -5 in every city (the arsenal) and high upkeep. "Never attacks well" is expressed by what it lacks: no
  military production bonus, unlike Standing Army or Robotic. A first version had `iExpInBorderModifier` (experience
  at home); the AI values that tag only with a war plan (`CvPlayerAI.cpp:14214-14216`), so in peace it rated the civic
  below the default Militia - replaced.
* **Meaningful Human Control** (Military, Transhuman). +5 experience (trusted, trained soldiers), and goodwill:
  `iAttitudeShareMod` +1 (AIs that both run it like each other) and an AI that runs it is -2 toward any player who runs
  the live `CIVIC_AUTONOMOUS_SWARMS` (reason text "Your machines kill with no human hand on them"). Price: military
  production -10, high upkeep. Its neighbours Autonomous Swarms and Starfaring have more experience and production.
* **Interfaith Dialogue** (Religion, Atomic). Keeps a state religion (`bStateReligion`), every other religion in a city
  +1 happy, culture +5, `iAttitudeShareMod` +1. Price: -10 percent great-people rate in every city that has the state
  religion (all kinds of great people, `CvCity.cpp:7186-7195`, as the reviewer read; the plan's "weaker hold of the
  state faith"), medium upkeep. Different from round 7's Religious Toleration (great people, gold,
  research) by culture and goodwill, and from Secularism by keeping the state religion.
* **Ecotheology** (Religion, Nanotech). State religion, +2 health, +1 happy with the state religion, air pollution -15
  and water pollution -10 per turn per city. Price: production -5 (restraint), medium upkeep.
* **Morphological Freedom** (Society, Transhuman). Food to grow -10 percent, great people +15, +2 happy. Price: culture
  -5 (shared culture frays) and high upkeep (the clinics). Biological Castes (yields, great people -50) is its
  opposite.
* **Plural Personhood** (Society, Stellar). Culture +10, one free specialist of any kind in every city (the city
  chooses, `CvCity::totalFreeSpecialists`, `CvCity.cpp:5843-5850`), +1 happy. Price: extreme upkeep and city-count
  maintenance +20 ("an expensive state").
* **Restorative Justice** (Justice, Information). Crime -5, anger -5 percent of the citizens, city-count maintenance -5
  (cheaper than prisons). Price: gold -3 in every city (facilitators and conferences; review finding 3 - the same
  price as Rehabilitative Justice's), the weakest crime line of the late Justice civics (Rehabilitative -6, Predictive
  Policing and Synthetic Jurists -12: the plan's "weak against hardened crime") and medium upkeep. Kept apart from
  round 7's Rehabilitative Justice (education, flat happiness) by the anger line and the cheaper cities.
* **Cognitive Liberty** (Justice, Transhuman). +2 happy, research +6. Price: espionage -10 and a crime line of only -2
  (no help from mind-reading machines), high upkeep.

## House rules (as round 7's TV, where not said otherwise)

1. **Effect lines**: one tag that changes the game is one line; not counted: `Upkeep`, `iAnarchyLength`, `iAIWeight`,
   `Flavors`, `WeLoveTheKing`, the Revolution tags, `bStateReligion`. Every civic has 3 or 4 lines; maintenance is part
   of the price, counted beside them (checker: 0 warnings).
2. **Anarchy**: the coordinator's rule after round 7's stage 1 - a new civic takes the `iAnarchyLength` most common
   among the non-default live civics of its category. It is 1 in all seven (Government 11 x 1 / 1 x 2; Rule 8 x 1 /
   3 x 2 / 2 x 3 / 1 x 4; Power 8 x 1 / 2 x 3; Military 4 x 1 / 3 x 2; Religion 8 x 1 / 1 x 2; Society 9 x 1 / 3 x 2;
   Justice, which has no core civic, its round-7 civics 7 x 1 / 2 x 2; read from `_work\live_VA.txt`). Checker rule L
   computes it from the live XML (civics on disabled technologies left out).
3. **`iAIWeight`** only on civics with a property line, 2 to 4 (the AI cannot see properties): Demarchy 4, Open
   Government 4, Trustees 4, Ecotheology 4, Restorative Justice 4, Cognitive Liberty 2 (its crime line is small). Per
   city, so it scales; all well below round 7's 10.
4. **Upkeep**: HIGH as the late live civics, EXTREME for Plural Personhood (the "expensive state"), MEDIUM where the
   institution is cheap by its nature or the AI's rating needed it (Futarchy, Open Government, Trustees, Interfaith,
   Ecotheology, Restorative Justice - listed by the checker as notes against the per-era table).
5. **Revolution tags** copied in kind from a similar live civic (inert in the player's game): Futarchy and Franchise
   carry `bCanDoElection` (elected bodies), Demarchy does not (no elections). Justice civics none, as round 7's.
6. **Flavours**: one to two, each matching an effect, values 1 to 5.
7. **Celebration messages**: both Government civics have one, as every live Government civic: Futarchy a new key ("We
   love the Market."), Demarchy round 7's live Assembly key.
8. **Ranges**: the round-7 whitelist ranges hold, one widened in `verify_va.py`: `iStateReligionGreatPeopleRateModifier`
   may be negative down to -20, the live value of Antireligion (`CIV4CivicInfos.xml`, `CIVIC_ANTIRELIGION`).

## Engine facts I read beyond ENGINE_FACTS_R7_CIVIC.md

All in `HorizonsDev\engine\c2c\Sources`; read, not run.

1. `iFreeSpecialist` of a civic is added to every city's free specialists (`CvCity::totalFreeSpecialists`,
   `CvCity.cpp:5843-5850`: city + area + player), which the city fills with specialists of its choice; the AI rates it
   12 per city (`CvPlayerAI.cpp:14233`).
2. `iExpInBorderModifier` is rated by the AI only while it plans a war (`CvPlayerAI.cpp:14214-14216`).
3. `iAttitudeShareMod`: +3 per point in the AI's rating (`CvPlayerAI.cpp:13631-13642`); attitude between two players
   who run the same civic (`CvPlayerAI.cpp:26953-26960`).
4. `iStateReligionGreatPeopleRateModifier` enters the AI's state-religion value (`CvPlayerAI.cpp:15013-15014`).
5. The live Futarchy Market (`BUILDING_FUTARCHY_MARKET`, `Regular_CIV4BuildingInfos.xml`) is on
   `TECH_CYBERSOCIAL_INTEGRATION`, needs an E-Stock Market and is Earth-only. `CIVIC_AUTONOMOUS_SWARMS` (Stellar) is
   live and enabled. (Deterrence no longer names Bomb Shelters and Bunker since the review.)
6. From the review (r8-rev-civics read it): `iStateReligionGreatPeopleRateModifier` changes the rate of ALL great
   people in every city with the state religion (`CvCity.cpp:7186-7195`); `iCivicPercentAnger` is a share of the
   population (`CvPlayer.cpp:8677-8685`, `CvCity.cpp:5715-5732`).

## Comparison tables (generated)

For every category: the live civics (core; "(r7)" = round 7, installed) whose technology lies within two eras of a new
civic, and the new ones, ordered by column of the live tree (`tech_tree_r8.tsv`; "~" = a round-8 technology, one
column right of its latest prerequisite). The two AI columns are a ROUGH copy of `AI_civicValue` (`ai_estimate()` in
`verify_va.py`) for a peaceful AI with 15 cities of 15 citizens in the Renaissance and 40 cities of 30 citizens in the
Transhuman era - first with happiness to spare, then with every city at its limit. It leaves out flavours, health,
attitude, the state-religion production lines and experience at home; good for "same league or not". Full dump with
four empire sizes: `_work\compare_VA.txt`.

### Government

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Anarchism | default | - | C -2/-2/-3/-3; capital C -3/-2/-3/-3; maintenance +35/+35 | -52 / -52 | -175 / -175 |
|  | 79 | Totalitarianism | Atomic | High | Y 1/5/2; C 1/5/-3/5; capital C 5/2/1/7; per specialist 0/0/0/1; maintenance +20/+15; happy -1; anger +20%; WW -20; GG +10; XP +2; military +20; draft 5; free civilian upkeep 30; corporations +20; unlimited Spy; happy +1..+4 (Intelligence Agency and 7 more) | 157 / -238 | -875 / -2075 |
|  | 103 | Liquid Democracy (r7) | Information | High | C 0/5/7/-5; maintenance +0/+10; anger -10%; WW +30; GP +20; AI weight 10 | 246 / 471 | 531 / 1539 |
|  | 104 | Technocracy | Information | High | Y 5/6/2; C 5/5/-3/5; per specialist 0/1/0/0; maintenance +15/+10; GP -10; corporations +10; free 2 Scientist, 2 Engineer; happy +5 (Telescreen); specialist commerce percent (Scientist and 1 more) | 1175 / 1508 | 3467 / 4355 |
| new | 121 | **Futarchy** | Nanotech | Medium | C 8/7/0/0; maintenance +0/+10; WW +25; happy +2 (Futarchy Market) | 132 / 294 | 286 / 718 |
| new | 125 | **Demarchy** | Transhuman | High | Y 0/-2/0; maintenance +10/+0; happy +3; AI weight 4; crime -8 | 57 / 435 | 27 / 1035 |
|  | 131 | Gestalt Mind | Transhuman | Medium | Y 3/5/5; C 0/10/0/10; per specialist 0/1/0/0; maintenance +10/+15; happy +1; WW +25; GP +25; workers +20; routes +1; unit upkeep +10%; corporations +7; production +20 (Network Node) | -58 / 104 | -195 / 237 |
|  | 143 | Gerontocracy | Galactic | High | Y 0/10/5; C 0/3/3; per specialist 0/0/5; maintenance +25/+20; health +2; XP +2; military +20; free military upkeep 20; unit upkeep +10%; corporations +10; unlimited Noble | -123 / -123 | -143 / -143 |
|  | 145 | Sol Federation | Galactic | High | Y 0/15/5; capital Y 0/0/15; C 5/10/10/5; capital C 0/20/0/0; maintenance +15/+15; happy +8; GG +35; military +10; workers +25; routes +2 | 786 / 1236 | 1472 / 2672 |
|  | 145 | Sol Imperium | Galactic | Extreme | Y 0/20/0; C 5/0/-10/25; per specialist 0/0/0/1; maintenance +25/+25; happy -3; WW -50; XP +3; military +15; workers +5; draft 5; corporations +10; unlimited Spy | 214 / -164 | 575 / -433 |

### Rule

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Obedience | default | - | capital C -2/-2/-2/0; maintenance +10/+0 | 72 / 72 | 191 / 191 |
|  | 79 | Martial Law | Atomic | High | Y 2/5/0; trade Y 2/2/1; C 0/3/-3/7; maintenance +20/+20; happy -2; largest cities -1; anger +75%; happy per unit +1; WW +5; military +20; workers +10; upgrades +5; food to grow -1%; draft 5 | -1486 / -1936 | -9400 / -10600 |
|  | 85 | Subsidiarity (r7) | Atomic | Medium | Y 4/4/4; maintenance -5/-15; military -15; happy +1 (Village Hall / Town Hall / City Council / Metropolitan Administration) | 288 / 370 | 722 / 938 |
| new | ~98 | **Open Government** | Information | Medium | C 0/3/0/-10; maintenance -10/+0; happy +1; AI weight 4; crime -6 | 152 / 314 | 352 / 784 |
|  | 112 | Grid | Nanotech | High | Y 0/5/0; C -5/0/-15/20; maintenance +10/+10; happy -1; largest cities -2; anger +10%; WW -15; workers +10; corporations +5 | -156 / -550 | -913 / -2080 |
|  | 112 | Polystate | Nanotech | Low | C 5/0/0/0; maintenance +0/-50; WW +75; military -30; production +20 (Nomad Skyscraper) | 163 / 163 | 421 / 421 |
|  | 123 | Machine Rule | Transhuman | High | Y -5/10/0; capital Y 0/5/0; C 0/0/-10/15; capital C 0/0/-5/10; maintenance +10/+10; workers +20; production +20 (Ai Investment / Ai Legal System / Ai Police Force / Ai Surveillance) | 83 / 83 | 32 / 32 |
|  | 124 | Mind Control | Transhuman | Extreme | happy -5; happy -5 (Factory Soylent Green / Materialization Complex); health -5..-4 (Factory Soylent Green / Materialization Complex); specialist commerce percent (Slaves) | -876 / -1326 | -2452 / -3652 |
|  | 139 | Societal Molding | Galactic | High | Y 0/5/0; C 10/-5/-5; happy -4; anger +10%; specialist commerce percent (Slaves) | -373 / -823 | -1714 / -2914 |
|  | 139 | Phronesis | Galactic | Extreme | Y 0/3/0; C 10/0/10/15; happy +1; anger -25% | 132 / 578 | 115 / 1315 |
| new | 139 | **Polycentric Governance** | Galactic | High | capital C -5/-5/-5/0; maintenance -15/-15; routes +1 | 110 / 110 | 205 / 205 |

### Power

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Strongman | default | - | trade Y 1/0/-2; C -4/-3/-2/0; capital C -4/-3/-3/0; maintenance +5/+5; GP -5; GG +5; military +5 | 60 / 60 | 99 / 99 |
|  | 79 | Single Party | Atomic | High | Y 1/2/2; C 1/0/-2/3; maintenance +15/+10; happy -1; WW -10; GP -10; free military upkeep 30; corporations +7 | 70 / -92 | 113 / -319 |
| new | ~110 | **Trustees of Posterity** | Information | Medium | health +2; WW +20; military -15; AI weight 4; air_pollution -10, water_pollution -10 | 119 / 119 | 256 / 256 |
|  | 113 | Plutocracy | Nanotech | High | C 5/2/0/-2; capital C 7/2/-1/2; maintenance +7/+10; happy -1; military +10; routes +2; corporations -3; hurry (Gold) | 99 / -63 | 127 / -305 |
| new | 128 | **Franchise of Minds** | Transhuman | High | maintenance +0/+10; happy -1; GP +15; free 1 Scientist | 212 / 50 | 439 / 7 |
|  | 141 | Protocol | Galactic | High | C 0/0/0/2; maintenance +0/+5; happy +1; WW +35; GP +20 | 55 / 217 | 25 / 457 |
|  | 146 | Computation | Galactic | Extreme | Y 0/10/0; C -5/5/-10/0; maintenance +5/+5; happy -1; WW -20; GP -10; routes +1; free military upkeep 45 | 145 / -17 | 233 / -199 |
|  | 149 | Ascendancy | Galactic | Extreme | Y 5/15/5; C 5/7/5/-10; maintenance -10/-10; happy +2; GP +20; routes +2; free military upkeep 45; crime -25 | 615 / 903 | 1506 / 2274 |

### Military

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Militia | default | - | capital Y -1/0/0; C -2/0/-2/0; capital C -2/0/-2/0; maintenance +10/+5; military -10; units built with food; happy +1 (Barracks / Garrison / Military Base) | 75 / 156 | 160 / 376 |
|  | 58 | Standing Army (r7) | Renaissance | High | C -4/0/0/0; WW -20; XP +5; military +15 | 190 / 190 | 821 / 821 |
|  | 59 | Voluntary | Renaissance | Medium | trade Y 0/0/2; C 0/3/3; GG +10; XP +7 | 445 / 445 | 1541 / 1541 |
|  | 65 | Mass Mobilization (r7) | Renaissance | Medium | Y -3/3/-3; GG +20; military +20; draft 5; AI weight -8 | 74 / 74 | -130 / -130 |
| new | 81 | **Deterrence** | Atomic | High | C -5/0/0/0; WW -25; XP +3; free military upkeep 25 | 140 / 140 | 565 / 565 |
|  | 108 | Robotic | Information | High | C 3/5/0; WW -20; production +20 (Walker Mech / Uav); production +20 (Robot) | 122 / 122 | 158 / 158 |
|  | 113 | Cloned | Nanotech | High | production +20 (Cyborg / Automatons); production +20 (Clones / Gun) | 85 / 85 | 35 / 35 |
| new | 129 | **Meaningful Human Control** | Transhuman | High | XP +5; military -10 | 207 / 207 | 859 / 859 |
|  | 140 | Autonomous Swarms | Galactic | High | happy -1; WW -25; XP +8; military +10; free military upkeep 25; production +20 (Robot) | 323 / 161 | 1461 / 1029 |
|  | 145 | Starfaring | Galactic | High | C 5/0/0; WW -20; XP +10; production +20 (Orbital Aircraft and 5 more) | 477 / 477 | 1883 / 1883 |

### Religion

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Irreligion | default | - | Y 0/-1/-1; C -1/-1/-2/-1; capital C -1/-1/-2/-1; SR GP -5 | 46 / 46 | 125 / 125 |
|  | 54 | Secularism | Renaissance | Medium | C 0/0/3; capital C 3/1/0/2; maintenance +10/+10; other religions happy +1; corporations +10 | 46 / 208 | 47 / 479 |
|  | 57 | Religious Toleration (r7) | Renaissance | High | C 4/2/0/0; maintenance +0/+10; GP +10; other religions happy +1; state religion | 74 / 236 | 72 / 504 |
|  | 76 | Antireligion | Industrial | High | C 0/1/-2; capital C 0/0/-2/5; health -1; WW -5; other religions happy -1; SR GP -20; no other religions spread; happy -2..+1 (Einsteins Laboratory / University Of Sankore); specialist commerce percent (Scientist) | 32 / -161 | 27 / -488 |
| new | 84 | **Interfaith Dialogue** | Atomic | Medium | C 0/0/5/0; other religions happy +1; SR GP -10; state religion | 83 / 245 | 157 / 589 |
| new | 119 | **Ecotheology** | Nanotech | Medium | Y 0/-5/0; health +2; SR happy +1; AI weight 4; state religion; air_pollution -15, water_pollution -10 | 50 / 164 | 74 / 376 |
|  | 125 | Neo-Syncretism | Transhuman | Low | C 2/3/2; GP +10; other religions happy +1 | 127 / 289 | 308 / 740 |
|  | 140 | Cosmic Enlightening | Galactic | High | C 0/5/0; capital C 10/0/0; WW -10; workers +10; SR happy +2; other religions happy -1; SR buildings +10; SR units +10; state religion; no other religions spread; unlimited Priest | 92 / 157 | 115 / 288 |
|  | 147 | Apotheosis | Galactic | Extreme | C 0/-20/0/5; WW -50; GP +20; GG +20; free military upkeep 30; SR happy +3; SR units +20; SR GP +30; state religion; no other religions spread; specialist commerce percent (Priest) | 174 / 471 | 173 / 965 |

### Society

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Primitive | default | - | C -5/-5/-5/-5; capital C -5/-3/-5/-3; maintenance +2/+2; health -2; food to grow +10%; happy -1..+1 (Worldview Slavery Active / Worldview Cannibalism Active / Effect Emancipation Proclamation) | -32 / -59 | -53 / -125 |
|  | 96 | Network Society (r7) | Information | High | C 0/5/-8/3; per specialist 0/1/0/0; maintenance -15/+0; routes +2; AI weight 8 | 270 / 270 | 659 / 659 |
|  | 113 | Corpor-Nation | Nanotech | High | Y 2/1/2; capital Y 0/3/4; trade Y 3/3/3; C 3/2/-5/4; maintenance +10/+10; anger +15%; health -1; workers +10; upgrades +5; corporations -10; happy -5..+1 (Worldview Cannibalism Active / Effect Emancipation Proclamation) | -44 / -435 | -1195 / -2395 |
| new | 128 | **Morphological Freedom** | Transhuman | High | C 0/0/-5/0; happy +2; GP +15; food to grow -10% | 82 / 370 | 76 / 844 |
|  | 129 | Biological Castes | Transhuman | High | Y 5/5/5; C 3/2/-50/3; per specialist 1/0/0/0; maintenance +10/+10; largest cities -1; GP -50; XP +3; improvement yields (Mine and 10 more) | 608 / 544 | 1802 / 1737 |
|  | 142 | Adapted Lineages | Galactic | High | Y 4/4/4; C 2/3/3/0; maintenance -10/-10; happy +1; health +3; GP +10 | 314 / 476 | 731 / 1163 |
| new | 143 | **Plural Personhood** | Galactic | Extreme | C 0/0/10/0; maintenance +0/+20; happy +1; 1 free specialist | 178 / 340 | 225 / 657 |
|  | 147 | Immaterial | Galactic | Extreme | Y 5/0/5; trade Y 0/0/5; C 5/5/0; maintenance -5/+0; routes +2; food to grow -25%; free civilian upkeep 30; no corporations | 413 / 413 | 887 / 887 |

### Justice

| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |
|---|---|---|---|---|---|---|---|
|  | - | Blood Feud (r7) | default | - | - | 90 / 90 | 240 / 240 |
|  | 73 | Penitentiaries (r7) | Industrial | High | Y 0/2/0; AI weight 8; health -1 (Jail); production +20 (Jail); crime -10 | 200 / 200 | 401 / 401 |
|  | 85 | Rehabilitative Justice (r7) | Atomic | High | C -3/0/0/0; happy +2; AI weight 6; crime -6, education +3 | 117 / 405 | 193 / 961 |
| new | 105 | **Restorative Justice** | Information | Medium | C -3/0/0/0; maintenance +0/-5; anger -5%; AI weight 4; crime -5 | 118 / 239 | 257 / 857 |
|  | 112 | Predictive Policing (r7) | Nanotech | High | C 0/0/-5/10; anger +5%; AI weight 4; free 2 Investigator; crime -12 | 440 / 318 | 969 / 369 |
|  | 118 | Synthetic Jurists (r7) | Nanotech | High | C 5/0/0/0; maintenance -10/-10; GP -10; AI weight 10; crime -12 | 232 / 232 | 512 / 512 |
| new | 123 | **Cognitive Liberty** | Transhuman | High | C 0/6/0/-10; happy +2; AI weight 2; crime -2 | 102 / 390 | 153 / 921 |

## Sources of the facts in the texts

Every fact below was checked on 2026-11-14/15 (web; the page named). Quotations are marked Q.

* **Futarchy** - R. Hanson, "Futarchy: Vote Values, But Bet Beliefs" (2000; Wikipedia "Futarchy"; published as "Shall
  We Vote on Values, But Bet on Beliefs?", J. Political Philosophy 2013, per the plan notes). Iowa Electronic Markets
  since 1988, closer than the polls 74 percent of the time over 964 polls (Berg, Nelson, Rietz 2008, iemweb.biz.uiowa.edu).
  Policy Analysis Market cancelled late July 2003 after Senators Wyden and Dorgan objected (Wikipedia "Policy Analysis
  Market"). The text paraphrases the slogan, no quotation marks.
* **Demarchy** - J. Burnheim, Is Democracy Possible? (Polity Press 1985; 2nd ed. Sydney University Press 2006):
  specialised bodies chosen by lot, statistically representative of those affected (Wikipedia "Is Democracy
  Possible?"); the word taken from Hayek, who used it in another sense (Hayek's "The Confusion of Language in Political
  Thought", IEA 1968, section VII "Demarchy and Democracy"; search results citing Law, Legislation and Liberty). Athens:
  council of 500 and most offices by lot, the kleroterion for jurors (standard; Aristotle, Constitution of the
  Athenians). British Columbia Citizens' Assembly on Electoral Reform 2004; Irish Citizens' Assembly 2016-18 before the
  2018 referendum on the Eighth Amendment (well documented; not re-fetched).
* **Open Government** - Sweden's Freedom of the Press Act 1766, the oldest freedom-of-information law (Wikipedia
  "Freedom of information laws by country"); Anders Chydenius, priest and Riksdag member born in Sotkamo, Finland, led
  the committee's work on it (Wikipedia "Anders Chydenius"). US FOIA signed 4 July 1966 by L. B. Johnson (Wikipedia).
  "Over 100 countries" have FOI laws (same FOI page). Open Government Partnership launched 20 September 2011 by Brazil,
  Indonesia, Mexico, Norway, the Philippines, South Africa, the UK and the US (Wikipedia "Open Government Partnership").
* **Polycentric Governance** - V. Ostrom, C. Tiebout, R. Warren, "The Organization of Government in Metropolitan Areas:
  A Theoretical Inquiry", APSR 55 (1961) 831-842; "polycentric connotes many centers of decision-making which are
  formally independent of each other" (V. Ostrom; Cambridge / Indiana DLC). Elinor Ostrom's police studies in
  Indianapolis, Chicago, St. Louis and others in the 1970s (search results, NCJRS 1974 paper); Governing the Commons
  1990; Nobel 2009 (Indiana University).
* **Trustees of Posterity** - Finland's Committee for the Future 1993, permanent 2000 (eduskunta.fi; Arter 2000). Knesset
  Commission for Future Generations set up 2001, one term to 2006 (fdsd.org; Cambridge chapter 2021). Hungary's
  commissioner from May 2008 (Sandor Fulop), from 2012 a deputy of the Commissioner for Fundamental Rights under the
  Fundamental Law (openarchive.tk.hu; ajbh.hu). Well-being of Future Generations (Wales) Act 2015, royal assent 29 April
  2015, commissioner from 2016 (legislation.gov.uk; futuregenerations.wales).
* **Franchise of Minds** - New Zealand women's suffrage 1893 (standard). European Parliament resolution "Civil Law Rules
  on Robotics", 16 February 2017, "electronic persons"; open letter of April 2018 signed by 156 experts from 14
  countries (Euronews 13 April 2018; RENFORCE blog). C. Shulman and N. Bostrom, "Sharing the World with Digital Minds"
  (2020 draft; in Rethinking Moral Status, OUP 2021), p. 15: "the creator of such duplicates might have to share their
  own voting power with the copies they create" (read in the PDF at nickbostrom.com) - paraphrased in the text.
* **Deterrence** - Q: "Thus far the chief purpose of our military establishment has been to win wars. From now on its
  chief purpose must be to avert them." Bernard Brodie, "Implications for Military Policy", in B. Brodie (ed.), The
  Absolute Weapon: Atomic Power and World Order (Harcourt, Brace 1946) (Air and Space Forces Magazine, June 2013; South
  Asian Voices). First Polaris deterrent patrol, USS George Washington, from 15 November 1960 (history.navy.mil).
  "MAD" coined by Donald Brennan of the Hudson Institute in 1962 (Wikipedia "Mutual assured destruction"). Swiss civil
  protection law of 4 October 1963: a shelter in every new dwelling or a levy (swissinfo.ch). Cuban crisis October 1962
  (standard).
* **Meaningful Human Control** - Petrov incident 26 September 1983: Oko reported one ICBM then four more; Lt Col
  Stanislav Petrov judged it false; sunlight on high-altitude clouds (Wikipedia "1983 Soviet nuclear false alarm
  incident"). "Meaningful human control" coined by the UK NGO Article 36 (UNIDIR paper; Article 36 2016 paper; its
  papers of November 2013). Campaign to Stop Killer Robots launched in London 22-23 April 2013 (article36.org,
  stopkillerrobots.org launch statement). CCW informal meeting of experts, Geneva, 13-16 May 2014 (article36.org).
  ICRC position of 12 May 2021: rule out unpredictable autonomous weapons and those that target humans (icrc.org).
* **Interfaith Dialogue** - World's Parliament of Religions, Chicago, opened 11 September 1893 with the World's
  Columbian Exposition; Vivekananda's address of 11 September, Q "Sisters and Brothers of America", applause (Belur
  Math; Art Institute of Chicago). World Council of Churches founded at Amsterdam in 1948 (standard). Nostra Aetate, 28
  October 1965: "rejects nothing that is true and holy in these religions"; "decries hatred, persecutions, displays of
  anti-Semitism" (Wikipedia "Nostra aetate"; the text says "deplored"). A Common Word, 13 October 2007, 138 Muslim
  signatories, love of God and love of neighbour (Wikipedia).
* **Ecotheology** - Lynn White Jr., "The Historical Roots of Our Ecologic Crisis", Science 155 (10 March 1967)
  1203-1207; "the Christian axiom that nature has no reason for existence save to serve man" and "I propose Francis as
  a patron saint for ecologists" (text at hettingern.people.cofc.edu) - both paraphrased, no quotation marks. John Paul
  II, Inter Sanctos, 29 November 1979: Francis patron of those who promote ecology (Franciscan summaries; AAS 71).
  Assisi Declarations, 29 September 1986, WWF's 25th anniversary, Buddhism, Christianity, Hinduism, Islam, Judaism
  (silene.ong, parliamentofreligions.org). Laudato si' 2015 (standard). Islamic Declaration on Global Climate Change,
  Istanbul, 17-18 August 2015 (Wikipedia; Islamic Relief). Church of England divested from thermal coal and tar sands,
  April 2015 (Climate Home News, 350.org).
* **Morphological Freedom** - Max More, "Technological Self-Transformation: Expanding Personal Extropy" (1993): "the
  ability to alter bodily form at will" through surgery, genetic engineering, nanotechnology, uploading (Wikipedia
  "Morphological freedom"); A. Sandberg, "Morphological Freedom - Why We not just Want it, but Need it" (2001), an
  extension of one's right to one's body (same page). EU Charter of Fundamental Rights, proclaimed at Nice in December
  2000, Article 3: integrity of the person, prohibition of eugenic practices (standard).
* **Plural Personhood** - Great Ape Project 1993, Paola Cavalieri and Peter Singer; Declaration on Great Apes: life,
  liberty, no torture (Wikipedia "Great Ape Project"). Cecilia: Third Court of Guarantees of Mendoza, 3 November 2016,
  "subject of non-human rights", moved to the Sorocaba sanctuary, Brazil, April 2017 (projetogap.org; MPI court
  document). Te Urewera Act 2014: the former national park a legal person (Tuhoe settlement); Te Awa Tupua (Whanganui
  River Claims Settlement) Act 2017, assent 20 March 2017, s. 14 legal person, Te Pou Tupua of two (one Crown, one
  Whanganui iwi) (legislation.govt.nz; uni.oslomet.no). Corporations as legal persons (standard).
* **Restorative Justice** - Elmira case 1974: two young men vandalised property of 22 victims; probation officer Mark
  Yantzi (Mennonite Central Committee volunteer) proposed meetings with the victims; Judge Gordon McConnell in Kitchener
  agreed; restitution; first Victim Offender Reconciliation Program (University of Waterloo, Mennonite Archives; CTV
  Kitchener 2024). New Zealand Children, Young Persons, and Their Families Act 1989, family group conferences, after
  Maori calls for self-determination over their children (MSD Te Haoranga; restorativejustice.org). Corrected at the
  review: most youth offending is settled by the police with warnings or alternative action (Wikipedia "Youth justice
  in New Zealand": 62 percent handled by police without an FGC or the Youth Court, about 6 percent referred to FGCs),
  so the text now says that offences too serious for a police warning go to a conference. H. Zehr, Changing
  Lenses (Herald Press 1990): crime as a violation of people and relationships, not an offence against the state
  (restorativejustice.org; Wikipedia). Victim satisfaction higher in restorative conferences than in court (Strang et
  al., Campbell systematic review 2013; Sherman and Strang 2007).
* **Cognitive Liberty** - Center for Cognitive Liberty and Ethics (Wrye Sententia, Richard Glen Boire), co-founded 2000;
  "the right of each individual to think independently and autonomously" (Wikipedia "Cognitive liberty"; Sententia's
  2002 testimony). M. Ienca and R. Andorno, "Towards new human rights in the age of neuroscience and neurotechnology",
  Life Sciences, Society and Policy 13 (2017): cognitive liberty, mental privacy, mental integrity, psychological
  continuity (BMC; press release). Chile, Law 21.383 of 25 October 2021; Supreme Court, Girardi v. Emotiv, 9 August
  2023, deletion ordered (Stanford Law; FPF). Colorado HB24-1058 signed 17 April 2024 (Hunton; leg.colorado.gov).

Living people named in texts are public scholars or officials named for their published work (Hanson, Burnheim,
Shulman, Bostrom, More, Sandberg, Singer, Cavalieri, Ienca, Andorno, Zehr, Yantzi), as round 7's civic texts name
Castells and van Dijk; no private persons.

## Validators

* `verify_va.py`: see the last line below (run 2026-11-15).
* `HZ\tools\hz_validate.py HZ\staging\VA` (the live validator): **34 errors, 1 warning, all tool limits**, reported to
  r8-tools-val on 2026-11-15:
  - 28 x "civics belong to batches TV and TI only" / "not in CIVICS_PLAN_R7.tsv" - the live validator still knows
    only round 7's civic plan (its round-8 successor `content\r8\tools_wip\validate_r8.py` checks against
    CIVICS_PLAN_R8.tsv and does not raise them);
  - 4 x about `CIVICOPTION_HZ_JUSTICE` ("names CIVICOPTION_HZ_JUSTICE of round-7 batch TV: a civic may only name LIVE
    types" twice; "the FIRST civic of the new option ... must be its default"; "0 tech-less civics") - the option is
    INSTALLED (`Assets\Modules\Horizons\Horizons_TV_CIV4CivicOptionInfos.xml`, its default Blood Feud first in
    `Horizons_TV_CIV4CivicInfos.xml`); the tool treats round 7's staged copy as new. Same 4 in validate_r8.py;
  - 1 warning: `iStateReligionGreatPeopleRateModifier` -10 outside 0..20 on Interfaith Dialogue - deliberate (house rule
    8; live Antireligion has -20).
* `content\r8\tools_wip\validate_r8.py staging\VA --no-weave` (work in progress, run read-only for information): 4
  errors (the Justice ones above), 1 warning (the same); the round-8 rules raise nothing.

## Doubts and open points

1. **AI**: the ratings above are my arithmetic, not a bench run. Round 7's stage 1 found late new civics unattractive
   to the AI; I tuned against the live neighbours at a 40-city Transhuman empire (Futarchy upkeep, Franchise happiness,
   Deterrence experience, Morphological Freedom maintenance). Lowest relative to their categories: Polycentric
   Governance (205 against Phronesis 115 / Polystate 421), Ecotheology (74 / 376 against Neo-Syncretism 308 / 740),
   Demarchy with happiness to spare (27). A bench check with `CyPlayer.AI_civicValue` would settle it.
2. `iCivicPercentAnger` -5 (Restorative Justice) scales with population: about 15 fewer angry citizens in a
   300-citizen orbital - strong for megacities, in the calming direction; since the review it is paid for with gold -3.
3. Interfaith Dialogue's attitude line: only `iAttitudeShareMod` (goodwill between players who both run it); a line
   against Inquisitorial was considered and left out to keep four lines.

## Review (r8-rev-civics, 2026-11-15: ACCEPTED WITH FIXES) - applied

Review text: `HorizonsDev\content\r8\review\REVIEW_VA.md`. All four findings applied through `gen_va.py`:

1. BLOCKER - Restorative Justice pedia: "most cases now go to a family group conference" was false; now "offences too
   serious for a police warning now go to a family group conference" (two other phrases shortened to stay within 150
   words).
2. Deterrence was dominated by Standing Army: the Bomb Shelters / Bunker production line is replaced by
   `iFreeUnitUpkeepMilitaryPopPercent` 25; experience +3 and gold -5 kept; strategy text rewritten. The optional
   `iNationalCaptureResistanceModifier` 25 was NOT added, to keep the civic at four effect lines (house rule 1).
3. Restorative Justice gained `CommerceModifiers` gold -3; the strategy text says so.
4. Interfaith Dialogue strategy text: "great people are born a little more slowly in its cities" instead of "fewer of
   its great prophets".
