# Batch TV - civics of state and society, and the new category Justice (round 7 "Tapestry")

This file is assembled by `_work\verify_tv.py --tables` from `_work\notes_TV.src.md`; the two tables marked
"generated" are rebuilt from the staged XML each time, so they always match what will be installed.
Edit the source, not `notes_TV.md`.

## What is here

| file | content |
|---|---|
| `Modules\Horizons\Horizons_TV_CIV4CivicOptionInfos.xml` | the option `CIVICOPTION_HZ_JUSTICE` (Type and Description, nothing else) |
| `Modules\Horizons\Horizons_TV_CIV4CivicInfos.xml` | 29 civics: Government 4, Rule 2, Power 3, Military 3, Religion 3, Society 4, Justice 10 (Blood Feud first) |
| `XML\GameText\Modules\Horizons\Horizons_TV_CIV4GameText.xml` | 92 keys: option name and column title, 29 x (name, pedia, strategy), 3 celebration messages |
| `art_TV.tsv` | 29 `icon` rows, ids `hz_civic_<name>` |
| `_work\gen_tv.py` | the ONE table (every name, number, text, icon brief) and the writer of the four files above |
| `_work\verify_tv.py` | the checker (reads the generated files, not the table); `--tables` writes the comparison tables and this file |
| `_work\selftest_tv.py` | breaks the staged files in 60 ways, one at a time, and confirms the checker reports each |
| `_work\bench_ai.py` | read-only: the bench's `civic_ai.tsv` for the civics of this batch - value, rank, the category's median, the weight the rule for late civics gives |
| `_work\live_tv.py`, `explore.py`, `shapes.py`, `spec.py`, `ucombat.py`, `order.py` | read-only helpers: index of the live XML, look-ups used while designing |
| `_work\census.txt`, `compare_TV.txt`, `compare_TV.md`, `table_TV.txt` | the census of live civics; the full and the short comparison tables; the short table of the batch |
| `_work\notes_TV.src.md` | the source of this file |

No technology was changed against `CIVICS_PLAN_R7.tsv`; every name and Type is the plan's.

## The 29 civics (generated)

F/P/C = food / production / commerce; G/R/C/E = gold / research / culture / espionage. "trade yields 0/0/+4" means trade
routes pay 4 percent more commerce (a food or production value would turn that share of route income into food or
hammers, see engine check 3). Maintenance numbers above zero are costs.

| category | civic | technology | era | upkeep | effect lines |
|---|---|---|---|---|---|
| Government | Oligarchy | TECH_HZ_CITIZENSHIP | Classical | Low | trade Y 0/0/4; maintenance +0/+20; happy -1; free 1 Merchant |
| Government | Merchant Republic | TECH_HZ_BILLS_OF_EXCHANGE | Medieval | Medium | maintenance +0/+20; military -10; routes +1; free 1 Merchant; production +20 (Wooden Ships / Trade) |
| Government | Constitutional Monarchy | TECH_CONSTITUTION | Renaissance | Medium | Y 3/4/3; C 3/3/4/0; maintenance +15/+0; happy +2; WW -10 |
| Government | Liquid Democracy | TECH_HZ_DIGITAL_RIGHTS | Information | High | C 0/5/7/-5; maintenance +0/+10; anger -10%; WW +30; GP +20; AI weight 10 |
| Rule | Satrapies | TECH_HZ_GEOGRAPHY | Classical | Medium | C 4/0/-3/0; maintenance -10/+0; largest cities -1; free 1 Noble |
| Rule | Subsidiarity | TECH_HZ_HUMAN_RIGHTS | Atomic | Medium | Y 4/4/4; maintenance -5/-15; military -15; happy +1 (Village Hall / Town Hall / City Council / Metropolitan Administration) |
| Power | Council of Elders | TECH_CONDUCT | Prehistoric | Low | C 0/2/2/0; maintenance +5/+0; happy +1; GP +5; military -5 |
| Power | Mandate of Heaven | TECH_CALENDAR | Classical | Medium | Y 3/0/0; C 0/3/0/0; maintenance +0/+10; happy +2; WW +20 |
| Power | Rule of Law | TECH_HZ_COMMON_LAW | Medieval | Medium | Y 0/0/4; maintenance +0/+8; happy +1; military -10; upgrades +10 |
| Military | Warrior Caste | TECH_CASTE_SYSTEM | Ancient | Medium | GG +15; XP +2; military -10 |
| Military | Standing Army | TECH_FLINTLOCK | Renaissance | High | C -4/0/0/0; WW -20; XP +5; military +15 |
| Military | Mass Mobilization | TECH_GRAND_WAR | Renaissance | Medium | Y -3/3/-3; GG +20; military +20; draft 5; AI weight -8 |
| Religion | Mystery Cults | TECH_MEDITATION | Classical | Low | trade Y 0/0/3; C 0/0/4/-3; happy +1 |
| Religion | Monastic Orders | TECH_HZ_MONASTICISM | Medieval | Low | C -3/4/2/0; workers +10; SR buildings +10; AI weight 3; state religion; education +3 |
| Religion | Religious Toleration | TECH_HZ_REFORMATION | Renaissance | High | C 4/2/0/0; maintenance +0/+10; GP +10; other religions happy +1; state religion |
| Society | Citizen Body | TECH_HZ_CITIZENSHIP | Classical | Medium | maintenance +0/+10; happy +1; GP +10; food to grow +10%; free 1 Artist |
| Society | Estates of the Realm | TECH_PARLIAMENTS | Medieval | Medium | maintenance +0/+10; GP -10; SR happy +1; free 1 Priest |
| Society | Open Society | TECH_HZ_HUMAN_RIGHTS | Atomic | High | C 0/7/3/-5; maintenance +0/+10; WW +25; food to grow -10%; free 1 Scientist |
| Society | Network Society | TECH_HZ_HYPERTEXT | Information | High | C 0/5/-8/3; per specialist 0/1/0/0; maintenance -15/+0; routes +2; AI weight 8 |
| Justice | Blood Feud | (none: the default) | - | - | no effect, no upkeep, no anarchy |
| Justice | Trial by Ordeal | TECH_DIVINATION | Ancient | Low | C 0/-2/0/0; SR happy +1; AI weight 3; crime -2 |
| Justice | Written Codes | TECH_CODE_OF_LAWS | Classical | Medium | trade Y 0/0/3; maintenance +0/-5; AI weight 3; production +20 (Courthouse); crime -3 |
| Justice | Jury Trial | TECH_HZ_COMMON_LAW | Medieval | Medium | maintenance +0/+5; AI weight 3; unlimited Lawyer; happy +1 (Courthouse / Local Courthouse); crime -3 |
| Justice | Inquisitorial Courts | TECH_JURISPRUDENCE | Renaissance | High | maintenance -10/+0; happy -1; AI weight 2; free 1 Investigator; crime -4 |
| Justice | Penal Colonies | TECH_COLONIALISM | Renaissance | Medium | workers +10; food to grow +10%; AI weight 6; production +20 (Settler / Colonist / Pioneer); crime -6 |
| Justice | Penitentiaries | TECH_CRIMINOLOGY | Industrial | High | Y 0/2/0; AI weight 8; health -1 (Jail); production +20 (Jail); crime -10 |
| Justice | Rehabilitative Justice | TECH_HZ_HUMAN_RIGHTS | Atomic | High | C -3/0/0/0; happy +2; AI weight 6; crime -6, education +3 |
| Justice | Predictive Policing | TECH_MASS_SURVEILLANCE | Nanotech | High | C 0/0/-5/10; anger +5%; AI weight 4; free 2 Investigator; crime -12 |
| Justice | Synthetic Jurists | TECH_HZ_SYNTHETIC_PERSONHOOD | Nanotech | High | C 5/0/0/0; maintenance -10/-10; GP -10; AI weight 10; crime -12 |

## House rules I set for this batch

1. **What counts as an effect line.** One XML tag that changes the game is one line. Not counted: `Upkeep`,
   `iAnarchyLength`, `iAIWeight`, `Flavors`, `WeLoveTheKing`, the Revolution tags, `bStateReligion` (a mode switch that
   every live state-church civic has). Every civic but the default has 3 or 4 such lines (14 have three, 14 four).
2. **Maintenance is part of the price, counted beside the 2 to 4 lines.** Every live Government, Power and Society
   civic of the neighbouring eras carries a distance and a city-count surcharge of +7 to +25 each (Rule civics +2 to
   +20, often on one of the two only). A new civic without any would be 20 to 40 points cheaper than every neighbour
   without saying so - the AI alone would rate that at about 4 per city. So each new civic of those four categories
   carries ONE maintenance tag as a price, chosen for its meaning (city-count for states built round one city or one
   roll of citizens; distance for a court that must reach far), or carries maintenance as its benefit (Satrapies,
   Subsidiarity, Network Society; in Justice Written Codes, Inquisitorial Courts, Synthetic Jurists). In Religion only
   Religious Toleration has one, like its neighbour Secularism; Military civics have none (the later live ones do not
   either). With maintenance included no civic has more than 5 effect tags (10 have five, 14 four, 4 three). **This is my reading of "two to four effect lines";
   if the coordinator counts maintenance as a line, the table in `gen_tv.py` is the one place to cut.**
3. **Fewer lines, each a little larger.** Live civics have 15 to 25 lines. A civic of 3 or 4 lines can only stand beside
   them if its lines sit in the upper half of the sane range. No value leaves the whitelist ranges (checker: 0
   warnings); six values leave the narrower per-era live table and are listed under "Notes of the checker".
