# Batch CA - notes (round 8 "Crescendo", thread "the Arena": sport, games of skill and chance)

Author `r8-ca`, 2026-11-15. Generator `_work\gen_ca.py` (one table; never hand-edit the outputs), checker
`_work\verify_ca.py`. Read-only helpers of my own: `_work\look_ca.py`, `_work\brief_ca.py` (live XML lookups).

Last runs:
* `python content\r8\tools_wip\validate_r8.py staging\CA` -> `ERRORS: 0   WARNINGS: 0` (15 buildings, 73 text keys)
* `python staging\CA\_work\verify_ca.py` -> `verify_ca: 15 buildings (NW 2, REG 9, WW 4), 7 technologies, 3 Athlete
  buildings, 2 space buildings, 0 problems`
* `python content\r8\research\coordinator\names_r8.py --batch CA` -> `batch CA: 0 clash(es)`

## What I made

Technologies (plan rows, unchanged): Ball Games (Anc, cost col 29), Playing Cards (Med, 49), Horse Racing (Ren, 55),
Sports Federations (Ind, 70), Electronic Games (Ato, 85), Game-Playing Machines (Inf, 90), Robot Leagues (Nan, 106).
One direct effect: Ball Games `bGoodyTech:1` (1 of 7; limit 2).

| building | class | technology | cost | effect |
|---|---|---|---|---|
| Cuju Field | REG | Ball Games | 184 | +1 happy, +1 health, 1 Athlete slot; needs Leather; obsolete with Modern Sports |
| Great Ball Court | WW | Ball Games | 1104 | +2 happy, +3 culture (doubles), +1 happy in every city with a Cuju Field or (live) Ball Court, Great Prophet 2, tourism 4; pop 5, Stone, Cuju Field in city |
| Playing Card Maker | REG | Playing Cards | 380 | +1 happy, +2 gold, +1 culture, +2 crime; needs Paper |
| Visconti-Sforza Tarot | WW | Playing Cards | 2280 | +2 gold, +4 culture (doubles), every Playing Card Maker +1 gold +1 culture, Great Artist 2, 50 percent faster with Gold Wares, tourism 4; pop 6, Card Maker in city |
| Racing Stables | REG | Horse Racing | 475 | +2 gold, +1 culture, 1 Athlete slot, mounted units +2 XP; needs Horse and a stable (as the live Animal Race Track) |
| The Jockey Club | NW | Horse Racing | 950 | +4 gold, +2 culture, -5 crime, +1 happy in every city with Racing Stables or (live) Animal Race Track, Great Merchant 1; pop 6, Racing Stables in city |
| Sports Club | REG | Sports Federations | 870 | +1 happy, +1 health, +2 culture, 2 Athlete slots; needs Athletic Fields or a live sports ground; never obsolete |
| Panathenaic Stadium | WW | Sports Federations | 5220 | +4 happy, +3 gold, +6 culture (doubles), 2 FREE Athletes, Great Artist 2, tourism 8; pop 10, Marble, Sports Club or Athletic Fields |
| Olympic Congress (`BUILDING_HZ_CAPSTONE_ARENA`; the Sorbonne congress of June 1894) | NW capstone | Sports Federations | 1740 | every Sports Club and Racing Stables +1 gold +1 culture; +2 gold +4 culture, Great Artist 1, tourism 5; tradition block; needs 3 Sports Clubs + 2 Racing Stables (both never obsolete) |
| Game Studio | REG | Electronic Games | 1685 | +3 gold, +3 culture, 1 Artist slot, provides Video Games; power, Computers |
| Tennis for Two | WW | Electronic Games | 10110 | +6 research, +4 culture (doubles), +1 happy in every city with a Game Studio or (live) Video Game Arcade, Great Scientist 2, tourism 5; pop 10, power |
| Mind Sports Academy | REG | Game-Playing Machines | 2105 | +1 happy, +3 research, +2 culture, +4 education; power, Computers |
| Robot Football Pitch | REG | Robot Leagues | 4145 | +3 happy, +3 gold, +3 research, 1 Engineer slot, +5 education; power, Robotics Lab / Battlebot / Battlemech Arena |
| Free-Flyer Robot League | REG, space (all 7 Sol categories) | Robot Leagues | 4145 | +3 happy, +4 research, +5 education; hurry 10000 |
| Regolith Robot Arena | REG, space (Lunar, Martian) | Robot Leagues | 4145 | +1 happy, +5 percent production, 1 Engineer slot, +3 education; hurry 10000 |

