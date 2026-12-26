# Round 4 "Curiosities" - adversarial review

Independent review of batches QF, QC, QP, QA, QH and QZ. Nothing outside `staging\review_parts` was edited and the
game was not launched.

**Count (open findings): BLOCKER 0, MAJOR 1, MINOR 4.**
The per-claim fact checks of the six text files (three sub-agents) produced about 40 text corrections, two of them
MAJOR by this round's definition (a false fact presented as true: Pliny's tongue stones in QC, "the oldest known
recipe for gunpowder" in QA). All of them were applied by the authors between 10:37 and 11:08; I re-read the changed
lines in the current files (section "Fact check - applied").

## What was reviewed

* `HZ\staging\{QF,QC,QP,QA,QH,QZ}` as they stand at 11:30 on 2026-11-12: QF 10:37, QP 11:06, QH and QZ 11:07, QA and
  QC 11:08. The changes after the coordinator's runs are text only (the event, trigger and building files of QA, QC,
  QH and QZ kept their sizes; the regenerated QP unit file has the same constants and Python as before).
* `python tools\hz_validate.py staging` at 11:31: **ERRORS 0, WARNINGS 6** (2 LD leader names, 4 QZ memorials
  without PrereqTech, by design).
* In-game evidence: `bench\out\r4d\bench.log` (09:54), `r4b` (09:47), `r4b_help_dump.tsv`. PythonErr.log is empty in
  both runs. The `Xml_MissingTypes.log` copied into r4b and r4d is a stale file from r4a (09:34), when QP was not yet
  installed (r4a: "UNIT_HZ_...: NOT IN THE GAME"); no missing types since.