4. **A free specialist where the institution literally is one.** The AI rates a free specialist at 12 per city
   (`CvPlayerAI.cpp:13733`), a yield point at 0.7 to 1.5 per city and a commerce point at 0.3 - a short civic made of
   percent lines is never chosen. Eight civics therefore carry `FreeSpecialistCounts`, each time the people the
   institution is made of: Merchant (Oligarchy, Merchant Republic), Noble (the satrap), Artist (the citizen's
   chorus), Priest (the first estate), Scientist (Open Society), Investigator (the investigating magistrate; two under
   Predictive Policing). It is a real effect too: yields, great-people points, and for Investigators -4 crime each
   (engine check 5). My first version gave Oligarchy and the Estates two each; see doubt 2 and the review.
5. **Justice is about crime, and says so twice.** Each Justice civic has a `PROPERTY_CRIME` line in the live constant
   form (-2 to -12; the live civics run -2 to -10, late -25) and `iAIWeight`, because the AI cannot see properties.
   The weights (2 to 10) are not uniform: they make up for what the AI cannot see in each civic and keep the ladder
   rising for it (table under "Justice").
6. **Revolution tags** only where a similar live civic has them and only the ones on the whitelist; the Justice civics
   have none (no live model). `bCanDoElection` is set on Merchant Republic and Liquid Democracy only: with dynamic
   civilization names any civic with that flag makes the state a "Republic" (`Contrib\DynamicCivNames.py:333, 421`,
   `Revolution\RevUtils.py:900-910`), which would be wrong for a Constitutional Monarchy or an Oligarchy.
7. **Flavours**: one to three, each matching a real effect of the civic (the AI adds leader flavour x value once, not
   per city), values 1 to 8 as live civics use.
8. **Celebration messages.** The game shows "We love the ..." from the first civic the player runs that has a
   `WeLoveTheKing` key and shows nothing if none has one (`CvCity.cpp:10396-10412`); only live Government civics carry
   it. So the four new Government civics do: Constitutional Monarchy reuses the live `TXT_KEY_CIVIC_WE_LOVE_MONARCH`,
   the other three get keys of their own (`TXT_KEY_CIVIC_HZ_WE_LOVE_COUNCIL`, `_DOGE`, `_ASSEMBLY`) - three text keys
   more than the brief lists.
9. **Era classes** for the whitelist ranges: early = Prehistoric to Classical, middle = Medieval to Industrial, late =
   Atomic and later (the general validator uses the same split).
10. **Anarchy** (the coordinator's rule after stage 1, 2026-11-14): only Blood Feud, the effect-free default, is free to
    adopt. Every other civic of a live category has the `iAnarchyLength` that is most common among the non-default live
    civics of that category - 1 in all six (table under "After stage 1"). The Justice civics have 1, the two of the
    Nanotech era 2 (the most common value among the live civics of that era: 0 x 4, 1 x 2, 2 x 5, 3 x 1). `verify_tv.py`
    checks all of it (rule L).
11. **`iAIWeight` set from the bench** - three civics, see "After stage 1" - is listed with its reason in `BENCH_WEIGHTS`
    of `verify_tv.py`, which holds each of them to exactly that number (rule M). A weight outside 2 to 10 is allowed
    only there; the batch has one, Mass Mobilization's -8.

## Engine checks I made beyond ENGINE_FACTS_R7_CIVIC.md

All in `HorizonsDev\engine\c2c\Sources` unless said; read, not run.

1. A missing `<Upkeep>` is safe: the optional string reader clears the string (`CvXMLLoadUtilityGet.cpp:669-693`) and
   `GetInfoClass("")` returns -1 without a message (`CvXMLLoadUtility.cpp:229-246`). `<TechPrereq>NONE</TechPrereq>` is
   the live form of "no technology" and is silent (`CvGlobals.cpp:2648-2667`; core file line 30).
2. Pair lists are read by position, type first, value second (`CvXMLLoadUtilitySet.cpp:2152-2202`); the generator
   writes exactly the live element names, the checker compares every element path with the core civic file.
3. `TradeYieldModifiers`: a route's yield is route profit x the player's trade yield modifier / 100
   (`CvCity.cpp:11509-11516`); the base is 100 for commerce and nothing for food and production
   (`Assets\XML\Terrain\CIV4YieldInfos.xml:50`, `iTradeModifier`, only in the commerce entry). So "0/0/4" is +4 percent route commerce, and a food value would turn route profit into food.
   Only the commerce position is used in this batch.
4. `BuildingHappinessChanges` / `BuildingHealthChanges` count a building only while it is not switched off
   (`CvCity.cpp:8538-8560`), and a replaced building is switched off when its replacement stands
   (`CvCity.cpp:14324-14332`). A whole replacement chain with the same value therefore gives its bonus once per city;
   Subsidiarity names the four halls for that reason, as the live civics name the wall and school chains.
5. Free specialists count for specialist property lines: the city walks `getSpecialistCount + getFreeSpecialistCount`
   and applies the specialist's property sources once per head (`CvGameObject.cpp:692-699`). Live
   `SPECIALIST_INVESTIGATOR` has crime -4, `SPECIALIST_LAWYER` crime -1 (`CIV4SpecialistInfos.xml`, printed by
   `_work\spec.py`). A civic's free specialists reach every city (`CvPlayer.cpp:26885-26898`, `CvCity.cpp:13967-13998`).
6. `iCivicPercentAnger`: value x 10 on a divisor of 1000, times population (`CvPlayer.cpp:8677-8685`,
   `CvCity.cpp:5722-5735`): -10 is 10 percent of the citizens fewer angry, +5 is 5 percent more.
7. Religion happiness is per religion in the city: the state religion gives `iStateReligionHappiness`, every other one
   `iNonStateReligionHappiness` (`CvCity.cpp:9443-9454`): Religious Toleration keeps the state religion, so every
   OTHER religion in a city gives its +1. Without a state-religion civic the player has no state religion
   (`CvPlayer.cpp:12685-12688`) and every religion counts as "other" - which is why that line, in my first version of
   Mystery Cults, was +1 for EVERY religion and was replaced at the review.
8. AI: on equal ratings the civic with the HIGHER index wins, i.e. a module civic (`CvPlayerAI.cpp:13032-13047`, the loop
   runs downward and needs a strictly greater value). The other formulas I used are quoted in `ai_estimate()` of
   `verify_tv.py` with their lines (13150-14831).
9. AI, great generals (`CvPlayerAI.cpp:13170-13178`): value = rate modifier x F / 10 (domestic modifier x F / 20), with
   F = 100 - 1000 / (10 + military units, at most 100); a third of it with a war plan. It is NOT multiplied by cities.
   With 10 to 12 military units F is 50 to 55, with 40 units 80, at most 91: +20 percent is booked at 100 to 182 points
   in an empire of any size, where the base value of a civic is 6 per city.
10. AI, the draft (`CvPlayerAI.cpp:14180-14205`): only if the civic allows conscription on this world size
    (`getWorldSizeMaxConscript`, `CvGameCoreUtils.cpp:250-258`; `CIV4WorldInfo.xml`: Duel -75 percent, so 3 becomes 0
    and 5 becomes 1; Small -25 percent). Value = (cities + 10, or + 30 with a war plan) x enemy power percent (50 to 300;
    50 at peace, `CvTeamAI.cpp:2047-2086`) / 100 x V / 75, where V = 100 x strength of the capital's conscript unit /
    strength of the best land unit ever BUILT in the game (`CvGameAI.cpp:83-114`, `CvGame.cpp:4684-4687`,
    `CvUnit.cpp:454-457`). In a normal game V is about 100 and the term about 0.67 x (cities + 10). In a test empire
    that is handed every technology while the world has built only Prehistoric units V is in the thousands; in bench
    run `r7a` the term comes to about 1,100 (my reading: it is what is left of Mass Mobilization's 1236 after its
    other lines, none of which can exceed 200 in a two-city empire).
11. AI, growth (`CvPlayerAI.cpp:13582-13619`): a constant for the whole empire, not per city: minus the percentage x
    (average over the cities of turns to grow x up to 3) x (era number x 2 + 3) / 100. It rises with the era, which is
    why the Ancient civic Matriarchy (growth -5) is the AI's Power civic at an Industrial start (137 to 164, run
    `r7late`), and it is re-read every turn.
12. AI, flavours (`CvPlayerAI.cpp:14102-14104`): leader flavour x civic flavour, flat. Of the 148 live leaders 47 have
    military 5 and 6 have military 10; 10 have religion 5; most other values are 0 or 2.
13. AI, happiness (`CvPlayerAI.cpp:14340-14428`, value curve `13069-13081`): per city 3/25 of the change in a curve that
    is 100 per face below zero and 100 n - 10 n n up to five faces to spare (250). +2 happy is worth 19 a city at the
    limit and nothing with five to spare.
14. AI without anarchy (`CvPlayerAI.cpp:17544-17545, 17750`): when `getMaxAnarchyTurns()` is 0 every positive difference
    is acted on and the next look is one turn later. `TRAIT_SPIRITUAL` has `iMaxAnarchy` 0 (`CIV4TraitInfos.xml:276-316`); the
    leaders of the Hittites (Puduhepa) and of Kongo (Mvemba a Nzinga) in the bench games are Spiritual.
15. `iAIWeight` is read as a plain integer and used in one place only (`CvInfos.cpp:9225`, `CvPlayerAI.cpp:13150`): a
    negative weight simply subtracts weight x cities; nothing shows it to the player.

## Comparison tables (generated)

For every category: the live civics whose technology lies within two eras of a new civic, and the new ones, in order of
technology column (x; for the new technologies the plan's `cost_col`). "lines" is every effect in short form (Y = yield
percent F/P/C, C = commerce percent G/R/C/E, maintenance = distance / city-count, SR = state religion, WW = war
weariness, GP / GG = great people / great generals). The last column is a ROUGH copy of `AI_civicValue` for a peaceful AI
of 15 cities with 15 citizens each - first with happiness to spare, then with every city at its limit. It leaves out
flavours, health, corporations and the state-religion production lines and guesses at improvements and buildings (see
the docstring of `ai_estimate`); it is good for "same league or not", not for more. The full dump with every line of
every live civic and three empire sizes is `_work\compare_TV.txt`.