Quotas (T = 7): ordinary 9 (one or more per technology), World Wonders 4, National Wonders 2 (capstone + the
Jockey Club, a famous institution that is not a World Wonder). Units: none (0 allowed; no technology plainly brings a
unit the mod lacks). Space: two buildings (thread ends in the Nanotech era).

Hooks: Athlete slots on Cuju Field (1), Racing Stables (1), Sports Club (2); the Panathenaic Stadium also gives 2 FREE
Athletes (`FreeSpecialistCounts`, not slots - reviewer / YS may veto; the validator accepts it). Tradition: the
capstone carries exactly `PROMOTION_HZ_TRADITION_ARENA` behind `USE_TRADITION = True`, emitted immediately before
`<MapCategoryTypes>` (which this generator, like TK's, writes right after `iMaxPlayerInstances`; buildings are an
`x-schema:` kind that the game does not validate, the loader reads tags by name). No Preparedness (not one of the
five threads). No VictoryPrereq anywhere.

## Decisions and doubts

* Costs: the cost table at each technology's `cost_col`, also for the two space buildings (R8-B13), not the
  FutureBuildings 55-ending style; `iHurryCostModifier` 10000 and `iConquestProb` 66 on those two.
* Capstone counts (`PrereqAmountBuildings`) scale with map size as TK's did (no `bForceNoPrereqScaling`).
* Cuju Field obsoletes at Modern Sports like the live Ball Court; every other building never obsoletes.
* The Great Ball Court names the live `BUILDING_BALL_COURT` only in `BuildingHappinessChanges` (it is culture- and
  religion-gated), its own in-city prerequisite is the Cuju Field. `BuildingHappinessChanges` is player-wide
  (`CvPlayer::processBuilding`, `CvPlayer.cpp` 7593-7596 -> `changeExtraBuildingHappiness`; city side
  `CvCity.cpp` 8941-8950), i.e. +1 in every city of the owner that has the named building.
* The plan's Horse Racing leads to Statistics (the scout had Selective Breeding); the pedia ties it to Statistics
  through the Racing Calendar, the Stud Book and the first bookmaker's odds, and keeps breeding as background.
* The plan note's 1650 BC for Paso de la Amada: Wikipedia gives about 1400 BCE (uncalibrated vs calibrated dates
  differ); the pedia says "in the middle of the second millennium BC".
* Not used: Physical Education, Game Theory, Online Games (not in the plan). Themes used: G70 (cards; Go and chess
  in the Mind Sports Academy), G20 only in the GP list (Kano Jigoro); G02 and G19 not used (no fitting technology
  of the thread; Tournaments is a live Medieval technology outside the thread).
* Brands: company names appear in no item name; the Game Studio pedia avoids naming the firms.
* Web search budget of the session ran out midway; every fact below was then checked by fetching the reference page
  directly.

## Re-homes (`rehome_CA.tsv`)

`tools\rehome_check.py` answers "cannot be answered (unknown technology TECH_HZ_...)" for every round-8 technology
(it reads only the round-7 plan) - reported to `main` on 2026-11-15. Verdicts were worked out by hand: every
reference to each Type in `Assets` (XML grep, comments ignored) and `Assets\Python` (no hits for any of them).

| Type | from -> to | manual verdict | dependants found |
|---|---|---|---|
| BUILDING_ANIMAL_RACE_TRACK | Cavalry Tactics -> Horse Racing | SAFE-LATER (Horse Racing requires Cavalry Tactics) | Kentucky Derby (Lawn Sports) needs 3 - later anyway |
| BUILDING_VIDEO_GAME_ARCADE | Personal Computers -> Electronic Games | SAFE-LATER | Pachinko Arcade (OR with Casino, same tech as Pachinko); Pinball Arcade's replacement arrives later; trait production modifiers |
| BUILDING_ELECTRONIC_GAMING_LEAGUE | Computer Networks -> Electronic Games | SAFE-LATER | none |
| BUILDING_HZ_ALPHAGO_MATCH (round 2, HN) | Neural Networks -> Game-Playing Machines | SAFE-EARLIER (still waits for its AI Labs) | none. The Mind thread (CN) may want it: coordinator decides |
| BUILDING_HZ_ROBOCUP_2050 (round 1, FW) | Automated Robotics -> Robot Leagues | SAFE-LATER | none |

