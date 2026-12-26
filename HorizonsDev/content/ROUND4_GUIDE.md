# Horizons, round 4 "Curiosities" - guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of an
add-on module called **Horizons**. Rounds 1-3 (306 buildings and wonders, 17 trade goods, 109 event triggers, 29 units,
4 tile improvements, projects, leaders, guide pages, about 680 painted pictures) are installed and load cleanly in the
real game. The player asked for round 4 with two words of brief: **"creative" and "fun"**.

Read first, in this order: this file, `content\ROUND2_GUIDE.md` (paths, ground rules, art request format - all still
binding), `content\AUTHOR_GUIDE.md` (file skeletons, naming, text rules), and the memory files named in the round-2
guide plus, for units with actions, `c2c-outcome-mission-python.md` (same memory folder). `HZ` = `<mod root>\HorizonsDev`,
`MOD` = the mod root (read-only for you).

## The idea

C2C already has festivals, circuses, carnivals, arenas, Olympic Games, casinos, toy makers and a Woodstock - "fun" as
a building category is taken. What it does not have is the **strange, funny and wonderful side of real history**:

* **follies** - buildings that exist for no sensible reason (a summer house shaped like a pineapple, an elephant you
  can live in, a mansion with stairs that end at the ceiling);
* **cabinets of curiosity** - collections and puzzles (unicorn horns that were narwhal tusks, a chess-playing machine
  with a man inside, a manuscript nobody can read);
* **happy accidents** - discoveries nobody was looking for (a mouldy dish, a melted chocolate bar, goats that dance);
* **hoaxes, manias and bloodless wars** - people being gloriously silly (bat-men on the Moon, a war over a kettle,
  the oldest customer complaint in the world);
* **famous animals** - the dog who waited, the bear who carried shells, the cat who was mayor;
* **travelling players** - troupes that tour your cities and the world.

All of it is **true** (or a famous legend clearly told as legend), and all of it should make a player smile.

## Tone - the most important rule of this round

* Funny because the history is funny. Write the facts plainly and let them land; a dry last line is worth more than
  three exclamation marks. Wit lives in event choice labels, strategy lines and pedia endings.
* Never cruel. Skip subjects that are mainly death, suffering or cruelty (no jokes about massacres, executions,
  disasters, or animals that died for a stunt). No mocking of religions, peoples or disabilities. No toilet humour
  beyond one wink (the oldest joke may be mentioned; it does not need to be quoted).
* Real people, places and institutions may be named where accurate; do not name living private persons. No brand or
  trademark as the name of a game item; no names from novels, films or games.
* Do not invent facts. Legends are told as legends ("the story goes", "Pliny says"). Dates and numbers you are not
  sure of are left out.
* Every effect should express its subject, and the best ones are a joke the player only gets after reading the pedia
  (a mansion of stairs to nowhere that gets lost spies; trick fountains that soak visitors; a teapot no one can see).

## Batches of this round

Codes are fixed (file names `Horizons_<CODE>_*.xml`). Candidate subjects below are assigned to ONE batch each so that
nothing is written twice; you choose from your list, may swap in real subjects of the same kind that are on nobody's
list, and must check every subject against the live mod and rounds 1-3 (`HZ\survey\all_building_names.txt`, the
GameText of `MOD\Assets` incl. modules, `HZ\staging\*`). Already live, do not redo: Coral Castle, Carhenge,
Neuschwanstein, Leaning Tower of Pisa, Antikythera Mechanism (wonder), Lascaux (wonder), Montgolfier Workshop (round 2),
Royal Game of Ur, Tour de France, RoboCup, all circus / carnival / festival / arena / casino / toy / candy buildings.

| code | what | size | author |
|---|---|---|---|
| QF | **Follies** - whimsical wonders | 12 (World Wonders; up to 3 National) | author-QF |
| QC | **Cabinets of curiosity** - collections, puzzles, hoax machines | 7-8 wonders + 3 ordinary buildings + 1 set wonder | author-QC |
| QA | **Happy accidents** - events | 16 triggers | author-QA |
| QH | **Hoaxes, manias and bloodless wars** - events | 16 triggers | author-QH |
| QZ | **Famous animals** - events, and up to 4 memorial buildings that only an event can grant | 14 triggers | author-QZ |
| QP | **Travelling players** - touring troupes with a new "Perform" action | 7 units + 1 mission | author-QP |
| QG | generated guide pages "Curiosities 1-4", hints, great-people names | - | coordinator |