### Government

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
|  | - | Anarchism | default | - | C -2/-2/-3/-3; capital C -3/-2/-3/-3; maintenance +35/+35 | -52 / -52 |
|  | 14 | Chiefdom | Prehistoric | Low | Y 1/1/0; capital Y 3/2/1; trade Y 1/1/0; C -1/-1/-1/-1; capital C -1/-1/-1/-1; maintenance +25/+25; largest cities +1; WW +10; free military upkeep 10; units built with food | 84 / 148 |
|  | 29 | Despotism | Ancient | Low | Y 3/2/1; capital Y 3/3/2; C 0/0/-1/2; capital C -1/0/1/1; maintenance +25/+20; happy per unit +1; WW -5; military +10; free military upkeep 10 | 175 / 463 |
|  | 31 | Monarchy | Ancient | Medium | Y 2/3/2; C 3/2/2/5; capital C 2/0/3/3; maintenance +20/+20; GG +10; XP +1; military +10; draft 3; free military upkeep 15; SR happy +1; SR units +5; corporations +5; unlimited Noble; happy +1 (Barracks / Garrison / Military Base); production +5..+20 (Castle and 30 more); production +20 (Noble / Lord) | 483 / 671 |
|  | 35 | Republic | Classical | Medium | Y 5/4/3; capital Y 0/0/3; C 4/3/3/2; capital C 3/2/3/3; maintenance +15/+20; happy +3; WW +5; GG +20; military +10; workers +10; routes +1; corporations +5; happy +3 (Independence Hall) | 483 / 924 |
| new | 38 | **Oligarchy** | Classical | Low | trade Y 0/0/4; maintenance +0/+20; happy -1; free 1 Merchant | 217 / 55 |
|  | 42 | Theocracy | Medieval | Medium | Y 3/3/3; capital Y 2/2/5; C 4/3/5/4; capital C 4/1/5/5; maintenance +20/+15; happy +2; workers +5; routes +1; SR happy +2; SR buildings +10; SR GP +25; corporations +5; unlimited Priest; specialist commerce percent (Priest); building commerce (The Statue Of Zeus and 28 more) | 304 / 703 |
| new | 47 | **Merchant Republic** | Medieval | Medium | maintenance +0/+20; military -10; routes +1; free 1 Merchant; production +20 (Wooden Ships / Trade) | 272 / 272 |
| new | 58 | **Constitutional Monarchy** | Renaissance | Medium | Y 3/4/3; C 3/3/4/0; maintenance +15/+0; happy +2; WW -10 | 248 / 536 |
|  | 60 | Democracy | Renaissance | High | Y 5/5/5; trade Y 3/3/3; C 5/5/5/3; capital C 5/0/5/2; per specialist 1/0/0/0; maintenance +10/+10; happy +1; anger -5%; WW +10; GP +20; GG +10; workers +15; upgrades +10; routes +1; unit upkeep +10%; corporations +25; happy -4..+5 (Independence Hall and 5 more) | 118 / 428 |
|  | 73 | Totalitarianism | Atomic | High | Y 1/5/2; C 1/5/-3/5; capital C 5/2/1/7; per specialist 0/0/0/1; maintenance +20/+15; happy -1; anger +20%; WW -20; GG +10; XP +2; military +20; draft 5; free civilian upkeep 30; corporations +20; unlimited Spy; happy +1..+4 (Intelligence Agency and 7 more) | 157 / -238 |
| new | 92 | **Liquid Democracy** | Information | High | C 0/5/7/-5; maintenance +0/+10; anger -10%; WW +30; GP +20; AI weight 10 | 246 / 471 |
|  | 93 | Technocracy | Information | High | Y 5/6/2; C 5/5/-3/5; per specialist 0/1/0/0; maintenance +15/+10; GP -10; corporations +10; free 2 Scientist, 2 Engineer; happy +5 (Telescreen); specialist commerce percent (Scientist and 1 more) | 1175 / 1508 |
|  | 119 | Gestalt Mind | Transhuman | Medium | Y 3/5/5; C 0/10/0/10; per specialist 0/1/0/0; maintenance +10/+15; happy +1; WW +25; GP +25; workers +20; routes +1; unit upkeep +10%; corporations +7; production +20 (Network Node) | -58 / 104 |

### Rule

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
|  | - | Obedience | default | - | capital C -2/-2/-2/0; maintenance +10/+0 | 72 / 72 |
|  | 24 | City States | Ancient | Low | Y 1/1/1; trade Y 2/2/2; C 2/1/2/0; capital C 2/2/2/2; maintenance +10/+0; military +5; free military upkeep 15; SR buildings +5; SR units +5; happy +1 (Walls and 6 more) | 170 / 251 |
|  | 34 | Magistrates | Classical | Low | Y 2/2/2; trade Y 2/2/2; C 2/2/2/2; capital C 2/2/2/2; maintenance +2/+3; upgrades +3 | 216 / 216 |
|  | 36 | Meritocracy | Classical | Medium | Y 3/3/3; capital Y 3/3/3; C 2/2/2/2; capital C 2/2/2/2; maintenance +0/+4; GP +5; GG +5; upgrades +3; 1 free specialist; SR GP +5; happy +2 (Lyceum / Elementary School / Holographic School) | 500 / 662 |
| new | 36 | **Satrapies** | Classical | Medium | C 4/0/-3/0; maintenance -10/+0; largest cities -1; free 1 Noble | 264 / 199 |
|  | 42 | Bureaucracy | Medieval | High | Y 1/1/1; capital Y 0/0/3; trade Y 3/3/2; C 3/2/1/1; capital C 4/1/0/2; maintenance +15/+10; WW +5; corporations +3; production +20 (Village Hall and 5 more) | 158 / 158 |
|  | 42 | Vassalage | Medieval | Medium | Y 5/5/3; capital Y 5/5/5; trade Y 3/3/3; C 3/1/1/3; capital C 4/1/2/3; maintenance +20/-5; happy -1; anger +20%; WW +10; GG +10; draft 5; free civilian upkeep 45; SR happy +1; other religions happy -1; corporations +3 | 186 / -251 |
|  | 52 | Confederacy | Renaissance | Medium | Y 2/5/3; trade Y 4/4/4; C 5/2/2/0; maintenance +3/+5; largest cities +1; routes +1; draft 2; free military upkeep 9; SR units +5; corporations +2; improvement yields (Pasture and 3 more); specialist commerce percent (Merchant) | 783 / 847 |
|  | 58 | Federalism | Renaissance | Medium | Y 5/5/5; trade Y 3/3/3; C 5/5/5/3; maintenance +5/+10; GP +10; GG +10; upgrades +10; corporations +3; happy -2..+1 (Slave Market / Effect Emancipation Proclamation); production +20 (Harbor and 6 more) | 527 / 487 |
|  | 73 | Martial Law | Atomic | High | Y 2/5/0; trade Y 2/2/1; C 0/3/-3/7; maintenance +20/+20; happy -2; largest cities -1; anger +75%; happy per unit +1; WW +5; military +20; workers +10; upgrades +5; food to grow -1%; draft 5 | -1486 / -1936 |
| new | 78 | **Subsidiarity** | Atomic | Medium | Y 4/4/4; maintenance -5/-15; military -15; happy +1 (Village Hall / Town Hall / City Council / Metropolitan Administration) | 288 / 370 |
|  | 101 | Grid | Nanotech | High | Y 0/5/0; C -5/0/-15/20; maintenance +10/+10; happy -1; largest cities -2; anger +10%; WW -15; workers +10; corporations +5 | -156 / -550 |
|  | 101 | Polystate | Nanotech | Low | C 5/0/0/0; maintenance +0/-50; WW +75; military -30; production +20 (Nomad Skyscraper) | 163 / 163 |

### Power

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
|  | - | Strongman | default | - | trade Y 1/0/-2; C -4/-3/-2/0; capital C -4/-3/-3/0; maintenance +5/+5; GP -5; GG +5; military +5 | 60 / 60 |
| new | 9 | **Council of Elders** | Prehistoric | Low | C 0/2/2/0; maintenance +5/+0; happy +1; GP +5; military -5 | 96 / 258 |
|  | 28 | Matriarchy | Ancient | Low | Y 4/2/1; trade Y 4/2/1; C 1/0/2/0; capital C 0/1/1/0; maintenance +15/+15; WW +10; food to grow -5%; SR GP +5 | 212 / 212 |
|  | 29 | Patriarchy | Ancient | Low | Y 2/4/3; trade Y 2/2/2; C 2/2/2/1; capital C 1/1/1/1; maintenance +15/+15; GG +5; military +10 | 257 / 257 |
|  | 29 | Junta | Ancient | Medium | trade Y 2/2/2; capital C 1/0/1/2; maintenance +12/+15; military +10; free military upkeep 20; happy +1 (Barracks and 9 more) | 82 / 163 |
|  | 31 | Sovereignty | Ancient | Medium | Y 2/3/2; capital Y 3/3/3; trade Y 3/3/2; maintenance +10/+12; WW -10 | 179 / 179 |
|  | 35 | Legislature | Classical | Medium | trade Y 4/4/3; capital C 5/5/5; maintenance +7/+10; GP +5; military +10; draft 3; SR GP +5; happy +1 (Agora); hurry (Gold) | 128 / 209 |
| new | 35 | **Mandate of Heaven** | Classical | Medium | Y 3/0/0; C 0/3/0/0; maintenance +0/+10; happy +2; WW +20 | 130 / 418 |
| new | 44 | **Rule of Law** | Medieval | Medium | Y 0/0/4; maintenance +0/+8; happy +1; military -10; upgrades +10 | 96 / 258 |
|  | 53 | Divine Right | Renaissance | Medium | capital Y 3/3/3; trade Y 0/2/3; C 0/0/0/5; maintenance +12/+10; draft 3; free military upkeep 15; other religions happy -1; SR buildings +10; SR units +10; SR GP +10; corporations +5 | 61 / -101 |
|  | 60 | Separation of Power | Renaissance | High | Y 3/3/4; C 5/5/5/3; maintenance +9/+12; happy +1; WW +10; GP +20; GG +5; corporations +3 | 344 / 506 |