Not proposed: `BUILDING_BALL_COURT` (the subject of Ball Games, but it has `PrereqReligion RELIGION_NAGHUALISM` -
guide 4.5 forbids re-homing religious buildings); `BUILDING_GAME_THEORY_RESEARCH_CENTER` (Game Theory is not a CA
technology); Kempelen's Chess Turk (a hoax automaton, not a game-playing machine).

## Quotations

| technology | quotation | source |
|---|---|---|
| Ball Games | "When they had done dinner they threw off the veils ... began to play at ball, while Nausicaa sang for them." - Homer | Odyssey VI, trans. Samuel Butler (1900), Project Gutenberg 1727, checked in the downloaded text |
| Playing Cards | "I am sorry I have not learnt to play at cards. It is very useful in life: it generates kindness, and consolidates society." - Samuel Johnson | Boswell, Journal of a Tour to the Hebrides (1785), November 1773 at Sir John Dalrymple's; Project Gutenberg 6018, checked in the downloaded text |
| Horse Racing | "I was so sick of the jockeying part that I left the crowd about the posts and pleased myself with observing the horses." - Daniel Defoe | A Tour Thro' the Whole Island (1724), letter 1, in Tour through the Eastern Counties (Cassell 1891), Project Gutenberg 983, checked in the downloaded text |
| Sports Federations | "Neither tripping nor hacking shall be allowed, and no player shall use his hands to hold or push his adversary." - The Football Association, 1863 | Laws of the Game 1863, law 10 (en.wikisource.org/wiki/Laws_of_the_Game_(1863)_(as_submitted_for_adoption)) |
| Electronic Games | "...it might liven up the place to have a game that people could play, and which would convey the message that our scientific endeavors have relevance for society." - William Higinbotham | bnl.gov/about/history/firstvideo.php |
| Game-Playing Machines | "...it is hoped that a satisfactory solution of this problem will act as a wedge in attacking other problems of a similar nature and of greater significance." - Claude Shannon | "Programming a Computer for Playing Chess", Phil. Mag. 41 (1950), section 1 (fermatslibrary.com transcription) |
| Robot Leagues | "...a team of fully autonomous humanoid robot soccer players shall win a soccer game, complying with the official rules of FIFA, against the winner of the most recent World Cup." - RoboCup Federation | robocup.org/objective |

## Sources of facts (all fetched 2026-11-15)

