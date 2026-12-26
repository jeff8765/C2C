# Scout page - `arena` (the Arena: sport, games of skill and chance, toys, leagues, video games)

Scout: `r8-scout-arts`, 2026-11-14. Rows: `scout\candidates_r8-scout-arts.tsv` (domain `arena`, 10 rows).
Finale fed: the Chronicle.

How I worked: the live tree was read from `Assets\XML\Technologies\CIV4TechInfos.xml` plus
`Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos.xml` (comment-blanked; 1,085 techs, 120 disabled incl.
TECH_DUMMY), names from the live GameText. Helper scripts and tables are in `research\r8-scout-arts\`
(`techtable.py` -> `techs_live.tsv`; `bprereq.py` -> `content_prereqs.tsv`, which building/unit/bonus hangs on
which tech; `q.py`, `cq.py`, `names.py` for lookups; `validate.py` checks every row: type and name free (names
file, round-7 plan, every live GameText string), `from`/`also`/`to` exist and are enabled, every `to` lies in a
later column than the prerequisites, no cycle, which `to` icons are implied). `validate.py` reports 0 hard
problems for all 54 rows.

## 1. What exists (enabled techs of the domain, era, column x)

| tech | era | x | note |
|---|---|---|---|
| Games | Prehistoric | 7 | hopscotch, juggling, Playing Fields |
| Chariotry | Ancient | 23 | holds Circus Maximus and Hippodrome (racing content on a war tech) |
| Board Games | Ancient | 24 | Royal Game of Ur, Gambling Den, Toy Carver, resource Toys |
| Leisure | Ancient | 28 | hobbies; Pavilion |
| Athletics | Classical | 35 | Olympic Games wonder, Athletic Fields, Public Pool |
| Combat Sports | Classical | 36 | Colosseum, Flavian Amphitheatre, Gladiatorial School, Ball Court |
| Martial Arts | Medieval | 49 | |
| Tournaments | Medieval | 52 | Field of the Cloth of Gold, King's Tournament |
| Dueling | Renaissance | 56 | Fencing Academy |
| Team Sports | Renaissance | 58 | Cricket, Soccer, Rugby, Polo fields, Minor League Stadium |
| Probability (round 7) | Renaissance | 60 | Lottery Office, Pascaline |
| Lawn Sports | Industrial | 72 | Kentucky Derby, Golf, Tennis, Volleyball, Ice Rink ... |
| Water Sports | Industrial | 72 | Water Polo Pool, Water Raceway |
| Bicycles | Industrial | 72 | (transport) |
| Motorsports | Industrial | 76 | Speedway, Bonneville |
| Modern Sports | Atomic | 85 | Bird's Nest, National Sports League, Major League Stadium, Ski Resort |
| Legalized Gambling | Atomic | 87 | Casino, Las Vegas Strip, Monte Carlo, Pachinko |
| Extreme Sports | Atomic | 92 | X-Games, Skate Park, Paintball, Laser Tag |
| War Simulations | Information | 99 | |
| Battlefield Sports | Nanotech | 120 | Zero-G Games Arena, Battlemech Arena, Hunger Games |

Also relevant: the resource **Video Games** and the Video Game Arcade sit on Personal Computers (Atomic, x88); the
Electronic Gaming League on Computer Networks (x90); the Game Theory Research Center on Decryption Machines;
Kempelen's Chess Turk (round 4) on Enlightenment; The AlphaGo Match (round 2) on Neural Networks; round 5 has a
saga event "The Chess Machine".

Searched for (tech names and types): game, sport, card, dice, toy, lotter, olymp, league, play, chess, gambl,
casino, puzzle, video, esport, arcade, horse/race, gymnas, robot, theory. **No tech exists for**: ball games, cards,
horse racing, school gymnastics, sports governing bodies, game theory, electronic games, online games, game AI,
robot competitions.

## 2. Candidates in historical order

1. **Ball Games** (Ancient, A) - Mesoamerican rubber-ball courts (Paso de la Amada c. 1650 BC), Greek and Egyptian
   ball play, Chinese cuju. From Leisure; Team Sports needs it (folk football -> codified games).
2. **Playing Cards** (Medieval, B) - Tang China (868 mention), Mamluk Egypt, Europe by 1377; among the first
   printed things. From Woodblock Printing; Probability needs it (Cardano, Pascal-Fermat).
3. **Horse Racing** (Renaissance, B) - Newmarket, the Thoroughbred, Jockey Club, General Stud Book 1791 (the first
   breed register). From Cavalry Tactics; Selective Breeding needs it.
4. **Physical Education** (Industrial, B) - Jahn 1811, Ling 1813, Prussian school gymnastics 1842, YMCA basketball
   and volleyball. From Pedagogy; Lawn Sports and Compulsory Education need it.
5. **Sports Federations** (Industrial, B) - FA 1863, IOC 1894 and Athens 1896, FIFA 1904. From Lawn Sports; Modern
   Sports needs it (it would replace Modern Sports' AND icon Lawn Sports: form b).
6. **Game Theory** (Atomic, B) - Borel 1921, von Neumann 1928/1944, Nash 1950, RAND. From Abstract Mathematics;
   Applied Economics needs it.
7. **Electronic Games** (Atomic, A) - Tennis for Two 1958, Spacewar! 1962, Odyssey and Pong 1972. From Television;
   Personal Computers needs it (home computers sold as game machines). Virtual Reality and 3D Modelling then
   follow through Personal Computers (implied - no icon needed).
8. **Online Games** (Atomic, B) - MUD1 1978, Habitat 1986, Ultima Online 1997, Korean e-sports leagues. From
   Computer Networks; Online Community needs it.
9. **Game-Playing Machines** (Information, B) - Samuel's checkers 1959 (named machine learning), TD-Gammon 1992,
   Deep Blue 1997, AlphaGo 2016. From Knowledge Management; Neural Networks needs it.
10. **Robot Leagues** (Nanotech, B) - RoboCup (1997) and its stated goal of humanoids beating the World Cup
    champions by mid-century. From Automated Robotics; Androids needs it (and Battlefield Sports through it).

## 3. The thread I would pick (8)

Ball Games -> Playing Cards -> Horse Racing -> Sports Federations -> Electronic Games -> Online Games ->
Game-Playing Machines -> Robot Leagues.

Why: it runs from the oldest team game to the robot leagues with both halves of the domain - the body (ball, horse,
federated sport, robot football) and the table (cards, screens, machine players) - and every member has a crisp,
documented reason why its `to` needs it (Pascal-Fermat; the Stud Book; Modern Sports on top of the governing
bodies; games selling home computers; online worlds before online community; games as the school of machine
learning; RoboCup as a declared humanoid-robotics benchmark). Physical Education and Game Theory are good spares
(Physical Education overlaps the Lamp's school content; Game Theory is mathematics more than play).

## 4. Into the finale (the Chronicle)

The arena's memory is the record: results, records, champions, the "hall of fame". Robot Leagues could carry a
"Hall of Champions" that keeps every human and machine record of the game (a Chronicle input), and the
thread's last step could hand the finale a measure such as "number of distinct sports/games ever founded or
won". Concretely: the RoboCup goal match (humanoids against the reigning human champions) is a natural late
world-wonder project whose completion is a Chronicle entry - the day the machines won the game. The existing
Battlefield Sports (Nanotech) and the Olympic-type wonders (Olympic Games, The Free-Fall Olympiad on Artificial
Evolution) are the other late arena content the Chronicle could count.

## 5. Doubts

- **The one that matters:** the Arena overlaps other threads at three points - Game Theory (the Tally / economics),
  Physical Education (the Lamp's schools) and Game-Playing Machines (any AI thread). I kept them in the arena
  because each began as the study of play, but the coordinator should decide ownership before the weave.
- Toys have no good candidate: the toy industry (Nuremberg tin toys, Meccano 1898, LEGO's brick 1958) has no
  existing tech that depends on it; Toys stays content (resource Toys, Toy Maker, Toy Store).
- Chess was considered and dropped: it is one game, already carried by Board Games, and its strongest later
  link (computer chess) is inside Game-Playing Machines.
- Electronic Games x82 -> Personal Computers x88 and Game-Playing Machines x98 -> Neural Networks x101 are fine
  distances; Robot Leagues x113 -> Androids x119 is long but Androids already has two AND icons, so it would be the
  third.
- Horse Racing: the claim is about the breed register (General Stud Book 1791 before the cattle Herd Book 1822),
  not that Bakewell (1760s) learned from racing.