### Military

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
|  | - | Militia | default | - | capital Y -1/0/0; C -2/0/-2/0; capital C -2/0/-2/0; maintenance +10/+5; military -10; units built with food; happy +1 (Barracks / Garrison / Military Base) | 75 / 156 |
|  | 9 | Banditry | Prehistoric | Low | capital Y 0/0/3; C -1/0/-1/0; capital C -1/0/-2/3; maintenance +10/+10; happy -1; health -1; XP +1; military +5; free military upkeep 15; production +10 (Thief / Rogue / Ambusher / Assassin); crime per citizen | 106 / -56 |
|  | 15 | Tribal Warfare | Prehistoric | Low | capital Y 0/0/2; C -1/0/0; capital C -1/1/1/1; maintenance +10/+10; XP +1; free military upkeep 10; production +20 (Melee / Archer / Throwing) | 132 / 132 |
| new | 21 | **Warrior Caste** | Ancient | Medium | GG +15; XP +2; military -10 | 252 / 252 |
|  | 33 | Conscription | Classical | Medium | capital Y 0/3/0; C 1/1/0/0; capital C -2/2/0/1; maintenance +15/+15; GG +10; military +10; draft 7; free military upkeep 30; units built with food; production +20 (Melee / Archer / Mounted / Gun) | 208 / 208 |
|  | 33 | Mercenaries | Classical | Low | capital Y 0/0/3; maintenance +10/+0; WW -10; XP +3; free military upkeep 15; unit upkeep +10%; production +20 (Mercenary Camp / Mercenary Stables) | -257 / -257 |
|  | 37 | Pacifism | Classical | Low | C 3/1/5/-2; capital C 0/1/3/-5; GP +10; military -20; unlimited Artist; happy -2..+2 (Olympic Games and 35 more) | 113 / 17 |
|  | 43 | Vassal Levies | Medieval | Medium | Y 0/1/1; C 0/1/0; capital C 3/1/1/2; maintenance +10/+10; WW +10; GG +5; XP +2; free military upkeep 30; free 3 Noble; unlimited Noble | 757 / 757 |
| new | 54 | **Standing Army** | Renaissance | High | C -4/0/0/0; WW -20; XP +5; military +15 | 190 / 190 |
|  | 55 | Voluntary | Renaissance | Medium | trade Y 0/0/2; C 0/3/3; GG +10; XP +7 | 445 / 445 |
| new | 60 | **Mass Mobilization** | Renaissance | Medium | Y -3/3/-3; GG +20; military +20; draft 5; AI weight -8 | 74 / 74 |

### Religion

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
|  | - | Irreligion | default | - | Y 0/-1/-1; C -1/-1/-2/-1; capital C -1/-1/-2/-1; SR GP -5 | 46 / 46 |
|  | 5 | Folklore | Prehistoric | - | Y 1/1/0; C 0/-1/1/0; capital C 0/0/1/0; GP +2; happy +1 (Sage / Alternative Medicine / Healthcare Megacomplex); production +20 (Monument and 7 more); building commerce (Hieracosphinx Breeder and 6 more) | 196 / 277 |
|  | 17 | Divine Cult | Prehistoric | Medium | Y 2/3/1; C 1/0/2/1; capital C 1/0/2/2; maintenance +5/+5; WW -10; GP -10; workers +5; SR happy +2; other religions happy -1; SR buildings +10; SR units +10; state religion; no other religions spread; unlimited Priest; happy +1..+2 (Sacrificial Altar and 14 more) | 165 / 352 |
|  | 27 | Prophets | Ancient | - | Y 2/1/1; C 0/0/2; SR GP +10; state religion; free 2 Priest; happy +1..+2 (The Oracle / Stonehenge); production +20 (Missionary) | 565 / 687 |
|  | 29 | State Church | Ancient | High | Y 0/0/2; C 2/1/2/1; capital C 4/1/2/4; maintenance +15/+10; WW -5; free military upkeep 9; SR buildings +15; SR units +5; SR GP +5; state religion; unlimited Priest; happy +1 (University Of Sankore / Spiral Minaret); specialist commerce percent (Priest); building commerce (The Statue Of Zeus and 28 more) | 85 / 166 |
| new | 33 | **Mystery Cults** | Classical | Low | trade Y 0/0/3; C 0/0/4/-3; happy +1 | 94 / 256 |
|  | 43 | Free Church | Medieval | Low | C 3/2/3/0; capital C 4/2/4/0; WW -5; SR happy +1; other religions happy +1; SR buildings +20; SR GP +20; state religion; happy +1..+3 (Apostolic Palace / Sistine Chapel / Hagia Sophia); specialist commerce percent (Priest) | 171 / 507 |
|  | 43 | Inquisitorial | Medieval | Medium | Y 0/-3/0; C 0/0/-2/5; capital C 5/1/-1/5; maintenance +10/+10; WW -20; military +5; workers +5; free military upkeep 30; SR happy +3; SR units +20; SR GP +5; corporations +5; state religion; no other religions spread; happy +3 (Kings Crusade); specialist commerce percent (Priest) | 105 / 516 |
| new | 45 | **Monastic Orders** | Medieval | Low | C -3/4/2/0; workers +10; SR buildings +10; AI weight 3; state religion; education +3 | 148 / 148 |
|  | 51 | Secularism | Renaissance | Medium | C 0/0/3; capital C 3/1/0/2; maintenance +10/+10; other religions happy +1; corporations +10 | 46 / 208 |
| new | 53 | **Religious Toleration** | Renaissance | High | C 4/2/0/0; maintenance +0/+10; GP +10; other religions happy +1; state religion | 74 / 236 |
|  | 70 | Antireligion | Industrial | High | C 0/1/-2; capital C 0/0/-2/5; health -1; WW -5; other religions happy -1; SR GP -20; no other religions spread; happy -2..+1 (Einsteins Laboratory / University Of Sankore); specialist commerce percent (Scientist) | 32 / -161 |

### Society

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
|  | - | Primitive | default | - | C -5/-5/-5/-5; capital C -5/-3/-5/-3; maintenance +2/+2; health -2; food to grow +10%; happy -1..+1 (Worldview Slavery Active / Worldview Cannibalism Active / Effect Emancipation Proclamation) | -32 / -59 |
|  | 13 | Tribal | Prehistoric | Low | Y 2/2/1; C -1/-1/-1/-1; capital C -2/-1/-1/0; maintenance +20/+20; WW +10; food to grow +10%; corporations +1; happy -1..+1 (Worldview Slavery Active / Worldview Cannibalism Active / Effect Emancipation Proclamation); production +20 (Tribe and 4 more); improvement yields (Hunting Camp and 5 more) | 692 / 719 |
|  | 21 | Caste System | Ancient | Low | Y 3/3/2; C 2/1/0/2; capital C 1/1/0/2; maintenance +15/+15; largest cities -1; GP -10; XP +2; military +5; workers +5; SR happy +1; corporations +10; unlimited Merchant, Scientist, Engineer; improvement yields (Mine and 10 more) | 689 / 737 |
|  | 33 | Bourgeois | Classical | Medium | Y 0/6/4; C 3/0/3/0; capital C 3/1/3/5; maintenance +15/+15; happy -1; health -2; WW +5; workers +5; corporations -10; happy -2..+3 (Slave Market and 19 more); health -2..-1 (Foundry and 5 more); production +20 (Butchery and 4 more); improvement yields (Plantation and 8 more) | 710 / 564 |
|  | 35 | Proletariat | Classical | Medium | Y 5/5/2; C 2/2/0; capital C 3/3/2/0; maintenance +10/+15; happy +1; health +1; WW +5; GP +5; workers +20; upgrades +5; corporations +10; happy -2..+2 (Agora and 8 more); production +20 (Granary and 10 more); improvement yields (Workshop and 10 more) | 788 / 999 |
| new | 38 | **Citizen Body** | Classical | Medium | maintenance +0/+10; happy +1; GP +10; food to grow +10%; free 1 Artist | 212 / 374 |
|  | 43 | Feudal | Medieval | Medium | Y 3/3/1; capital Y 4/3/5; C 2/2/2/2; capital C 4/-2/-1/2; maintenance +10/+10; health -1; WW +5; GG +10; XP +1; workers -5; upgrades -5; free military upkeep 15; SR buildings +5; SR units +5; corporations +4; happy -1..+1 (Worldview Cannibalism Active / Effect Emancipation Proclamation); production +20 (Walls and 9 more); improvement yields (Farm and 1 more) | 553 / 553 |
| new | 48 | **Estates of the Realm** | Medieval | Medium | maintenance +0/+10; GP -10; SR happy +1; free 1 Priest | 215 / 329 |
|  | 57 | Egalitarian | Renaissance | Medium | Y 3/3/0; C 2/2/5/-2; capital C 0/0/2/-2; maintenance +20/+20; anger -25%; WW +20; GP +20; GG -5; military -5; workers -5; upgrades -5; routes +1; other religions happy +1; SR GP -5; corporations +3; unlimited Artist; happy -5..+3 (Slave Market and 13 more); health +2 (Burning Man); improvement yields (Cottage and 6 more) | 352 / 798 |
|  | 59 | Nationalist | Renaissance | Medium | C 4/4/4/4; capital C 3/4/4/4; per specialist 0/0/0/1; maintenance +10/+10; happy -2; anger -20%; WW -10; GG +10; military +10; workers +20; upgrades +20; SR buildings +5; corporations +4; no foreign corporations; happy -5..+3 (Bunker and 12 more) | 265 / 471 |
|  | 66 | Marxist | Industrial | Medium | Y -2/2/-2; trade Y 1/1/2; C -3/0/-5/3; capital C 2/1/0/4; maintenance +20/+20; largest cities -1; free military upkeep 15; free civilian upkeep 21; 1 free specialist; corporations +5; no corporations; happy -5..+1 (Worldview Slavery Active / Worldview Cannibalism Active / Effect Emancipation Proclamation); health -1..+1 (Foundry and 5 more) | 94 / -182 |
| new | 78 | **Open Society** | Atomic | High | C 0/7/3/-5; maintenance +0/+10; WW +25; food to grow -10%; free 1 Scientist | 280 / 280 |
| new | 87 | **Network Society** | Information | High | C 0/5/-8/3; per specialist 0/1/0/0; maintenance -15/+0; routes +2; AI weight 8 | 270 / 270 |
|  | 102 | Corpor-Nation | Nanotech | High | Y 2/1/2; capital Y 0/3/4; trade Y 3/3/3; C 3/2/-5/4; maintenance +10/+10; anger +15%; health -1; workers +10; upgrades +5; corporations -10; happy -5..+1 (Worldview Cannibalism Active / Effect Emancipation Proclamation) | -44 / -435 |
|  | 117 | Biological Castes | Transhuman | High | Y 5/5/5; C 3/2/-50/3; per specialist 1/0/0/0; maintenance +10/+10; largest cities -1; GP -50; XP +3; improvement yields (Mine and 10 more) | 608 / 544 |