Wikipedia (en) articles: Mesoamerican ballgame (Paso de la Amada about 1400 BCE, El Manati balls 1700-1600 BCE, over
1,300 courts); Chichen Itza (Great Ball Court 168 x 70 m, platforms 95 m, walls 8 m, serpent rings, decapitation
relief, Temple of the Jaguars, 600-1200, UNESCO 1988); Maya Hero Twins (oven, return to life, defeat of the lords);
Cuju (Zhan Guo Ce / Qi, Han military training and palace courts with crescent goals, Tang air-filled ball and net
goals, Song professionals, Qi Yun She with paid teachers, kemari); Medieval football (London 1314 ban for noise);
Playing card (Tang, Su E, 868 leaf game, Mamluk suits, Topkapi pack, 1371 naip, 1377 Florence and Johannes of
Rheinfelden, card makers of Ulm / Nuremberg / Augsburg 1418-1450, woodcuts, French suits c. 1480); Ace of spades
(duty 1711, stamp from 1712, printed ace 1765, until 1960); Gerolamo Cardano (gambler, Liber de ludo aleae c. 1564 /
1663, Ars Magna 1545); Visconti-Sforza tarot cards (about 1451, 74 of 78, Morgan 35 / Carrara 26 / Colleoni 13,
Devil and Tower lost, gilt grounds, trionfi); Bonifacio Bembo (born 1420, died before 1482, attribution, Franco dei
Russi); Newmarket Racecourse (James I, first race 1622, Town Plate c. 1665, Charles II winner 1671, headquarters of
British racing, largest cluster of training yards); Thoroughbred (three sires 1680s / 1704 / 1729, Racing Calendar by
1727, General Stud Book 1791); Bookmaker (Harry Ogden, Newmarket 1795); Jockey Club (1750, Star and Garter, 1758
weigh-in, regulation to 2006, 1966 women trainers, fifteen racecourses, royal charter company); Tregonwell Frampton
(1641-1727, keeper of the running horses, four monarchs, 1700: 1,000 pounds for ten horses and ten boys); The
Football Association (26 October 1863, Freemasons' Tavern, oldest association, FA Cup 1871-72); Ebenezer Cobb Morley
(1831-1924, secretary, drafted the laws); Laws of the Game (association football) (December 1863, hacking and carrying
banned); 1877 Wimbledon Championship (first, July 1877); FIFA (21 May 1904, Paris); Pierre de Coubertin (1863-1937,
Sorbonne 23 June 1894, president 1896-1925); International Olympic Committee (founded 23 June 1894, Vikelas first
president, 206 recognised committees); olympics.com "1915: Establishment of the IOC headquarters in Lausanne" (10 April
1915 agreement); Olympic symbols (rings 1913, first raised Antwerp 1920); Demetrios Vikelas (1835-1908); Panathenaic
Stadium (Lycurgus c. 330 BC, Herodes Atticus by AD 144, only stadium entirely of marble, Ziller 1869-70, Zappas 1870
and 1875, Averoff 920,000 drachmas, Metaxas, 6 April 1896 Easter Monday and Independence Day, 2004 archery and
marathon finish, flame handover); Spyridon Louis (1873-1940, water carrier, marathon 10 April 1896); Kano Jigoro
(1860-1938, Kodokan 1882, IOC from 1909); Sheffield F.C. (24 October 1857, FIFA's oldest existing club, rules 1858 /
1859); Turnverein (Napoleonic occupation origin, emigration after 1848, 1894: 317 societies, 40,000 men, 25,000
children, 3,000 women); Kentucky Derby (17 May 1875); Spacewar! (1962, MIT, PDP-1, shared copies, Intergalactic
Spacewar! Olympics at Stanford 18 October 1972); Magnavox Odyssey and Ralph H. Baer (1922-2014, September 1972, Pong
inspired); William Higinbotham (1910-1994, Los Alamos electronics group, Instrumentation Division, no patent);
Graphics processing unit (1990s game demand for hardware 3D); Oculus Rift (Kickstarter 1 August 2012 for game
developers); Computer chess (Chess 4.5 1976, Deep Blue May 1997 3.5-2.5, engines as analysis tools); Arthur Samuel
(1901-1990, IBM 701 checkers, 1959 paper, coined machine learning); TD-Gammon (self-play TD learning, 1993 strength,
opening changes); AlphaGo versus Lee Sedol (9-15 March 2016, Seoul, 4-1); World Mind Sports Games (Beijing October
2008, 2,763 players, 143 countries, 35 golds, IMSA's "third kind of Olympic Games"); Video game developer (1979 first
third-party developer, licence model, one person to large business); RoboCup (1997 Nagoya, 38 teams, 11 countries,
leagues, @Home 2006, 2050 goal); DARPA Grand Challenge (13 March 2004 no finisher, October 2005 five finished 212 km);
SPHERES (MIT SSL, about 21 cm, 12 CO2 thrusters, ultrasonic beacons, ISS 2006-2019, Zero Robotics, Astrobee).
Other pages: bnl.gov/about/history/firstvideo.php (18 October 1958, five-inch oscilloscope, analog computer, two
hours' design, Bob Dvorak three weeks, hundreds lined up, dial and button, 1959 Moon / Jupiter); NASA NTRS records
20120008748, 20200003009 (Lunabotics May 2010 near Kennedy Space Center, 23 teams, Montana State 21.6 kg, the 2020
review of ten contests).

## Coordinator's decisions (2026-11-15) and what changed

1. Re-homes stay proposals until the round-8 `rehome_check.py` confirms them.
2. Kentucky Derby re-home DROPPED (a building must not move to a technology centuries before its subject): 5 rows
   remain in `rehome_CA.tsv`.
3. The AlphaGo Match re-home is CA's (CN told by the coordinator).
4. The Panathenaic Stadium keeps its 2 free Athletes.
5. Capstone display name "Olympic Congress" (the Sorbonne congress of 1894) instead of a living organisation's
   name; new pedia on the congress and what grew from it (Olympic Congress article: 1894 Paris congress founded the
   IOC and laid the groundwork for its statutes, themes amateurism and revival; later congresses Le Havre 1897,
   Brussels 1905, Varna 1973, Paris 1994 centenary); the icon brief no longer shows the 1913 rings; the Sports
   Federations strategy, the Sports Club strategy and hint 1 name the Olympic Congress. Type unchanged.

## Open

* `rehome_check.py` must learn the round-8 plan before the re-homes can carry a tool verdict (all 20 threads).