* `Sources\` = `HZ\engine\c2c\Sources\`. Helper scripts of this review (tech-tree windows, envelopes, overlaps) are in
  my scratchpad, not in the tree.

---

## Findings

### 1. MAJOR - batch QP - `UNIT_HZ_BONE_FLUTE_BAND`, `UNIT_HZ_EPIC_SINGERS`, `UNIT_HZ_THESPIAN_WAGON`: three free Artists in every city from the Prehistoric era

**From x15 every city can hold three resident Artists: +12 culture, +3 research and +9 Great Artist points a turn,
for 300 hammers, with no slot, no food and no unhappiness. Nothing in the live mod gives an ordinary city a free
specialist before x42.**

Evidence

* The home show settles a free Artist while the city holds fewer than three residents
  (`Horizons_QP_CIV4UnitInfos.xml` 125, 336, 545: `3 > residents(city)`; `gen_qp.py` 29 `CAP = 3`). The cap works as
  designed: in r4d the Bone-Flute Band, Epic Singers and Thespian Wagon each settled one, the Troubadours (fourth
  show) did not (lines 29, 45, 64, 75).
* An Artist is +1 research, +4 culture and 3 Great Artist points (`Assets\XML\GameInfo\CIV4SpecialistInfos.xml`).
  Free specialists add their great-people points like assigned ones (`CvCity::processSpecialist`,
  `Sources\CvCity.cpp` 5229-5239) and need neither a slot nor food.
* The live envelope (all live building files, `FreeSpecialistCounts` by tech column): before x42 free specialists
  come only from World Wonders, one city each (Petra x26, Harappan Fake Gems x27, Temple of Toth x28, Masada x29,
  Great Library x34, Phidias x35, Temple of Artemis x35, Bezeklik Caves x38), the National Archives NW (x34), the
  Victoria Falls natural wonder and the Slave Market's settled slave (x25). The first ordinary buildings are the
  civic-gated Seminary (x42), Grand Estate (x43) and Apprentice Workshop (x45). The live early entertainer, the Story
  Teller (x3, 16 hammers), builds dance buildings worth +1 happiness and +1 culture
  (`BUILDING_RAIN_DANCE`, `SpecialBuildings_CIV4BuildingInfos.xml` 13137).
* What +9 points a city means: the first Great Person costs 100 x the start era's percent (Prehistoric 230,
  `CIV4EraInfos.xml` 27) at Normal speed, +50 percent for each one born (`CvPlayer::greatPeopleThresholdNonMilitary`,
  `Sources\CvPlayer.cpp` 9274-9288; `GREAT_PEOPLE_THRESHOLD_INCREASE` 50). One city with three residents makes its
  first Great Artist in about 26 turns; ten such cities make about ten Great Artists in 100 turns, in eras where an
  empire normally sees a handful of great people from all sources. Add 12 culture a turn per city (Ancient cities
  make a few) and the 50-150 culture bursts. The AI cannot do any of this (it never trains troupes), so the gap
  between the human and the AI widens exactly in the eras the player's own game is in.
* The Medieval and later troupes are inside the envelope (Troubadours x48 against the Apprentice Workshop's five
  free specialists at x45; Circus Caravan x62 Celebrities against the Movie Theatre's free Celebrity at x69).

Fix (in `gen_qp.py`): give the three early troupes a per-unit cap of one, e.g. `cap=1` in their `UNITS` rows
(49-60), default `CAP` 3 for the others; use the unit's cap for `@CAP@` / `@CAPWORD@` in the home template and the
help line (early troupes: "and, if no troupe lives there yet, the players stay on as a free resident Artist");
update the cap constant in `py_check\check_py.py`'s design table; re-run `gen_qp.py` and `check_py.py`. A city then
holds one resident until the Troubadours (x48), which may still bring it to three. Stricter alternative, if the
round should stay entirely inside the live envelope: no resident from the first three troupes (`spec=None`, culture
burst and happy turns only) and lower costs (100 / 150 / 290 -> 60 / 90 / 200).

### 2. MINOR - batch QA (and the QP pedia) - `EVENTTRIGGER_HZ_QA_BURST_FIGURINES`, `EVENTTRIGGER_HZ_QA_HYENA_FLUTE`: two subjects that round 1 already tells

* Round 1 (batch HP, installed) has the World Wonders **Kilns of Dolni Vestonice** and **Divje Babe Flute**
  (`Assets\XML\GameText\Modules\Horizons\Horizons_HP_CIV4GameText.xml` 100-109 and 52-61). The Kilns pedia ends with
  the same story as BURST_FIGURINES: "Many figurines had shattered in the heat, and some researchers think that was
  the point - wet clay placed in the fire to burst before an audience. One figure still carries the fingerprint of a
  child". The Divje Babe pedia tells the same bone and the same hyena-bite debate as HYENA_FLUTE.
* QP tells the Divje Babe bone a third time (`TXT_KEY_UNIT_HZ_BONE_FLUTE_BAND_PEDIA`, QP GameText 13, last sentence),
  and its Swabian flutes repeat the HP pedia's last sentence.
* `notes_QA.md` ("Subjects considered and not used") checked round 2 (`BLACK_POTTERY`, `STRONG_BEER`) but not
  round 1's HP wonders; the round-4 guide asks for a check against rounds 1-3 so that nothing is written twice.

Fix: replace the two triggers in `gen_qa.py` (66, 92) with Prehistoric accidents not yet told anywhere in the mod
(ideas to research, each told "as the old story goes": a spark from flint struck against a lump of pyrite; water
boiled by dropping hot stones into a hide bag; honey water left in the rain that turned into mead); keep the art
slots. Drop the last sentence of the Bone-Flute Band pedia (it stays above 90 words). If the coordinator prefers to
keep the two events, at least say in `notes_QA.md` that they deliberately revisit the round-1 wonders.

### 3. MINOR - batch QP - shows abroad: a permanent +2 attitude with every AI for two cheap troupes, and gold at 75 percent of the hammers

* `ATT_CAP = 2` (`gen_qp.py` 31): two shows in any cities of an AI raise its "extra" attitude to +2 (r4d 31, 47:
  0 -> 1 -> 2). The bucket never decays and is saved (`CvPlayerAI::AI_changeAttitudeExtra`, `Sources\CvPlayerAI.cpp`
  16608-16623, save 20446 / 20569). The Cautious band is -2..+2 and Pleased starts at +3 (`AI_getAttitudeFromValue`,
  6561-6580), so two Bone-Flute Bands (200 hammers, from x15) can turn a cautious neighbour pleased for good, with
  every AI in reach. The live precedent the notes cite is a whole Information-era World Wonder (Taipei 101, +3).
* Ticket money is three quarters of the troupe's cost (75 for 100 hammers ... 4,200 for 5,600). The live Wealth
  process converts 50 percent, and only from Currency x33 (`Assets\XML\GameInfo\CIV4ProcessInfo.xml` 23-30); the tour
  also gives the host culture and the attitude. No loop (gold stays below the hammers), but it is the best
  production-to-gold converter in the game and exists before Currency.

Fix (optional, in `gen_qp.py`): `ATT_CAP = 1` (help text "(+1 attitude, once per civilization)"), and gold at half
the cost (50 / 75 / 145 / 180 / 205 / 310 / 525 / 1500 / 2800).

### 4. MINOR - batch QH - `EVENTTRIGGER_HZ_QH_DANCING_PLAGUE`, `EVENTTRIGGER_HZ_QH_PIG_WAR`: no choice that costs nothing

The guide's event rule is "every trigger offers one choice that costs nothing". Here every choice costs something
(`Horizons_QH_CIV4EventInfos.xml` 284-316: -200 gold and a turn of disorder / 2 anger / -250 gold; 422-456: -400 gold
/ relations -1 both ways / -250 gold). The engine side is fine (the anger and attitude choices are always available,
so the popup always opens), and `notes_QH.md` 111 states only that engine rule. In r4d the AI took the ban (2 anger,
line 85) and the camps (-250 gold, line 102).

Fix (in `gen_qh.py`, 286 and 376): DANCING_PLAGUE choice 2 "Ban music and dancing in public until it passes" without
the 2 anger (historically the ban helped), and PIG_WAR choice 2 "Hold the line" without the -1 relations (keep its 8
festival turns; its message to the other civilization still reads right). Or say in the notes that these two
deliberately have no free option.

### 5. MINOR - batch QC - `TXT_KEY_BUILDING_HZ_BARNUMS_AMERICAN_MUSEUM_PEDIA`: the closing joke is a deadly fire

"The museum burned down in 1865. So did the next one." (QC GameText 93; `gen_qc.py` 271). In the 1865 fire most of
the museum's live animals died, among them two beluga whales in their tank
(https://www.historians.org/perspectives-article/barnums-whales-the-showman-and-the-forging-of-modern-animal-captivity/,
https://www.smithsonianmag.com/smart-news/pt-barnums-bizarre-museum-burned-ground-1865-180955955/). The tone rule
bars jokes about disasters and animals that died. Fix: end on the Egress story (drop the two sentences; the pedia
stays above 90 words), or state it plainly: "Fire destroyed the museum in 1865 and its successor in 1868."

---

## Fact check - applied (re-read in the current files)

* **MAJOR, applied** - QC, Cabinet of Curiosities pedia: Pliny reported the tongue-stone story and did not believe it
  (NH 37.164, "dicitur ... quod ne credamus, promissi quoque vanitas facit"). Now "as Pliny reported without believing
  it" - checked.
* **MAJOR, applied** - QA, BOOK_OF_WARNINGS: the c. 850 warning is not the oldest recipe (the 808 formula of the
  Taishang Shengzu Jindan Mijue is older; the Wujing Zongyao of 1044 is the oldest surviving formula). Now "One of the
  oldest known mentions of gunpowder" - checked.
* MINOR, applied (QA / QH / QZ, my sub-agent): MAUVE (sea-snail purple was long gone by 1856; now "The old royal
  purple came from sea snails"), PIGEONS ("the hiss barely changed"), EUREKA (a votive crown for a temple), NATRON
  ("tells this story"), ACCIDENTAL_LENS ("by accident, in a fire lit for something else"), EMPEROR_WINS_RACE (Nero was
  thrown from the chariot), NAMELESS_ARSONIST ("He has confessed"), SPAGHETTI_HARVEST ("Many callers want to know how
  to grow ..."), INCITATUS (consulship, not senate), MOON_TARDIGRADES (vacuum, not boiling), HACHIKO (street sellers
  fed him; station staff did not, before 1932), CLEVER_HANS ("almost every sum"), WOLF_AT_THE_FIRE ("this may be how
  dogs begin") - all checked in the 11:07 / 11:08 texts.
* MINOR, applied (QF, QC, QP; reported to the coordinator directly): QF ten points (Rock Garden acreage, Emperor Wu
  "nearly seventy", the dew plate, the hermit's terms told as legend, "many fashionable gardens", Crooked Spire causes,
  Nek Chand gathering first, Winchester "wrecked", the Pineapple's urns / arch / hire), QC (Ennigaldi's objects and
  labels, the Turk's storage years and last owner, Barnum "on credit" and the single Egress sign, Houdini nickname
  dropped, Worm's throne "soon afterwards", Makapansgat, Voynich wording), QP (Zero-G "first musical instruments
  played in space", Hughes and Dibdin, Mezin "percussion instruments"). Spot-checked: Pliny, Barnum, Dime Museum,
  Mezin, all QF pedias.

## Notes that are not findings

* QZ `EVENT_HZ_QZ_EMU_WAR_1` ("Send in the major and his machine guns"): the +1,500 culture is earned also in the 20
  percent of games in which the emus do not win, i.e. for the shooting. Optional polish: move the culture to the
  follow-up `EVENT_HZ_QZ_EMU_WAR_4` (the world laughing at the emus' victory; it has no cost, so it still always
  applies), or drop it.
* Batch QG (coordinator's, not reviewed): the great-person name "Ole Worm" duplicates the live great person "Ole
  Wormius" (`CIV4GameTextInfos_GreatPeople.xml`, `TXT_KEY_GREAT_PERSON_OLE_WORMIUS`).
* `notes_QC.md` (Engine facts) says the population `ConstructCondition` is "asked once at construction". Round 3
  showed it is re-checked while building (R3 finding 5, `Sources\CvCity.cpp` 3015-3041, 16317-16324): Barnum's
  American Museum (8+) and the Kunstkammer (7+) leave the queue if the city drops to the line. No player text claims
  otherwise; notes only.
* Cheval's Ideal Palace needs a Post Office in the city (`PrereqInCityBuildings` only). The Hypermarket replaces the
  Post Office (x103), so a city that has built one can no longer start the wonder. 35 columns after the wonder's
  tech; add a `PrereqOrBuildings` Post Office / Hypermarket (as Kempelen's Chess Turk does with the Watchmaker's
  Shop) if wanted.
* The five QA triggers with a named technology (COCOON_IN_THE_CUP, LEAVES_IN_THE_POT, NATRON_BEACH, MAUVE,
  MELTED_CHOCOLATE) live only while that technology is researchable; many games will not see them (the author says
  so). Their choices are always valid in the window (the triggers' `AndPreReqs` are exactly the techs' prerequisites).
* The bench's building lines show commerce after the city's modifiers (the bench player starts in Anarchism): Barnum's
  +8 gold reads +2, the Pineapple's 13 fruits read +4. They prove the direction; the magnitudes come from the help
  dump, which shows every effect as written (e.g. "With Apple: 1 gold" for all 13 fruits).

## What the in-game test cannot prove, and what was checked instead

* **Troupes walking into a foreign city.** The test spawned each troupe in the host city (`initUnit` at the city
  plot; open borders were not signed, "open borders False"). Source: `bRivalTerritory` lets a unit enter any territory
  (`CvUnit::canEnterTerritory`, `Sources\CvUnit.cpp` 5658), and `canEnterPlot` bars foreign cities only for
  `bNoNonOwnedEntry` units (5909-5913) or at war; the live Story Teller uses the same flag. Sound, not exercised.
* **The AI never trains troupes.** `CvPlayerAI::AI_unitValue` (10237): `UNITAI_MERCHANT` falls in the group that
  leaves `bValid` false and returns 0, and no other unit AI is valid for a unit without combat that lists none
  (UNKNOWN and SUBDUED_ANIMAL need the unit to list them). An autoplay soak would confirm.
* **Triggers that can never fire.** The test prepared every gate by hand. My check over `CIV4TechInfos.xml` and all
  building files: for none of the 46 triggers is an obsolete tech a mandatory prerequisite of the trigger's
  `AndPreReqs` or of every required building; replacements inside each window are listed (Stable -> Knight's Stable,
  the wall chain, School of Scribes -> Library, Barracks -> Garrison -> Military Base).
* **Save and reload.** Residents are a saved array (`Sources\CvCity.cpp` 16904 / 17631) re-added on recalculation
  (22267-22273); the extra attitude is saved (`CvPlayerAI.cpp` 20446 / 20569). The new MissionInfo and OutcomeInfos
  shift no index: Horizons is the last loaded module that has such files (Thunderbrd, NotSoGood and Bad_Karma have
  none; zWIP is `bLoad` 0).
* **Frequency** (none recurring, each fires at most once per player) and **long-run balance** (finding 1) - static only.

## Checked and found sound

Loading and reach

* Validator 0 errors; all six GameText files ASCII only, no stray percent sign, placeholders only `%s1` / `%s2` /
  `%s4` / `%s5` used in the right slots: popup `%s1` = the other civilization, `%s5` = the required building found in
  the city; world news `%s1` = own, `%s4` = other; LocalInfoText and OtherPlayerPopup `%s1` = the event's owner
  (`Sources\CvPlayer.cpp` 21372-21400, 22058-22066, 22125-22160). KETTLE_WAR and PIG_WAR read right on both sides.
* All 28 buildings and 9 units have game help text in `r4b_help_dump.tsv` that matches their strategy / help lines.

Events (QA, QH, QZ)

* Every trigger: `bPickCity`, not recurring, `iPercentGamesActive` 100, weight 12-60, no -1; permanent effects only
  on these one-time triggers; follow-ups one level deep with a `LocalInfoText`; every trigger has a choice that is
  always available, so the popup always opens.
* Every current-research `iTechPercent` (6-10) sits on a trigger whose obsolete tech is a mandatory ancestor of
  Kardashev Ascension (checked from the tree: Pottery, Folk Music, Cuisine, Medieval / Atomic / Nanotech / Transhuman
  Lifestyle, Gunpowder, Drama, Calendar, Apiculture, Zoology, Flight, Psychology, Lunar Colonization, Stellar Engine).
* Building-specific bonuses only where the trigger requires exactly that building; `iRevoltTurns`, `iHappyTurns`,
  `iHurryAnger`, `iPopulationChange`, free specialists and culture as the gotchas file says (`CvCity::applyEvent`,
  18580 ff.). Negative `PlotExtraYields` and negative building gold have live precedents.
* AI choices in r4d are reasonable (gold, free units, memorials it can pay for); the attitude choices follow
  `AI_eventValue`'s attitude weighting (`CvPlayerAI.cpp` 20995-21020), which is why it took the kettle as a trophy.
* Memorials: `iCost` -1 cannot be constructed (no "constructible" warning in r4d), the grant applies (nb +1 for all
  four), no continuous condition can switch them off.

Buildings (QF, QC)

* Order and units of every list (gold / research / culture; flat hundredths in `BonusCommercePercentChanges`);
  player-wide tags used as player-wide (`GlobalBuildingExtraCommerces`, `BuildingHappinessChanges`,
  `SpecialistCommerceChanges`, `iWorkerSpeedModifier`); in-city gates list their replacement chains (Bakery -> Food
  Manufacturing District, Tablet Maker -> Antique Shop, Stele -> Funerary Services -> High-Tech Cultural Enrichment,
  Watchmaker's Shop -> Hypermarket, Tavern -> Pub -> Dive Bar).
* Envelope: crime -20 (Crooked Spire) sits between the Gallows (-15, x43) and the Guardhouse (-25, x48); the
  Ornamental Hermitage's +1 happiness per tavern city matches live National Wonders (Movie Studio x69 +1 in all
  cities, Botanical Gardens x58 +1 area); the Kunstkammer set keeps two never-obsolete anchors; the Big Duck's free
  flocks copy a live building that already grants itself everywhere; Russell's Teapot is modest by design.
* Tone: nothing cruel apart from finding 5; legends are told as legends; no living private person is named; no
  brand as an item name (Kempelen's Chess Turk, Escape Room); the art requests ask for a dignified automaton, a live
  pig, emus that win.

Troupes (QP)

* Every Python entry point is wrapped; Python 2.4 only; every call bound (r4d: all nine train and perform at home and
  abroad, the second show in a city is refused and the troupe survives, the fourth resident is refused, attitude
  stops at +2, culture goes to the host's own account). The AI host only gains (culture, happy turns, attitude).