### Justice

| | x | civic | era | upkeep | lines | AI 15 cities (spare / tight) |
|---|---|---|---|---|---|---|
| new | - | **Blood Feud** | default | - | - | 90 / 90 |
| new | 27 | **Trial by Ordeal** | Ancient | Low | C 0/-2/0/0; SR happy +1; AI weight 3; crime -2 | 111 / 224 |
| new | 34 | **Written Codes** | Classical | Medium | trade Y 0/0/3; maintenance +0/-5; AI weight 3; production +20 (Courthouse); crime -3 | 131 / 131 |
| new | 44 | **Jury Trial** | Medieval | Medium | maintenance +0/+5; AI weight 3; unlimited Lawyer; happy +1 (Courthouse / Local Courthouse); crime -3 | 106 / 187 |
| new | 53 | **Inquisitorial Courts** | Renaissance | High | maintenance -10/+0; happy -1; AI weight 2; free 1 Investigator; crime -4 | 249 / 87 |
| new | 53 | **Penal Colonies** | Renaissance | Medium | workers +10; food to grow +10%; AI weight 6; production +20 (Settler / Colonist / Pioneer); crime -6 | 156 / 156 |
| new | 68 | **Penitentiaries** | Industrial | High | Y 0/2/0; AI weight 8; health -1 (Jail); production +20 (Jail); crime -10 | 200 / 200 |
| new | 78 | **Rehabilitative Justice** | Atomic | High | C -3/0/0/0; happy +2; AI weight 6; crime -6, education +3 | 117 / 405 |
| new | 101 | **Predictive Policing** | Nanotech | High | C 0/0/-5/10; anger +5%; AI weight 4; free 2 Investigator; crime -12 | 440 / 318 |
| new | 106 | **Synthetic Jurists** | Nanotech | High | C 5/0/0/0; maintenance -10/-10; GP -10; AI weight 10; crime -12 | 232 / 232 |

## Why each civic looks the way it does

**Government.** The live line is Monarchy / Republic / Theocracy / Democracy / Technocracy: broad yields, +1 to +3
happiness, a trade route, heavy maintenance.
- *Oligarchy* (between Republic x35 and Theocracy x42): the treasury government. A free Merchant in every city and
  richer trade routes at low upkeep; no yields, no trade route, -1 happy. Better than both neighbours in upkeep and
  specialist gold, worse in growth, production and contentment.