The player's own long game is in the **Ancient** era: Prehistoric, Ancient and Classical content will appear in it
at once. Spread your batch over all eras, with real weight on the first three.

### QF - Follies (author-QF)

A folly is a building whose purpose is mainly delight. Candidates (all real): Tomb of Eurysaces the Baker (Rome, about
50-20 BC, built to look like the ovens and kneading machines that made him rich); the revolving dining room of Nero's
Golden House (AD 64-68, described by Suetonius, remains found 2009); the Crooked Spire of Chesterfield (14th century,
twisted, many legends); Sacro Bosco, the Park of Monsters at Bomarzo (1550s); the trick fountains of Hellbrunn
(Salzburg, 1610s - the archbishop's guests were soaked, his own seat stayed dry); the ornamental hermitages of English
landscape gardens (18th century; estates advertised for hermits - tell the famous Painshill story as a story); the
Dunmore Pineapple (Scotland, 1761); the Desert de Retz with its house inside a giant broken column (1770s-80s); the
Hameau de la Reine, Marie Antoinette's make-believe village at Versailles (1780s); the Palais Ideal of the postman
Ferdinand Cheval (1879-1912, built from stones picked up on his round); Lucy the Elephant (New Jersey, 1881); the
Winchester Mystery House (1884-1922); the Big Duck (Long Island, 1931; architects still call such buildings "ducks");
the Watts Towers (Simon Rodia, 1921-54); Las Pozas (Edward James, Mexico, 1949-84); Nek Chand's Rock Garden of
Chandigarh (built in secret from waste from the 1950s, found in 1975); the space follies - the Moon Museum (a tiny
ceramic tile of drawings said to have ridden on Apollo 12), the Humanity Star (a "disco ball" satellite, 2018), the
Orbital Reflector (an art satellite that never unfolded, 2018) - and, in the Stellar era, **Russell's Teapot**
(Bertrand Russell's 1952 argument about an undetectable china teapot orbiting the Sun between Earth and Mars, finally
built by philosophers with a sense of humour). Choose 12; one or two may be invented future follies in the same spirit.

Effects: one clear, fitting, slightly tongue-in-cheek reason to build each (examples: the mystery house gives
espionage defence; trick fountains give happiness; the pineapple likes fruit resources; the duck likes ducks; the
rock garden turns waste into culture and lowers pollution; the teapot gives something modest that cannot be seen).
Follies are not strong. Earth follies cost what the validator's cost table asks; a folly in orbit uses the round-3
house costs (`content\ROUND3_GUIDE.md`).

### QC - Cabinets of curiosity (author-QC)

Candidates: the Phaistos Disc (Crete, about 1700 BC, stamped spiral, undeciphered); the Voynich Manuscript (vellum
dated 1404-1438, undeciphered); the Kunstkammer of Emperor Rudolf II (Prague, about 1600); Ole Worm's Museum
Wormianum (Copenhagen, catalogue 1655 - he showed that "unicorn horns" were narwhal tusks); Peter the Great's
Kunstkamera (St Petersburg, from 1714 - check the live mod first); the Mechanical Turk (Wolfgang von Kempelen, 1770,
a chess automaton with a human player hidden inside; it played Napoleon); Barnum's American Museum (New York,
1841-65, the Feejee Mermaid); the Codex Seraphinianus (1981, an encyclopedia of an imaginary world in an invented
script). Plus **three ordinary buildings** that any city can build in its era (for example a cabinet of
curiosities, a dime museum, a hall of mirrors - check collisions) and **one set National Wonder** in the manner of
the round-1 legacy sets (`HZ\staging\HL`, `PrereqAmountBuildings` of the cabinet wonders; read the "obsolete
prerequisites are waived" fact in `horizons-pack.md` and give the set a never-obsolete anchor).

### QA - Happy accidents (author-QA)

Discoveries nobody was looking for, one per trigger; the choices let the player throw the thing away, look closer,
or cash in. Candidates by era: Prehistoric - porridge that fermented into beer; milk carried in an animal's stomach
that turned to cheese; clay hardened by a hearth. Ancient - Leizu's silk cocoon in hot tea (legend); Shen Nong's
leaves in boiling water (legend); Phoenician sailors whose cooking fire on natron blocks made glass (Pliny's story).
Classical - Archimedes in the bath. Medieval - Kaldi's dancing goats and coffee (legend); alchemists seeking an
elixir of life who found gunpowder. Renaissance - Galvani's twitching frog legs. Industrial - Goodyear's rubber on a
hot stove (1839); Perkin's mauve dye while trying to make quinine (1856); Roentgen's glowing screen (1895); safety
glass from a dropped flask (1903); cornflakes from forgotten wheat (1894). Atomic - Fleming's mould (1928); Teflon
(1938); the melted chocolate bar and the microwave oven (1945); a spring that walked down stairs (1943); superglue
(1942). Information - the radio noise first blamed on pigeons that turned out to be the afterglow of the Big Bang
(1964-65); the weak glue that became the sticky note. Nanotech to Stellar - two or three invented accidents in the
same spirit.

### QH - Hoaxes, manias and bloodless wars (author-QH)

Candidates: Ancient - Ea-nasir's substandard copper and Nanni's complaint tablet (about 1750 BC); the oldest recorded
joke (Sumerian, about 1900 BC - mention, do not quote); the strike of the tomb builders of Deir el-Medina (1157 BC).
Classical - Herostratus burned a temple to become famous and his city forbade his name (write him without the name);
the graffiti of Pompeii; Nero's chariot race at Olympia (AD 67 - he fell, did not finish, and won). Renaissance -
tulip mania (1637); the dancing plague of Strasbourg (1518); the South Sea Bubble and Newton's losses (1720); the
Kettle War (1784 - one shot, a soup kettle hit). Industrial - the Great Moon Hoax (1835); the Toledo War (1835-36);
the Pig War (1859, a rival civilization's pig and your potatoes - use another player); Liechtenstein's army that came
home with one more man than it left with (1866); the Cardiff Giant and the copy that drew bigger crowds (1869).
Atomic - the Cottingley Fairies (1917); Piltdown Man exposed (1953); the spaghetti harvest (1957, an April Fool's
broadcast). Information - crop circles made with a plank and string (confessed 1991); deeds to plots on the Moon
sold to the public. Later - one or two invented hoaxes of the space age.

### QZ - Famous animals (author-QZ)

Candidates: Prehistoric - the first wolf that stayed by the fire. Classical - Bucephalus, the horse afraid of his own
shadow (a city was named after him); Incitatus, Caligula's horse with a marble stall. Medieval - none needed.
Renaissance - Hanno, the Pope's white elephant (1514); Durer's rhinoceros, drawn without ever being seen (1515);
the first balloon passengers, a sheep, a duck and a rooster (1783). Industrial - Greyfriars Bobby (1858-72); Jumbo
the elephant, who gave the language a word (1882); Clever Hans, the horse who seemed to count (1904). Atomic - Balto
and the serum run to Nome (1925); Hachiko, the dog who waited (1925-35); the Great Emu War (1932 - the emus won);
the dog Robot whose chase led four teenagers to Lascaux (1940); Wojtek, the bear who carried shells (1944); Unsinkable
Sam (tell it as the story it is). Information and space - Felicette, the first cat in space (1963); Arabella, the
spider who spun webs on Skylab (1973); Stubbs, the cat who was honorary mayor of Talkeetna (1997-2017); Paul the
Octopus (2010); the tardigrades that crash-landed on the Moon (2019). Later - one invented space-age animal story.
Up to **four memorial buildings** that only an event can grant (a statue, a fountain, a mascot's kennel: small
happiness and culture), through the event tags `Building` + `iBuildingChange` - first find how the live mod makes a
building that cannot be built normally and confirm in the DLL that an event grant works for it.

### QP - Travelling players (author-QP)

A ladder of touring troupes across the eras, each trained in a city with a fitting entertainment building (check what
the live mod has), for example: Storytellers (Prehistoric or Ancient), a Thespian Wagon (Classical - Thespis is said
to have toured with a wagon), Troubadours (Medieval), a Commedia Troupe (Renaissance), a Circus Caravan (Industrial),
a Touring Band (Atomic or Information), a Hologram Revue (Nanotech), Zero-G Acrobats for orbital cities (Transhuman).
One new mission, **Perform**, through an outcome mission with embedded Python (the round-3 seed ships and liners of
`HZ\staging\OU` are the pattern; reuse its `py_check` tools). Design to aim at (check every call in
`HZ\engine\c2c\Sources\CvPython*Loader.cpp`):

* in one of your own cities: a burst of culture that grows with the troupe's era, temporary happiness
  (`CyCity.changeHappinessTimer`), and the troupe settles: one free specialist of a fitting kind
  (`changeFreeSpecialistCount`) - the unit is used up (the Action's default `bKill`);
* in a city of another civilization you are at peace with: ticket money for you (`CyPlayer.changeGold`), some culture
  for the host city, and a small lasting improvement of that civilization's attitude to you
  (`CyPlayer.AI_changeAttitudeExtra`) - used up as well;
* never in a city in disorder; a sensible ceiling so that stacking troupes cannot be abused.

The AI never uses outcome missions; these units are a toy for human players and must not cost AI civilizations
anything (no free units, no upkeep surprises).

## Tools for fun events (QA, QH, QZ)

Every tag below is read by this exact DLL (`CvInfos.cpp`, `CvEventInfo::read`, about line 23574; applied in
`CvPlayer::applyEvent` and `CvCity::applyEvent`). Use a tag only after finding live events that use it and reading
what the DLL does with it:

* city effects (`bPickCity`): `iHappy`, `iHealth`, `iHappyTurns`, `iHurryAnger`, `iRevoltTurns` (a city dancing
  instead of working ...), `iCulture`, `iPopulationChange`, `FreeSpecialistCounts`, `Building` + `iBuildingChange`,
  `BuildingExtraYields` / `BuildingExtraCommerces` (picked city only, see the gotchas file);
* player effects: `iGold` (+ `iRandomGold`, same sign), `bGoldenAge`, `iEspionagePoints`, `Tech` + `iTechPercent`
  (keep <= 10, guard against the last technology), `FreeUnit` + `iNumFreeUnits`, `UnitCombatPromotions`,
  `PromoteUnits`, `CommerceModifiers`, `YieldModifiers`, `PropertiesAllCities`;
* plot effects (`bPickPlot` triggers): `BonusType` + `iBonusChange` (a resource appears - goats found coffee),
  `FeatureType` / `ImprovementType` / `RouteType` changes, `PlotExtraYields`, `BonusRevealed`;
* other civilizations (`bPickOtherPlayer`, `bPickOtherPlayerCity`): `iAttitudeModifier`, `iOurAttitudeModifier`,
  `iTheirEnemyAttitudeModifier`, `bGoldToPlayer`, `OtherPlayerPopup`.

Event rules (all from `c2c-event-authoring-gotchas.md`, binding): city events only through `bPickCity`; no
`BuildingExtraHappies` / `BuildingExtraHealths` / `iFood` / `iFoodPercent`; permanent effects only on triggers that
fire once; every trigger offers one choice that costs nothing; chains at most one level deep, follow-ups with
`LocalInfoText`; `iPercentGamesActive` and `iWeight` must be set (they default to 0); never `iWeight` -1 for these.
Most of this round's triggers fire **once per game** and are rare (a player should meet a few per era, not all).
The newest generator + checker pair to copy is `HZ\staging\OE\_work\gen_oe.py` + `verify_oe.py` (round 3); the Earth
eras were done in round 2 (`HZ\staging\EE\_work`, `HZ\staging\EL\_work`; read the events section of
`staging\REVIEW_LOG_R2.md`).

Choice labels are where the fun is: three honest options with real trade-offs, each written as something a ruler
might actually say ("Frame the tablet and hang it in the palace", "Refund the copper", "Ignore the letter").

## Hand back

As in the round-2 guide: the files in `HZ\staging\<CODE>\`, `notes_<CODE>.md`, `art_requests_<CODE>.tsv` (painters
read it: give each picture a concrete, funny-if-it-can-be subject), the validator lines for your batch and for the
whole tree (`ERRORS: 0` required; errors that only name other batches' Types are acceptable while they are not staged -
say so), a table of what you made, and an honest list of what you are not sure about. Send the final report to
"main" with SendMessage if your final answer might not reach the coordinator.