- *Merchant Republic* (between Theocracy x42 and Democracy x60): a free Merchant, the trade route its neighbours also
  have, wooden ships and trade units 20 percent cheaper (the Arsenal), other military units 10 percent dearer ("weak on
  land": a military unit that is also a wooden ship nets +10), city-count +20 (a city and its outposts). I dropped a
  trade-yield line to stay at four; see doubt 6.
- *Constitutional Monarchy* (two columns before Democracy): Democracy's lines at about two thirds, +2 happy instead of
  +1, war weariness -10 where Democracy has +10, medium instead of high upkeep; no great people, no trade route.
- *Liquid Democracy* (one column before Technocracy): the answer to unhappiness in very large cities: 10 percent of the
  citizens fewer angry (Democracy -5, Egalitarian -25 in another category), great people +20, research and culture; war
  weariness +30 and espionage -5 are the price of a state that can change its mind at any moment. Technocracy stays far
  stronger in output (four free specialists); this is the other pole. See doubt 3.

**Rule.**
- *Satrapies* (beside Meritocracy x36): the only Rule civic that lowers distance maintenance (-10; Polystate, much
  later, lowers the city-count), plus tribute (gold +4) and a free Noble; culture -3 (the provinces keep their own ways) and -1 happy in the
  largest cities (the satrap who grows too strong). Meritocracy stays better for a compact empire.
- *Subsidiarity* (Atomic, between Federalism and the Nanotech pair): city-count -15 and distance -5, +1 happy in every
  city with a hall or council (the four-building chain, engine check 4), yields +4; military production -15. Federalism
  keeps better yields and commerce.

**Power.** The category has no civic at all between the default and column 28.
- *Council of Elders* (x9): the first real Power civic, deliberately small: +1 happy, research and culture +2, great
  people +5 (Strongman has -5), military production -5, distance +5. It must beat Strongman for the AI even with
  happiness to spare; by my estimate it does, narrowly, from 6 cities on (42 against 39; 96 against 60 at 15). The
  bench has since measured 10 against 25 at two cities.
- *Mandate of Heaven* (x35, beside Legislature): +2 happy, food +3, research +3 (the calendar office); war weariness
  +20, the opposite of Sovereignty's -10: the mandate is lost in a long war.
- *Rule of Law* (x44): commerce +4 in every city (secure property), improvements grow 10 percent faster, +1 happy;
  military production -10 (Magna Carta limited what the crown could take). No crime line: that belongs to Justice.

**Military.** Nothing lies between Tribal Warfare (x15) and Conscription (x33); the Renaissance has only Voluntary.
- *Warrior Caste* (x21): quality: +2 XP, great generals +15; military production -10 and a medium upkeep where the
  neighbours pay low. No maintenance line.
- *Standing Army* (x54, one column before Voluntary): readiness: +5 XP (Voluntary +7), military production +15, war
  weariness -20; gold -4 percent and high upkeep. The AI will mostly prefer Voluntary (doubt 5).
- *Mass Mobilization* (x60): numbers: military production +20, the draft (5), great generals +20 (careers open to
  talent); food and commerce -3, production +3 - the live Marxist civic has exactly this -2/2/-2 shape.

**Religion.** Between Folklore (x5) and Secularism (x51) the live game offers no civic without a state religion.
- *Mystery Cults* (x33): no state religion; +1 happy in every city, culture +4, route commerce +3, espionage -3 (closed
  brotherhoods), low upkeep. See doubt 7 for the per-religion line it first had.
- *Monastic Orders* (x45, beside Free Church and Inquisitorial): a state church of scholars and farmers: research +4,
  culture +2, workers +10, state-religion buildings +10, education +3; gold -3 (land in the dead hand pays no dues).
  `iAIWeight` 3 because part of its point is the education property.
- *Religious Toleration* (x53, beside Secularism): keeps the state religion AND gives +1 happy per other religion, great
  people +10 (refugees), gold +4, research +2; high upkeep and city-count +10. Secularism is cheaper and has no state
  church to defend.

**Society.** The live civics here are the richest of all (yields, long improvement lists); the AI rates them at 40 to 60
per city. Nothing live lies between Marxist (x66) and Corpor-Nation (x102).
- *Citizen Body* (x38): a free Artist (the chorus a rich citizen paid for), great people +10, +1 happy; cities grow 10
  percent more slowly (a guarded roll), city-count +10.
- *Estates of the Realm* (x48): a free Priest, +1 happy with the state religion; great people -10 (rank fixed at
  birth), city-count +10.
- *Open Society* (x78): research +7, culture +3, a free Scientist, cities grow 10 percent faster; espionage -5, war
  weariness +25, high upkeep, city-count +10. Egalitarian (Renaissance) keeps the happiness and great-people role.
- *Network Society* (x87): distance -15, two trade routes, research +5, +1 research per specialist; culture -8.

**Justice.** A ladder of ten real institutions. Later ones are not simply better:

| civic | crime per city | what else | price | the empire it suits | AI weight |
|---|---|---|---|---|---|
| Blood Feud | 0 | - | - | (default) | - |
| Trial by Ordeal | -2 | +1 happy where the state religion is | research -2 percent; low upkeep | small, devout, early | 3 |
| Written Codes | -3 | route commerce +3, city-count -5, Courthouse +20 percent | medium upkeep | traders with many cities on a budget | 3 |
| Jury Trial | -3, and -1 for every Lawyer | +1 happy per Courthouse, unlimited Lawyers | city-count +5; medium | empires short of happiness; specialist cities | 3 |
| Inquisitorial Courts | -4 and -4 (free Investigator) | distance -10 | -1 happy; high | far-flung, centralised | 2 |
| Penal Colonies | -6 | Settler / Colonist / Pioneer +20 percent, workers +10 | growth 10 percent slower; medium | still expanding | 6 |
| Penitentiaries | -10 | production +2, Jail +20 percent | -1 health per Jail; high | industrial cities with a crime problem | 8 |
| Rehabilitative Justice | -6 | +2 happy, education +3 | gold -3 percent; high | rich and unhappy | 6 |
| Predictive Policing | -12 and -8 (two free Investigators) | espionage +10 | 5 percent of citizens angry, culture -5; high | many middle-sized cities; spy states. Bad for megacities | 4 |
| Synthetic Jurists | -12 | distance -10, city-count -10, gold +5 | great people -10; high | the largest empires | 10 |

Two details of the lists: Penal Colonies names the three Earth settlers by unit (Settler, Colonist, Pioneer), not the
unit combat class, which would also cheapen the air and space settlers and the pack's worldships; Jury Trial names
both the Courthouse and the later Local Courthouse, which do not replace each other, so a city with both has +2.

For scale: a citizen adds 2.5 crime a turn on Noble (`Assets\XML\GameInfo\CIV4HandicapInfo.xml:456-470`: population x
5 / 2), a live Courthouse removes 10, a Jail 70, a Police Station 40 (`explore.py b`). A civic's -3 to -12 is a real share in a city of 10 to 30 and nothing in a megacity; there the other
lines decide (5 percent anger is 15 angry faces at 300 citizens; maintenance and gold percent do count).
Blood Feud is neutral, not a penalty like the fifteen live defaults - it has to be, because an old save receives it
without its effects being applied. Every Justice civic is therefore a small net gain for whoever has the technology.

## Results of the checkers

As of the evening of 2026-11-14 (after stage 1 in the real game):
- `python _work\verify_tv.py`: **ERRORS: 0   WARNINGS: 0   NOTES: 11**.
- `python HorizonsDev\tools\hz_validate.py HorizonsDev\staging\TV`: **ERRORS: 0   WARNINGS: 1** - Mass Mobilization's
  `iAIWeight` -8 of "After stage 1", which that tool measures against its rule "use 2 to 10". It is deliberate and the
  coordinator accepted it; the tool needs the exception, not the batch a change.
- `python _work\selftest_tv.py`: **SELFTEST: 60 of 60 caught** (unknown building / unit / unit combat / specialist /
  flavour / property / upkeep / technology / option; forbidden, unlisted and misspelt tags, the specialist commerce
  percent tag; a tech-less civic in an old option; the default with an upkeep, with an effect, not first, missing or
  doubled; a civic that is free to adopt or whose anarchy differs from its category's; a bench weight changed or
  dropped, a weight outside its range; a non-constant property line; list lengths; ranges; plan, text and art faults).

Notes of the checker (values inside the whitelist, outside the narrower per-era table of section 3 of the engine notes):
1. Satrapies distance -10 (live Classical civics +2 to +20): the bonus IS the civic; the whitelist allows -5 to -15.
2. Subsidiarity distance -5 (live Atomic +5 to +20): the same.
3. Subsidiarity city-count -15: the same; Polystate has -50 two eras later.
4. Network Society distance -15 (live Information +10 to +15): the same.
5. Written Codes city-count -5 (live Classical +2 to +20): published law makes administration cheaper; the smallest
   bonus the whitelist names.
6. Written Codes has no negative line: its price is the step from low to medium upkeep and what it lacks beside its
   neighbours (no happiness line).
7. to 9. The three bench weights (Mass Mobilization -8, Liquid Democracy +10, Network Society +8), each printed with
   its reason.
10. and 11. Predictive Policing and Synthetic Jurists have `iAnarchyLength` 2 in a category without live civics to
   follow (house rule 10).

## After the coordinator's review (2026-11-14)

Accepted as staged: the counting rule (maintenance is part of the price), the three celebration keys,
`bDisallowInquisitions` left out, the cosmetic points. The AI estimates stand until the bench measures
`AI_civicValue`; the texts get an independent fact check (doubt 14 keeps the list of figures).

Changed on request, in the table of `gen_tv.py`, everything regenerated:
- **Oligarchy**: one free Merchant (was a Noble and a Merchant); strategy text and flavour follow.
- **Estates of the Realm**: one free Priest (was a Priest and a Noble); strategy text and flavour follow.
- **Liquid Democracy**: anger -10 percent of citizens (was -15).
- **Mystery Cults**: `iCivicHappiness` +1 (was `iNonStateReligionHappiness` +1, which without a state religion is +1
  for every religion in the city); still no state religion, culture +4, espionage -3, route commerce +3; strategy text
  follows.

`SpecialistCommercePercentChanges` (finding of author TI): **no civic of this batch uses it or ever did.** The
specialist tags here are `FreeSpecialistCounts` (8 civics), `SpecialistValids` (Jury Trial) and
`SpecialistExtraCommerces` (Network Society). I read both places and the finding holds: the civic switch books
specialists x value in hundredths (`CvPlayer.cpp:27757-27774`), a specialist change books base x (100 + value)
(`CvCity.cpp:5244-5263`). `verify_tv.py` now refuses the tag with that reason and the self-test has a case for it.
Two side remarks about LIVE behaviour, neither caused by this batch:
- A free specialist enters a city through the same `processSpecialist` as an assigned one (`CvCity.cpp:13967-13990`).
  Where a LIVE civic carries that tag for the specialist (Confederacy for Merchants; State Church, Theocracy, Free
  Church and Inquisitorial for Priests; Antireligion and Technocracy for Scientists), the free Merchant, Priest or
  Scientist of a new civic shares the live civic's drift exactly as an assigned one does.
- UNVERIFIED in the game: in that function the running total is not reset between the four commerce types
  (`CvCity.cpp:5244-5263`), so for a specialist with two commerce types (Artist research 1 / culture 4, Noble gold 2 /
  culture 1, Spy research 1 / espionage 4) the second type is booked with the first added in. If a city's hover
  confirms it, an Artist is worth 5 culture, not 4 - live behaviour for every such specialist, free or assigned.

## After stage 1 in the real game (2026-11-14, evening)

The bench owner's report is `HorizonsDev\bench\TAPESTRY_TESTS.md`. For this batch: the module civic-option file loads
(Justice is category 16, column title "Just."), every player holds Blood Feud, each of the 28 other civics was adopted
and dropped by script with every total back at its start, anarchy for a single switch is 2 turns (3 for the two
Nanotech ones), the civics screen and the Foreign Advisor show the new civics. The fact checker's six corrections of
pedia wordings (`_work\factcheck_TV.md`) are in `gen_tv.py` and stay.

### 1. Anarchy - nothing to change in this batch

Rule: only the effect-free default of a new category is free to adopt; every other new civic has the `iAnarchyLength`
that is most common among the non-default live civics of its category.

| category | `iAnarchyLength` of its non-default live civics (value x how many) | the rule gives | this batch |
|---|---|---|---|
| Government | 1 x 11, 2 x 1 | 1 | 4 civics, all 1 |
| Rule | 1 x 8, 2 x 3, 3 x 2, 4 x 1 | 1 | 2 civics, both 1 |
| Power | 0 x 2, 1 x 8, 3 x 2 | 1 | 3 civics, all 1 |
| Military | 0 x 4, 1 x 4, 2 x 3, 3 x 1, 5 x 1 | 1 (0 and 1 tie; 0 is ruled out) | 3 civics, all 1 |
| Religion | 0 x 2, 1 x 8, 2 x 1 | 1 | 3 civics, all 1 |
| Society | 1 x 9, 2 x 3 | 1 | 4 civics, all 1 |
| Justice (new) | none | at least 1 | Blood Feud 0 (no tag at all); seven civics 1; Predictive Policing and Synthetic Jurists 2, the most common value among the live civics of the Nanotech era |

No civic of this batch was among the 17 that cost no anarchy (`bench\out\r7a\civics_g3.tsv`: all 28 show 2 or 3 turns).
The rule is now rule L of `verify_tv.py`, with three cases in the self-test.

### 2. What the AI wants - three weights changed, two named civics left as they are

The coordinator accepted this section the same evening with one change, which the table below already shows: the two
late boosts are cut from the rule's 42 and 17 to a cautious 10 and 8. Accepted as they stand: Mass Mobilization's -8,
no weight on Mandate of Heaven and Council of Elders, anarchy 2 for the two Nanotech Justice civics. Great generals
+15 for Mass Mobilization stays a proposal. The bench owner measures the AI's civic values again in grown empires,
with a land unit of the era built; one more round may follow.

What was measured, and what each number is:
- `bench\out\r7a\civic_ai.tsv`: `CyPlayer.AI_civicValue` of all 253 civics for ONE test empire - two cities (12 and 8
  citizens), every technology but the capstone, the default civic in every category, at peace, on a Duel map in the
  first turns of a new game.
  One point of `iAIWeight` is two points of value there. `python _work\bench_ai.py` prints the table below from it.
- `bench\out\r7late\logs\BBAI.log`: the AI's own ratings in its first revolutions at an Industrial-era start - six
  civilizations on a Small map, one city each, turns 740 to 743.
- `bench\out\r7ai\logs\BBAI.log`: the same for 60 turns from a Prehistoric start - the same six, one city each to the
  end, by then in the Medieval or Renaissance era.

| category (civics, median of `civic_ai.tsv`) | civics of this batch: value (rank) |
|---|---|
| Government (17, median 109) | Constitutional Monarchy 69 (13), Merchant Republic 59 (14), **Liquid Democracy 25 (15)**, Oligarchy 22 (16) |
| Rule (17, median 55) | Subsidiarity 55 (9), Satrapies 28 (14) |
| Power (16, median 24.5) | Mandate of Heaven 31 (4), Council of Elders 10 (12), Rule of Law 10 (13) |
| Military (17, median 83) | Mass Mobilization 1236 (2: the draft, see below), Standing Army 60 (13), Warrior Caste 51 (14) |
| Religion (15, median 36) | Mystery Cults 32 (10), Religious Toleration 18 (13), Monastic Orders 16 (14) |
| Society (17, median 56) | Citizen Body 56 (9), Open Society 43 (12), Estates of the Realm 32 (14), **Network Society 22 (16)** |
| Justice (10, median 31.5) | Predictive Policing 67, Rehabilitative Justice 51, Penal Colonies 48, Penitentiaries 39, Synthetic Jurists 35, Jury Trial 28, Inquisitorial Courts 27, Written Codes 26, Trial by Ordeal 17, Blood Feud 12 |

**Changed (`gen_tv.py`, column `ai`; listed with their reasons in `BENCH_WEIGHTS` of `verify_tv.py`):**

| civic | `iAIWeight` | why |
|---|---|---|
| Liquid Democracy | 0 -> 10 | The rule for late civics (technology of the Information era or later; value under half the category's median: raise it to the median): 25 against a median of 109 over the 17 Government civics, and the weight that reaches the median in that two-city empire is (109 - 25) / 2 = 42 a city. That was my answer; the coordinator cut it to 10, because a weight counts per city - 42 is 630 points at 15 cities - and the two-city empire under-counts what the live civics gain with size (maintenance lines count nothing below four cities). With 10 the civic stands at 45 in that empire. Its own lines are nearly invisible to the AI: the anger line counts only where cities are unhappy, percent commerce is worth 0.3 to 0.4 a point a city. |
| Network Society | 0 -> 8 | The same rule: 22 against a Society median of 56, so (56 - 22) / 2 = 17 a city would reach the median; cut to 8 by the coordinator for the same reason. With 8 it stands at 38 in that empire. |
| Mass Mobilization | 0 -> -8 | The tag the AI overrates is `iGreatGeneralRateModifier` (engine check 9): +20 percent is booked at 2 x F - 100 points with ten military units, 160 with forty - in an empire of any size, where a city itself counts 6. At the Industrial start (one city each) that was about 100 of the 105 to 116 points the five leaders gave the civic before their own flavours. The weight takes 8 a city off. |

Mass Mobilization's 1236 in `civic_ai.tsv` is not a rating of the civic: about 1,100 of it is the draft term measured
in an empire that owns every technology while the best land unit ever built in that game is a Prehistoric one (engine
check 10). The live civics with a usable draft stand at the same height there: Conscription 1290, Vassalage 1248,
Universal Empire 1229, Martial Law 1161 (on that Duel map a draft of 3 rounds down to none, so Legislature, 28, has
no such lump). Mass Mobilization stands 54 below Conscription in that table.

What the logs of the Industrial start show (run `r7late`; values as logged): on the first look five of six leaders took
Mass Mobilization - Kongo 111, Hittites 116, Korea 121, Rome 131, Mapuche 154, which is 105 to 116 before the leaders'
flavours (military x 8 + production x 2) - where the default, Militia, stood at 16 to 22; Gustavus Adolphus took
Conscription at 203. Two turns later the two leaders who pay no anarchy went on from Mass Mobilization (116 and 111)
to Vassal Levies (119 and 117), still with one city. So at such a start Mass Mobilization and Vassal Levies lie within
a few points of each other. Voluntary, the live civic of Mass Mobilization's own era, was never logged; its great
general lines are booked at three quarters of Mass Mobilization's, Conscription's at half, Vassal Levies' at three
eighths. With -8 the civic stands at 103 and 108 for the two leaders without a matching flavour - under Vassal
Levies - and at 113 to 146 for the other three: still a choice for a leader who leans to the military, no longer
everybody's. That is the intent; whether it comes out so is for the next measurement.

What the weight does not do: in an ordinary empire, with three military units a city instead of ten behind one city,
my estimate had Mass Mobilization at Voluntary's level at one and two cities and below it from three on, and below
Conscription and Vassal Levies at every size, before the change (at eight cities 165 against Voluntary 243,
Conscription 174, Vassal Levies 419: free experience counts by population, three free Nobles by city). There the AI
did not choose it and does not now. I did not go further than -8: at -20 no AI would take the civic anywhere.

**Left as they are, against the request - the logs do not show them overrated:**

- *Mandate of Heaven.* Kongo's own ratings (run `r7ai`, one city): Mandate of Heaven 41 to 51 against Matriarchy 34
  to 54 and Sovereignty 44 to 52 - it sits INSIDE the band of the live Ancient civics, and Rome rated the live civic
  of its own era, Legislature, at 61 to 66. In `civic_ai.tsv` it is 31 against Legislature 28 and Separation of Power
  48 (two eras later): beside the first, clearly below the second - the position asked for. What moved from turn to
  turn in Kongo's switches was mostly Matriarchy (39, 34, 40, 54; its growth line is re-read every turn, engine check
  11) and Sovereignty (52, 44), not Mandate of Heaven (47, 41, 51, 51, 51, 51). Kongo's leader is Spiritual, pays no
  anarchy and acts on a difference of one point (engine check 14); the four leaders who pay anarchy never took the
  civic, nor did the other Spiritual one. A weight of a few points either way leaves it in that band, where such a
  leader follows every change of a point; a weight of ten takes it out below (never chosen) or above (Kongo's fixed
  choice). For Kongo 14 of its points are flavour (religion 2 x the leader's 5, science 2 x 2) - the handle I would
  turn first if the coordinator wants it out of that leader's reach.
- *Council of Elders.* Kongo's log: Strongman 23, Council of Elders 24 - then Matriarchy at 67 one turn later: a
  switch for one point by a leader who pays nothing for switching, not a civic the AI is drawn to. In `civic_ai.tsv`
  it is 10, under half the median of its category and below the default it replaces (25; my reading: the default's +5
  percent great generals alone is booked at 5 to 45 points, engine check 9). No other AI took it in 60 turns.

**Not touched, for the next round to decide:** four civics that are not late are also under half their category's
median in `civic_ai.tsv`: Oligarchy 22, Council of Elders 10, Rule of Law 10, Monastic Orders 16. In run `r7ai` no AI
that pays anarchy adopted any civic of this batch in the six old categories; in Justice four of six went from Blood
Feud to Written Codes and the two Spiritual ones to Trial by Ordeal.

## Doubts and things the coordinator must decide

1. **The counting rule** (house rule 2): maintenance beside the 2 to 4 lines. Cutting it is one edit per civic.
2. **Free specialists** in 8 of 28 civics (13 of 183 live civics have one). DECIDED at the review: Oligarchy keeps the
   Merchant only and the Estates the Priest only. A player who chases them can now hold Oligarchy, Satrapies, Estates
   and Inquisitorial Courts together: 4 per city (it was 6) on top of the 5 the live game already allows at that
   point (Prophets 2, Vassal Levies 3), each with 3 great-people points (Merchants feed Great Merchants,
   Investigators Great Detectives, and so on; the Noble's points have no type). Every one of those choices gives up
   a stronger general civic, but the stack is still worth a look in a real game.
3. **Liquid Democracy's anger line.** DECIDED at the review: 10 percent off (it was 15). In a 300-citizen orbital that
   is 30 faces; with Egalitarian (-25) and Phronesis (-25) a late empire reaches -60 percent (live content alone: -55
   with Democracy). It remains the one number of the batch that matters at megacity scale.
4. **AI ratings.** MEASURED on the bench since (section "After stage 1"): in a two-city empire with every technology
   no civic of this batch is the AI's first choice in an old category, and most stand in the lower half; in 60 turns of
   AI play nobody who pays anarchy took one in an old category. The comparison tables above are still my estimates
   (they now include the three weights and the draft term).
5. **Standing Army** is rated 60 on the bench against Voluntary's 78 (two cities) and about 190 against 445 by my
   estimate for 15 cities: the AI values experience by population and almost nothing else military. I kept it honest
   (a civic for long wars) rather than buy the AI with a free specialist.
6. **Merchant Republic** names `UNITCOMBAT_TRADE` and `UNITCOMBAT_WOODEN_SHIPS`. The first also holds the pack's own
   freighters up to the Stellar era (they get 20 percent off under a Medieval government - harmless, but said here);
   the second ends with the Man-of-War, so half of that line dies in the Industrial era. A route-yield line (4/0/5, food
   from the sea) was my first choice and fell to the four-line limit.
7. **Mystery Cults.** DECIDED at the review: a flat +1 happy. My first version gave +1 for every religion in the city
   from column 33, where the live game first does so at column 43 (Free Church) and 51 (Secularism), and with
   Egalitarian later that would have been +2 per religion.
8. `bDisallowInquisitions` would be logical on Religious Toleration and Mystery Cults (Secularism has it). It is not on
   the whitelist and only acts with the Inquisitions option, so I left it out.
9. **Dynamic civilization names**: a Constitutional Monarchy is not named a kingdom (the Python tests `CIVIC_MONARCHY`
   by name) and becomes a "Republic" as soon as a civic of another category has `bCanDoElection` (Legislature). Cosmetic
   and only with that option; a fix would be in `DynamicCivNames.py`, not here.
10. **One popup per technology.** Human Rights brings three civics of this batch (Subsidiarity, Open Society,
    Rehabilitative Justice) and one of TI; Citizenship two here and two there; Common Law two here. The engine offers only
    the last one in its "new civic" popup (`CvTeam.cpp:5576-5590`); the others are simply available.
11. **Three extra text keys** for the celebration messages (house rule 8).
12. "Inquisitorial Courts" (Justice) stands beside the live Religion civic "Inquisitorial". The names are the plan's.
13. **Network Society** gives two trade routes (the whitelist's late value; the live Plutocracy does at the next era).
    An orbital city that is not joined to others by trajectory routes gets nothing from it.
14. Texts: I kept to what I am sure of and softened three numbers on review (the Arsenal's speed, Prussia's army
    budget, the count of Huguenot strongholds). CHECKED since by the independent fact checker (`_work\factcheck_TV.md`):
    six wordings corrected, among them Darius's couriers; the other figures of this list stand (Louis XIV's "about four
    hundred thousand men on paper", "about three quarters of a million" for 1794, Sparta's 8,000 and "fewer than a
    thousand", "some fifty thousand" and "about 162,000" convicts, "some 200,000 Huguenots").
15. **The two late weights are a cautious first step.** The rule (a late civic under half its category's median is
    raised to that median) gives +42 for Liquid Democracy and +17 for Network Society in the two-city test empire; the
    coordinator cut them to +10 and +8 (2026-11-14), because `iAIWeight` counts per city: +42 would be 630 points at 15
    cities and 1,680 at 40, and every large AI would run Liquid Democracy whatever else is true. With +10 and +8 the
    two civics stand at 45 and 38 in the test empire, still under their medians (109 and 56) - they are the first
    candidates for another step once the AI's values are measured in grown empires. (The medians are over ALL civics
    of the category in the file, new ones and the default included; over the old ones alone Government is 184.)
16. **Mass Mobilization's weight is a compromise.** What the AI overrates is a flat amount (great generals, engine check
    9), the weight is per city: -8 puts the civic under Vassal Levies at a one-city late start for a leader without a
    military flavour, and is far more than needed at eight cities, where by my estimate the AI does not choose the
    civic anyway. The exact cure would be player-facing, so I only name it: great generals +15 instead of +20 would
    book that line exactly like Voluntary's (10 + 10 domestic) at every size, and the weight could go; the coordinator
    keeps this as a proposal. A flat AI-only handle also exists: its military flavour 8 (Voluntary 5, Conscription 7).
17. **Mandate of Heaven and Council of Elders are unchanged** although the request named them: the AI's own logs show
    them inside, not above, the band of their live neighbours ("After stage 1"). The coordinator agreed (2026-11-14).
    It does not stop a leader who pays no anarchy from changing civics for a point - that is not a matter of these
    two civics.
18. `hz_validate.py` warns about Mass Mobilization's -8 (its rule is 2 to 10).

## For the game tests

On top of G0-G10 of the engine notes, for this batch:
- adopt and leave each civic with `FreeSpecialistCounts` once and read `city.getFreeSpecialistCount` in two cities, one
  founded after the switch (G3 round trip);
- Mystery Cults: the state religion is dropped on adoption, +1 happy in every city; Religious Toleration: the state
  religion is kept and every other religion in a city gives +1;
- Liquid Democracy and Predictive Policing in a megacity: the anger line on the happiness hover;
- Jury Trial: Lawyer slots open in the city screen; Subsidiarity: +1 happy with a Metropolitan Administration, still +1
  only when an older hall also stands;
- Penal Colonies: the production hover of a Settler shows +20 percent (the list is resolved in pass 3; a wrong name is
  dropped without a message - the three names are live Types, checked);
- the Foreign Advisor column "Just." and the civics screen in both display types with ten Justice civics;
- `CyPlayer.AI_civicValue` of the 29 beside `_work\compare_TV.txt` - done once (run `r7a`); for the next stage, per
  era: Mass Mobilization against Voluntary, Conscription and Vassal Levies at a Renaissance and an Industrial start
  (the log lines "suggests civic switch ... (values a and b)" of `BBAI.log` are enough), Liquid Democracy and Network
  Society against their categories at an Information start and in an empire of 15 or more cities.

## Sources of the texts

The texts were written from what I know of the standard accounts and say only what those agree on. I did not open
the works below in this session (no web search was made); they are where each statement can be checked, primary
documents first. A fact check by a second agent is welcome - doubt 14 names the numbers most worth it.
- Oligarchy: Aristotle, Politics II.11 and IV (Carthage, the Hundred and Four; wealth as a title to office); Justin 19.2
  (the court over the generals); the closing of the Venetian Great Council 1297 and the Libro d'Oro (F. C. Lane, Venice:
  A Maritime Republic, 1973).
- Merchant Republic: Lane (the Arsenal, the convoys, grain); the Novgorod veche and posadnik, the annexation of 1478;
  P. Dollinger, The German Hansa.
- Constitutional Monarchy: Bill of Rights 1689 (text); Swedish Instrument of Government 1719-20; Constitution of 3 May
  1791; Thiers in Le National, 1830 ("le roi regne et ne gouverne pas").
- Liquid Democracy: C. L. Dodgson, The Principles of Parliamentary Representation (1884); G. Tullock, Toward a
  Mathematics of Politics (1967); J. C. Miller, "A program for direct and proxy voting in the legislative process",
  Public Choice 7 (1969); the Pirate Party of Germany's use of delegated-voting software from 2010.
- Satrapies: Herodotus 3.89-95 (the districts and tribute), 5.52-53 and 8.98 (the Royal Road and the couriers);
  Xenophon, Cyropaedia 8.6 (garrison commanders; the king's eyes); the satraps' revolt of the 360s BC.
- Subsidiarity: Althusius, Politica (1603); Pius XI, Quadragesimo Anno (1931), paragraph 79; European Charter of Local
  Self-Government (1985); Treaty on European Union (Maastricht, 1992), article 3b.
- Council of Elders: Iliad and Odyssey (the gerontes); Deuteronomy 21-22, Ruth 4; Plutarch, Lycurgus (the gerousia).
- Mandate of Heaven: Book of Documents ("Announcement to Kang": the Mandate is not constant); Mencius 1B8.
- Rule of Law: Aristotle, Politics III.16; Magna Carta 1215, chapters 12, 28-31, 39; Bracton, De Legibus ("quia lex
  facit regem"); A. V. Dicey, Law of the Constitution (1885).
- Warrior Caste: Rigveda 10.90; Herodotus 2.164-168 and 7.234; Aristotle, Politics II.9; Hideyoshi's edicts of 1588 and
  1591.
- Standing Army: the compagnies d'ordonnance of 1445; Maurice of Nassau's drill (J. de Gheyn, 1607); J. A. Lynn, Giant of
  the Grand Siecle (the French army's size).
- Mass Mobilization: decree of the National Convention, 23 August 1793 (text).
- Mystery Cults: Homeric Hymn to Demeter; Cicero, De Legibus 2.36; Apuleius, Metamorphoses 11; Livy 39.8-19 and the
  senatus consultum de Bacchanalibus (186 BC).
- Monastic Orders: Rule of St Benedict; the Statute of Mortmain 1279.
- Religious Toleration: the decree of the diet of Torda (1568); Confederation of Warsaw (1573); Union of Utrecht (1579),
  article 13; Edict of Nantes (1598) and of Fontainebleau (1685).
- Citizen Body: Aristotle, Constitution of the Athenians 26.4 (the law of 451/450 BC); the Constitutio Antoniniana;
  Acts 22:25-29.
- Estates of the Realm: Adalbero of Laon, Carmen ad Rotbertum regem; the Cortes of Leon 1188; the Estates General of
  1302; the Swedish Riksdag of the Estates to 1866.
- Open Society: H. Bergson, Les deux sources de la morale et de la religion (1932); K. Popper, The Open Society and Its
  Enemies (1945); Universal Declaration of Human Rights, articles 13 and 19.
- Network Society: M. Webber, "Order in Diversity: Community without Propinquity" (1963); J. van Dijk, De
  Netwerkmaatschappij (1991); M. Castells, The Rise of the Network Society (1996); M. Granovetter, "The Strength of Weak
  Ties" (1973).
- Blood Feud: the laws of Ethelbert of Kent; Njal's saga; the Kanun of Leke Dukagjini; Aeschylus, Eumenides.
- Trial by Ordeal: Code of Ur-Nammu 13-14; Code of Hammurabi 2; Fourth Lateran Council, canon 18; R. Bartlett, Trial by
  Fire and Water (1986).
- Written Codes: the codes of Ur-Nammu and Hammurabi (epilogue); Draco's homicide law; the Twelve Tables (Livy 3.34;
  Cicero, De Legibus 2.59).
- Jury Trial: Assize of Clarendon (1166); Bushel's Case (1670).
- Inquisitorial Courts: Fourth Lateran Council, canon 8; Constitutio Criminalis Carolina (1532); Ordonnance criminelle
  (1670); J. H. Langbein, Torture and the Law of Proof (1977).
- Penal Colonies: Transportation Act 1718; the First Fleet 1788 and the last convict ship 1868; A. Chekhov, Sakhalin
  Island (1895).
- Penitentiaries: J. Howard, The State of the Prisons (1777); Beaumont and Tocqueville, On the Penitentiary System in the
  United States (1833).
- Rehabilitative Justice: Elmira Reformatory (1876); John Augustus (1841); the Cook County juvenile court (1899); UN
  Standard Minimum Rules (1955); International Covenant on Civil and Political Rights (1966), article 10(3).
- Predictive Policing: G. Mohler and others, "Self-exciting point process modeling of crime", JASA 106 (2011); the
  Chicago Strategic Subject List 2013-2019; K. Lum and W. Isaac, "To predict and serve?" (2016); EU Artificial
  Intelligence Act (2024), article 5.
- Synthetic Jurists: L. T. McCarty, "Reflections on TAXMAN", Harvard Law Review 90 (1977); M. Sergot and others, "The
  British Nationality Act as a logic program", CACM 29 (1986); the internet courts of Hangzhou (2017), Beijing and
  Guangzhou (2018).
