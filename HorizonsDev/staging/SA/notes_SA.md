# Horizons batch SA - Sagas I: knowledge and the sky (round 5 "Epics")

Three sagas - **the Library**, **the Stars**, **Flight** - each an opening trigger and six chapters that run from the
Prehistoric or Ancient era to the Sol age. Every chapter is a quest in the player's quest log with a concrete goal;
finishing it offers three choices and opens the next chapter. Nine relics (three per saga) and three crowns.
21 triggers, 72 events (18 quests + 54 choices), 12 event-only buildings, 165 text keys, 33 picture requests.
Pure XML, no Python, no core file changes.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_SA_CIV4EventTriggerInfos.xml` | 21 triggers: `EVENTTRIGGER_HZ_SA_<SAGA>_START`, `_C1`..`_C6` for LIBRARY, STARS, FLIGHT |
| `Modules\Horizons\Horizons_SA_CIV4EventInfos.xml` | quests `EVENT_HZ_SA_<SAGA>_Q1`..`Q6`, choices `EVENT_HZ_SA_<SAGA>_C<k>_1..3` |
| `Modules\Horizons\Horizons_SA_CIV4BuildingInfos.xml` | 9 relics + 3 crowns (`iCost -1`, no build path) |
| `XML\GameText\Modules\Horizons\Horizons_SA_CIV4GameText.xml` | 165 keys |
| `art_requests_SA.tsv` | 21 `event` rows (one per opening and chapter popup, id = EventArt name) + 12 `icon` rows (item `building`) |
| `_work\gen_sa.py` | **single source of truth** - one table holds every saga, chapter, choice, relic and crown; writes all five files above; self-checks (texts, building chains via `sa_model.pickle`, tech order, art briefs). `--table` prints the chapter table. Do not hand-edit the XML. |
| `_work\verify_sa.py` | independent checker (reads the XML on disk, the merged live mod through `survey\c2c_model.py`, the DLL source); every rule of the ROUND5 guide's last section and more, see its docstring |
| `_work\test_verify_sa.py` | mutation test of the checker: plants 19 known defects in a copy (`SA_DIR`, in a scratch folder outside the tree), all 19 must be reported, the real batch must pass |
| `_work\survey_sa.py`, `q.py`, `probe_*.py`, `name_check.py`, `subject_scan.py` | survey helpers (live techs and buildings incl. Horizons -> `sa_techs.tsv`, `sa_buildings.tsv`, `sa_model.pickle`; validator corpus; wonder envelopes; name and subject collision scans) |

Integration: the three info files go to `Assets\Modules\Horizons\`, the text file to `Assets\XML\GameText\Modules\Horizons\`,
the pictures to `Assets\Art\Event_Images\Horizons\hz_sa_<saga>_<start|c1..c6>.dds`; the 12 icons get generated art
defines `ART_DEF_BUILDING_HZ_*` (ids `hz_flood_tablet` ...). `build_art.py` already has the round-5 SA branch (item kind
from the sixth column). Rebuild order: `python _work\survey_sa.py` (only if the mod changed) -> `python _work\gen_sa.py`
-> `python _work\verify_sa.py` -> `python HZ\tools\hz_validate.py HZ\staging\SA HZ\staging\HA HZ\staging\HR` (two goal
lists name three round-1 wonders staged in HA and HR, see "Review fixes applied"; SA alone reports them as unknown).

**Dependency:** the Stars 1 and Library 4 triggers reference `BUILDING_HZ_NEBRA_SKY_DISC` (round 1, batch HA) and
`BUILDING_HZ_GUTENBERGS_PRESS`, `BUILDING_HZ_ENCYCLOPEDIE` (round 1, batch HR); all three are live in the installed
Horizons module. SA must not be installed without those two batches, or two of its triggers would name buildings that
do not exist.

## How a saga runs (the ROUND5 pattern, every step re-proved by verify_sa.py in the DLL source)

* **Opening** `<SAGA>_START`: `iWeight -1`, one opening tech, no city/plot/unit/building condition, no ObsoleteTechs, not
  global. The first turn a player knows the tech, the popup tells the saga's premise; its one button is quest 1, whose
  Description `Saga (k of 6): Title[PARAGRAPH:1]Goal` becomes the quest-log line (`setEventOccured` ->
  `addQuestMessage`), e.g. "The Library (1 of 6): The King's Tablets" - numbered and worded like batch SB's sagas.
* **Chapter k** `<SAGA>_C<k>`: `iWeight -1` (tested every turn outside the random roll, `doEvents`), `PrereqEvents` =
  quest k, the chapter tech (`AndPreReqs`) and the goal, no ObsoleteTechs. All three choices clear quest k at 100 and -
  except in the last chapter - open quest k+1 at 100 through `AdditionalEvents` (one level deep: quests have no
  AdditionalEvents of their own). Clears run before follow-ups in `applyEvent`. Quests 2..6 carry a `LocalInfoText`
  ("The saga of ... continues in your quest log: <title>.", SB's wording) because follow-ups arrive silently.
* **Which quests can fail**: quest k+1 is stored with chapter k's trigger data. If chapter k picked a city, quest k+1
  dies with the fail text ("The city that carried the saga of ... has been lost to us, and the saga ends there.", SB's
  wording) when that city is lost (`checkExpireEvent`); empire chapters record no city. No chapter
  trigger has a `Civic` or `UnitsRequired` (either would make the NEXT quest expire too) and none has a plot condition
  (on an empire chapter a picked plot would record the nearest city; on a city chapter the plot search runs in one
  randomly picked city per turn, see "Goals").
  - Library: Q2, Q4, Q6 can fail (C1, C3, C5 are city chapters); Q3, Q5 cannot.
  - Stars: Q3, Q5, Q6 can fail; Q2, Q4 cannot.
  - Flight: Q2, Q3, Q4, Q6 can fail; Q5 cannot.
* **The last chapter** grants the crown with every choice (plus a different extra each).

## The sagas

Choices are given as 1 / 2 / 3; "GP" = a great person (`FreeUnit`, in the city on a city chapter, at the capital on an
empire chapter); "festival" = `iHappyTurns` 10. x = tech column.

### The Library (opens at Pictographs, x12)

| # | Chapter | Tech | Goal | Choices | AI will likely take |
|---|---|---|---|---|---|
| 1 | The King's Tablets (Ashurbanipal, Nineveh) | Writing x28 | a city of 6+ citizens with a School of Scribes or Library | **The Flood Tablet** / Great Scientist / festival | the relic |
| 2 | The Books from the Ships (Alexandria, Galen's story) | Literature x34 | empire: own a National Archives (or the Great Library, Library of Nineveh, Ho Trai Library) | Great Scientist / Great Artist / Great Merchant | a GP |
| 3 | The House of Wisdom (Baghdad, translation movement) | Paper x46 | a city of 10+ with a Library or University (or the House of Wisdom wonder) and 3+ religions | **The Book of al-Jabr** / 2 free Scientists for good / +1 happy for good | the relic |
| 4 | The Printed Page (cheap print and its readers: pedlars, almanacs, the reading mania) | Printing Press x51 | empire: 2 Printer's Workshops / Book Publishers (successors count: Factory (Books), Manufacturing District, High-Tech Cultural Enrichment; so do the round-1 wonders Gutenberg's Press and The Encyclopedie) | golden age / Great Scientist / Great Artist | a GP (golden age in very big empires) |
| 5 | Every Book for Everyone (Project Gutenberg, 1971) | Cloud Computing x89 | a city of 20+ with a Cloud Server, Underwater or Arctic Data Center (or Internet Archive, National Academic Database, Online University) | **The First Electronic Book** / Great Scientist / festival | the relic |
| 6 | The Library of Sol | Data Archival x129 | a city of 40+ with a Total History Archive, Universal Library or Quantum Data Storage (or the Noosphere, Encyclopedia Galactica) | **The Library of Sol** + golden age / + 2 Great Scientists / + 2 happy for good | crown + 2 GPs |

### The Stars (opens at Megalith Construction, x18)

| # | Chapter | Tech | Goal | Choices | AI |
|---|---|---|---|---|---|
| 1 | When the Pleiades Rise (Hesiod's farmers' rule; Andean farmers' June forecast) | Stargazing x24 | empire: 2 Stargazer's Huts / Astrology Schools / Observatories (or the round-1 wonder Nebra Sky Disc) | Great Prophet / Great Scientist / golden age | a GP |
| 2 | The Catalogue of Hipparchus | Calendar x35 | a city of 8+ with an Astrology School or Observatory (Planetarium, Astronomical Database count) | **The Catalogue of Hipparchus** / Great Scientist / festival | the relic |
| 3 | The Sextant of Samarkand (Ulugh Beg) | Education x48 | empire: a University in 2 cities | Great Scientist / golden age / Great Merchant | a GP |
| 4 | The Starry Messenger (Galileo, 1610) | Astronomy x52 | a city of 12+ with an Observatory (Planetarium, Astronomical Database count) | **The Starry Messenger** / Great Scientist / festival | the relic |
| 5 | The Expanding Universe (Leavitt, Hubble) | Cosmology x74 | a city of 20+ with a Planetarium, Radio Telescope, Astronomical Database or Neutrino Observatory | **The Andromeda Plate** / 2 free Scientists for good / festival | the relic |
| 6 | The Eye of Sol | Planet Scanning x132 | a city of 40+ with a Deep Sky Survey Nexus, Cislunar Interferometry Baseline, Long-Baseline Interferometer, Deep Space Telescope (or Ephemeris Reconciliation Observatory) | **The Eye of Sol** + golden age / + 2 Great Scientists / + 2 happy | crown + 2 GPs |

### Flight (opens at Falconry, x26)

| # | Chapter | Tech | Goal | Choices | AI |
|---|---|---|---|---|---|
| 1 | Kites over the City Walls (Mozi, Lu Ban, Chinese kites) | Ancient Machinery x34 | a city of 6+ with a Weaver or silk farm (or Factory (Cloth), Textile Manufacturing District) and 3+ more happy than unhappy | Great Engineer / +150 culture / festival | the GP |
| 2 | The Leap at Cordoba (Abbas ibn Firnas, as legend) | Engineering x42 | a city of 8+ with a Glassblower's Workshop (or Factory (Glassware), Manufacturing District) | **The Wings of Ibn Firnas** / Great Engineer / festival | the relic |
| 3 | The Codex on the Flight of Birds (Leonardo) | Invention x46 | a city of 10+ with an Inventor's Workshop | **The Codex on the Flight of Birds** / Great Engineer / festival | the relic |
| 4 | Twelve Seconds (balloons, Cayley, Lilienthal, the Wrights, Bleriot) | Flight x72 | empire: 2 Airports / Airfields / Military Airbases (Commercial Airport, Aerospace Complex count) | Great Engineer / golden age / Great Merchant | a GP |
| 5 | Wings over Mars (Ingenuity, 2021) | Planetary Colonization x102 | a city of 25+ with a Commercial or Military Spaceport, Maglev Launcher, Wireless Space Launch, Aerospace Complex (or a Cislunar / Martian Spaceport, Lunar Launch Site) | **The Flyer's Wing Cloth** / Great Engineer / festival | the relic |
| 6 | Wings over Titan | Weightless Flight x113 | a city of 40+ with a Hybrid Airship Port, Stratospheric Spaceport, Dense-Air Flight Hub, Titan Airport or Orbital Drone Wing Hangars | **The Wings of Sol** + golden age / + 2 Great Engineers / + 2 happy | crown + 2 GPs |

AI values (`CvPlayerAI::AI_eventValue`): an event-only building 300 x hammer percent, a great person 200 x hammer
percent, a golden age `AI_calculateGoldenAgeValue` (grows with total population), 10 festival turns 100, +1 city happy
160, culture half its amount. So AIs take every relic and crown (+ the two great people), and a GP in empire chapters
unless their population makes the golden age worth more.

## Goals: what they test and why

* City goals (`bPickCity`): one ACTIVE building of the list (`CvCity::isEventTriggerPossible` - replaced buildings do
  not count, so every list holds the whole `ReplacementBuildings` / `ObsoletesToBuilding` chain; the checker proves it),
  the city's own population, its number of religions (Library 3) and its happiness margin (Flight 1, `iAngry -3`). The
  city is re-picked at random among those that pass every turn. No SA trigger has a plot condition: with `bPickCity`
  the DLL picks one qualifying city at random first and only then searches that city's plots, so a plot condition
  (Flight 2 had "a hill in its lands") could keep a chapter waiting for many turns (review finding 5).
* Empire goals (no city recorded): one or two copies of a short list (`getBuildingCount` sums the empire's copies,
  replaced ones included) - a National Wonder or two buildings, never a count that grows with empire size. Lists hold
  wonders only as extra alternatives, never alone; every list has an ordinary or national building any civilization can
  build. Every World Wonder in a list is named in its quest line (`gen_sa.py` checks it): the Great Library, Library of
  Nineveh and Ho Trai Library (Library 2), the House of Wisdom (Library 3), Gutenberg's Press and The Encyclopedie
  (Library 4), the Internet Archive (Library 5), the Encyclopedia Galactica (Library 6) and the Nebra Sky Disc
  (Stars 1).
* Last chapters belong to the Sol endgame (FutureBuildings / P2K buildings, Stellar and Transhuman techs) but each list
  has an Earth building (Total History Archive / Universal Library, Deep Sky Survey Nexus, Hybrid Airship Port), so the
  sagas can be finished on an ordinary Earth map.
* No property goals: the education levels of real late cities are unknown (in the round-3 bench run `r3final4` a
  340-citizen megacity gained about 150-180 education a turn, heading for a few thousand, far below the era target
  levels of 10,000-25,000, and big cities with few schools went negative), so a property threshold could not be
  calibrated without a game.
* Observatories, Planetaria and Astronomical Databases are switched off by the Blackened Skies pollution state; a
  polluted city does not count for the Stars city chapters. Deliberate (it is the real reason observatories moved to
  mountains); the checker prints it as a note.

## Relics and crowns (event-only buildings)

Written like the round-4 memorials: `iCost -1`, no PrereqTech, no instance limits, `bNukeImmune`, `ArtDefineTag`, no
MovieDefineTag, no continuous condition. Relics: `iConquestProb 100` (a captured relic changes hands). Effects are
city-local, so captured copies do not stack empire-wide.

| Building | Saga, chapter | Effects | Envelope it was compared with |
|---|---|---|---|
| The Flood Tablet | Library 1 (Ancient) | +1 happy, +2 research, +3 culture (doubles), +5 education, 1 Great Scientist point | House of Tablets NW, National Archives NW |
| The Book of al-Jabr | Library 3 (Medieval) | +10 percent research, +3 culture (doubles), +8 education, 2 GS points | Medieval guilds; National Archives |
| The First Electronic Book | Library 5 (Information) | +10 research, +5 culture, +15 percent research, 1 free specialist, +15 education, 2 GS points | Online University NW, Great Observatories Program NW |
| The Catalogue of Hipparchus | Stars 2 (Classical) | +4 research, +2 culture (doubles), +5 percent research, +5 education, 2 GS points | National Archives NW |
| The Starry Messenger | Stars 4 (Renaissance) | +6 research, +4 culture (doubles), +10 percent research, +8 education, +5 tourism, 2 GS points | Republic of Letters NW, National Science Foundation NW |
| The Andromeda Plate | Stars 5 (Atomic) | +15 research, +5 culture, +15 percent research, 1 free Scientist, +20 percent great-people rate, +10 education, 3 GS points | Great Observatories Program NW, Radio Telescope NW |
| The Wings of Ibn Firnas | Flight 2 (Medieval) | +1 happy, +4 culture (doubles), +5 tourism, 2 Great Engineer points | Medieval NWs |
| The Codex on the Flight of Birds | Flight 3 (Medieval/Renaissance) | +3 research, +3 culture (doubles), +25 percent great-people rate, +8 education, 2 GE points | Republic of Letters NW |
| The Flyer's Wing Cloth | Flight 5 (Nanotech) | +10 percent production, +1 trade route, +10 research, +10 culture, 3 GE points | Computer Center NW, Museum of Flight NW |
| **The Library of Sol** (crown) | Library 6 (Stellar) | empire: +5 percent research and culture in every city, +10 percent great-people rate everywhere; city: +3 happy, +60 research, +40 culture, +60 education, 4 GS points | Encyclopedia Galactica WW, Noosphere NW, Newton's Cenotaph WW |
| **The Eye of Sol** (crown) | Stars 6 (Stellar) | empire: +15 percent great-people rate everywhere; city: +2 happy, +100 research, +30 culture, +20 percent research, +3 line of sight, +30 education, 4 GS points | Heliopause Beacon WW, Newton's Cenotaph WW |
| **The Wings of Sol** (crown) | Flight 6 (Transhuman) | empire: +2 happy and +2 trade routes in every city; city: +2 happy, +2 trade routes, +40 gold, +40 culture, +20 tourism, 4 GE points | The Clarke Ring WW, The Lagrange Concord WW |

**Crowns are `bNeverCapture` (deviation from the guide's iConquestProb 100, on purpose).** The guide requires that
every choice of the last chapter grants the crown AND that every trigger has a choice that can never be refused (rule
9). `CvCity::canApplyEvent` refuses a building grant only when the city already has it. With `iConquestProb 100` a
player who captured another civilization's crown city could see its own last chapter pick exactly that city: all three
choices refused, the popup never opens, the -1 trigger re-fires and leaks trigger data every turn - and that player would
end up with two copies of empire-wide effects. `bNeverCapture` (proved in `acquireCity`: such a building never passes to
a new owner by conquest, trade or culture flip) makes both impossible: a crown exists only in the city its own last
chapter picked, and is lost with that city. Relics keep `iConquestProb 100`; their chapters always have two other
choices. The three crown strategy texts tell the player so, in SB's words: "It can never be captured: if its city
falls, the crown is lost." (review finding 8; both checkers require the sentence on crowns and forbid it on relics).

MapCategoryTypes: Earth, plus the space categories of the goal list for the crowns and the Mars relic. The DLL does not
test map categories for a granted building (only `isValidBuildingLocation`, used for construction and free buildings);
the categories are informative.

## Subjects, sources and overlaps

Checked against the live GameText (incl. modules), rounds 1-4 and the staged SB / SR files. Existing items are named in
the texts, never reused as names: Library of Nineveh, The Great Library, House of Wisdom, Ho Trai Library, National
Archives, Gutenberg's Press, The Encyclopedie, Internet Archive, Encyclopedia Galactica; Nebra Sky Disc, Uraniborg,
Copernicus' Observatory, Mount Wilson Observatory, Arecibo, James Webb, Hubble Space Telescope (project); Kitty Hawk,
Montgolfier Workshop, Leonardo's Workshop, Museum of Flight. Great-person names already in the mod (Ulugh Beg, Galileo
Galilei, Henrietta Swan Leavitt, Edwin Hubble, Hunayn ibn Ishaq, Orville and Wilbur Wright) appear only in story text.
SR subjects appear only in one sentence each (the 1783 balloons, the Wrights, Armstrong carrying the Flyer's cloth to the
Moon); SB's Eratosthenes, maps and healing are not used (Galen appears only as the source of the Alexandria story).
SB's crowns share the "... of Sol" naming; its Map crown shows a clay tablet behind glass, so the Library of Sol uses the
Herculaneum scroll (first word read in 2023) instead. No popup retells the story of a round-1 wonder any more (review
finding 7): Stars 1 told the Nebra Sky Disc and Library 4 told Gutenberg's Press and the Encyclopedie almost as their
pedias do; Stars 1 now tells the Pleiades as the farmers' calendar and Library 4 what cheap print did to its readers,
and the three wonders are extra entries of those goal lists instead. SR's invented Sol race "first vessel on Titan's
methane seas" shares Titan as a setting with Flight chapter 6 (flight in Titan's air, not sailing); the chapter-6 picture brief shows
Titan's dune fields rather than its seas so the two paintings stay distinct. Confirmed with author-SR and author-SB
(2026-11-12): no subject or name of theirs is a chapter or building here.

Legends are told as legends ("the story goes", "is said to", "they say", "al-Maqqari tells"): Smith running about the
room, al-Mamun paying Hunayn the weight of his books, the Tigris running black with ink, Mozi's and Lu Ban's wooden
birds, Ibn Firnas' flight. Sources behind the facts: Ashurbanipal's inscriptions and colophons; Galen, commentary on
Hippocrates' Epidemics III; al-Khwarizmi's al-Jabr (about 820); cheap print after Gutenberg (chapmen's ballads,
almanacs and chapbooks; Bernard Capp's estimate of about 400,000 English almanacs a year in the 1660s; the German
"Lesesucht" or reading-mania debate of the late eighteenth century); Michael Hart, 4 July 1971 (Project Gutenberg's own
history); Hesiod, Works and Days (about 700 BC: harvest at the Pleiades' rising, ploughing at their setting); Orlove,
Chiang and Cane, Nature 403 (2000), on Andean farmers who read the June Pleiades before planting potatoes and why it
works (high thin cloud in El Nino years, which bring drought to the altiplano); Hipparchus and the 2022 announcement
from the Codex Climaci Rescriptus palimpsest (attribution disputed since 2024, said so in the pedia); Ulugh Beg's college (about 1420) and observatory (about 1424-29), Vyatkin's 1908
excavation; Sidereus Nuncius (13 March 1610, 550 copies); Leavitt (1912), Hubble's plate H335H of 5-6 October 1923
marked VAR!, the 1929 law; the Event Horizon Telescope (data 2017, image shown 2019); Han Feizi and Mozi on the wooden
birds; Ibn Firnas in the eleventh-century chronicle al-Muqtabis II (attributed to Ibn Hayyan) and in al-Maqqari; the
Codex on the Flight of Birds (Turin, whole again after 1920; Cardano, 1550, says Leonardo tried to fly); Cayley 1853 (who
rode is uncertain), Lilienthal 1891-96, Orville Wright's twelve seconds on 17 December 1903, Bleriot 1909; the Flyer's
original fabric (kept by the Wright family when Orville re-covered the aeroplane in 1916 and 1926-27; the Apollo 11
pieces came from the family, Ingenuity's swatch from Carillon Historical Park, fitted before the July 2020 launch);
Ingenuity (19 April 2021, 72 flights, Wright Brothers Field); Titan's air and gravity. The coordinator's web fact check
(`staging\review_parts\R5_facts_SA.md`) confirmed or corrected every claim of the version it checked; see "Fact check
applied" below. The two popups rewritten after the review (Stars 1, Library 4) were re-checked afterwards (0 MAJOR,
1 optional MINOR, applied as row R1).

## Things I am not sure about

* **Goal difficulty is calibrated by judgement, not by a game.** Populations 6 / 8 / 10 / 12 / 20 / 25 / 40, three
  religions in one Medieval city, a happiness margin of three in a Classical city. Four empire chapters ask for two
  copies (Stars 1 and 3, Library 4, Flight 4): a one-city game cannot finish them.
* **Crowns `bNeverCapture`** - see above; if the coordinator prefers capturable crowns, the last chapter would need a
  choice that grants no crown (and the guide's "all choices grant the crown" rule would have to change).
* **The user's running game is in the Transhuman era, not the Ancient era** (corrected 2026-11-12, review finding 1).
  "Ancient" in the bench log of their save is `CvGame::getCurrentEra`, the average over all players including the NPC
  slots; the player's own research front is column 111 (Artificial Photosynthesis). Every tech of chapters 1-5
  (highest: Planetary Colonization x102) is behind it, and every population asked for (6-40) is far below their
  average city of 69. So in their current game the three openings fire on the first turn after install and chapters
  1-5 of every saga follow one per turn (the player answers each popup in their turn; the next chapter is tested on
  the next turn): all of chapters 1-5, with their relics, great people and golden ages, arrive within about six turns
  of install - together with SB's three sagas and SR's races, a burst of popups. What stays open there is the three
  finales: Flight 6 at Weightless Flight (x113, just ahead of their front), Library 6 at Data Archival (x129) and
  Stars 6 at Planet Scanning (x132). The paced experience, a chapter per age, belongs to a new game. The small AI
  civilizations (research fronts in columns 32-41) may run several early chapters in one turn: an AI applies its
  choice at once, and the next chapter trigger is tested later in the same `doEvents` pass.
* **City chapters without a relic** (Flight 1) bind the next quest to their city; the guide prefers empire goals there,
  but a happiness margin can only be tested for a city. Losing that city early ends the Flight saga.
* **Horizons wonders of other batches in goal lists**: since the review, three round-1 wonders are extra entries
  (Nebra Sky Disc in Stars 1, Gutenberg's Press and The Encyclopedie in Library 4), so SA validates only together with
  HA and HR (or the whole tree): `hz_refs.json` predates the Horizons install, and SA alone reports the three as
  unknown buildings. Mount Wilson, Arecibo, Great Observatories Program, Mundaneum, House of Tablets and Shearwater
  Glider Roost would be good extra entries too and can be added the same way; I left them out because nobody asked and
  every one adds a cross-batch dependency.
* **The rewritten Stars 1 and Library 4 popups** were re-checked by the coordinator (`R5_facts_SA.md`, "Re-check of
  the rewritten popups"): Hesiod's rule, the Andean forecast, the 2000 study, Capp's almanac estimate and the German
  reading mania are correct and correctly hedged; the one optional MINOR row is applied (R1 below).
* **Picture `hz_sa_stars_c1`** was painted first (2026-11-12 15:42) from the old brief, a Bronze Age smith holding up the
  Nebra disc; the coordinator has since repainted it from the new Pleiades brief. No other picture changed: Library 4's
  print shop and Flight 2's leap from a height still fit their popups.
* **Facts I had flagged as unsure** were settled by the coordinator's fact check: the Nebra date hedge (that popup has
  since been rewritten), Hipparchus' "some 850 stars", the Cordoba bridge (2011), Leonardo's "great swan" line (in the Codex itself), Hart's "hundred or so"
  users and "purple" (October 2023) are all correct; Cayley's passenger is now hedged ("a man, by tradition his
  coachman"). Still open in the scholarship, and said so in the text: whether the 2022 palimpsest passage really comes
  from Hipparchus' catalogue.
* **Quest-log line in the opening popup**: quest 1's Description is also the only button of the opening popup, so the
  button shows title and goal on two lines - the base game's own quests do the same.
* **Missing pictures**: as in earlier rounds, the 21 event pictures and 12 icons must be painted before the module is
  switched on.

## Fact check applied (2026-11-12)

Source: `staging\review_parts\R5_facts_SA.md` (3 MAJOR, 20 MINOR). Every row was applied in `gen_sa.py` with the
fact check's corrected wording (ASCII, no percent sign, no angle brackets or ampersands), then the files were
regenerated, `verify_sa.py` and both validator runs repeated.

| Row | Text key | Rating | What I did |
|---|---|---|---|
| 1 | EVENT_HZ_SA_LIBRARY_C2_1 | MINOR | dropped "for life": "Give the scholars free meals and a salary, as Alexandria did." |
| 2 | EVENT_TRIGGER_HZ_SA_LIBRARY_C5_1 | MINOR | "It is often called the first electronic book, and it was the beginning of ..." (relic name kept) |
| 3 | EVENT_TRIGGER_HZ_SA_LIBRARY_C6_1 | MINOR | "Many of the great libraries of history were lost in the end." |
| 4 | EVENT_TRIGGER_HZ_SA_STARS_C1_1 | MINOR | "it is thought to be the oldest concrete picture of the sky known anywhere" |
| 5 | EVENT_TRIGGER_HZ_SA_STARS_C2_1 | MINOR | "he found that Spica and other bright stars had shifted by about two degrees" |
| 6 | EVENT_TRIGGER_HZ_SA_STARS_C3_1 | MINOR | college "in the city around 1420", observatory "a few years later" on the hill |
| 7 | EVENT_TRIGGER_HZ_SA_STARS_C3_1 | MINOR | "catalogued about a thousand stars" |
| 8 | EVENT_TRIGGER_HZ_SA_STARS_C6_1 | MINOR | "In 2019 astronomers showed the first picture of the shadow of a black hole, made with that trick by ..." |
| 9 | EVENT_TRIGGER_HZ_SA_FLIGHT_C4_1 | MINOR | "carried a man, by tradition his coachman, across a valley in Yorkshire" |
| 10 | EVENT_TRIGGER_HZ_SA_FLIGHT_C4_1 | MINOR | "near Kitty Hawk, Orville Wright stayed aloft for twelve seconds in the powered aeroplane that he and his brother Wilbur had built" |
| 11 | BUILDING_HZ_BOOK_OF_ALJABR_PEDIA | MINOR | "the book that spread the Indian numerals ... through the Arabic-speaking world and on to Europe" |
| 12 | BUILDING_HZ_FIRST_EBOOK_PEDIA | MINOR | "For many years it grew very slowly: its tenth book was finished only in 1989." |
| 13 | BUILDING_HZ_LIBRARY_OF_SOL_PEDIA | MINOR | "Many great libraries before it were lost:" |
| 14 | BUILDING_HZ_HIPPARCHUS_CATALOGUE_PEDIA | MINOR | "the first comprehensive catalogue of the stars in the Greek world" |
| 15 | BUILDING_HZ_HIPPARCHUS_CATALOGUE_PEDIA | MINOR | 2022 find now "announced", the parchment "probably" from St Catherine's, "the outermost stars of the Northern Crown", plus "Other scholars have since questioned whether the passage really comes from his catalogue." |
| 16 | BUILDING_HZ_EYE_OF_SOL_PEDIA | **MAJOR** | "Astronomers have long known that the sharpness of a telescope depends on its width, and in the twentieth century they learned to combine several telescopes far apart ..." |
| 17 | BUILDING_HZ_EYE_OF_SOL_PEDIA | MINOR | "they photographed the shadow of a black hole, a picture first shown in 2019" |
| 18 | BUILDING_HZ_WINGS_OF_IBN_FIRNAS_PEDIA | MINOR | "who was born in Ronda about 810 and died in Cordoba in 887" |
| 19 | BUILDING_HZ_WINGS_OF_IBN_FIRNAS_PEDIA | **MAJOR** | "His most famous exploit is first told in an eleventh-century chronicle of Cordoba; the historian al-Maqqari, writing in the seventeenth century from older sources, gives the best-known version:" (the popup, which only says what al-Maqqari tells, is unchanged) |
| 20 | BUILDING_HZ_CODEX_ON_FLIGHT_PEDIA | MINOR | "No reliable record shows that the flight ever took place." |
| 21 | BUILDING_HZ_CODEX_ON_FLIGHT_PEDIA | MINOR | "Stolen and broken up in the nineteenth century, the notebook was made whole again after 1920 and is kept today in the Royal Library of Turin." |
| 22 | BUILDING_HZ_FLYER_WING_CLOTH_PEDIA | **MAJOR** | "When Orville Wright re-covered the Flyer for exhibition, the Wright family kept pieces of its original fabric, and some of them have travelled very far." |
| 23 | BUILDING_HZ_FLYER_WING_CLOTH_PEDIA | MINOR | "In 2021 a scrap no bigger than a postage stamp, fixed under the solar panel of Ingenuity, flew on Mars with the little helicopter that made the first powered flight there, ..." |

All texts still pass the batch's own text rules (popups 61-92 words, pedias 117-141 words, quest lines unchanged).
"Pay translators of every faith a salary for life" (LIBRARY_C3_2) is the player's own instruction, not a historical
claim, and was not part of the fact check; it is unchanged.

Re-check of the two popups rewritten after the review (same file, section "Re-check of the rewritten popups": 0 MAJOR,
1 MINOR, optional, applied):

| Row | Text key | Rating | What I did |
|---|---|---|---|
| R1 | EVENT_TRIGGER_HZ_SA_LIBRARY_C4_1 | MINOR (optional) | the universities added to the list after "only": "Before the press, books were copied by hand, and only the Church, the universities, princes and the rich could own many." (popup 95 words) |

## Review fixes applied (2026-11-12)

Source: `staging\review_parts\R5_review.md` (findings 1, 5, 7, 8 and notes 6, 7, 9 concern SA). All changes are in
`gen_sa.py`; the files were regenerated and every check below repeated. Counts are unchanged (21 triggers, 72 events,
12 buildings, 165 text keys, 33 picture rows).

| Review item | What I did |
|---|---|
| Finding 1 (premise) | "Things I am not sure about" now says the user's game is in the Transhuman era and what that means: chapters 1-5 of every saga within about six turns of install, only the three finales stay open. |
| Finding 5 (picked city + plot) | Flight 2 lost its hill condition (`iNumPlotsRequired`, `bOwnPlot`, `iPlotType` gone, `bShowPlot 0` added); quest line now "... a city of at least 8 citizens with a Glassblower's Workshop (the glassware factories and districts that replace it count too)". The popup's "crowd the hillside" became "gather on the heights" so it no longer hints at a hill. No SA trigger has a plot condition now. |
| Finding 7 (round-1 wonders retold) | Stars 1 is now "When the Pleiades Rise": Hesiod's farmers' rule and the Andean farmers' June forecast (with the 2000 study); new picture brief; choice 3 "Celebrate each harvest with a feast the whole land will remember." Library 4 "The Printed Page" now tells what cheap print did to readers: pedlars, almanacs (about 400,000 a year in 1660s England, by one estimate), more readers, the German reading mania. The round-1 wonders are extra goal entries instead: `BUILDING_HZ_NEBRA_SKY_DISC` (Stars 1), `BUILDING_HZ_GUTENBERGS_PRESS` and `BUILDING_HZ_ENCYCLOPEDIE` (Library 4), named in the quest lines. Fact-check row 4 (the Nebra sentence) no longer applies. |
| Finding 8 (crown rules) | The three crown strategy texts end with SB's sentence "It can never be captured: if its city falls, the crown is lost." |
| Note 6 (quest lines shorter than the lists) | Stars 2 and 4 now name the Planetarium and Astronomical Database, Stars 6 the Ephemeris Reconciliation Observatory, Flight 5 the Wireless Space Launch and "a spaceport or launch site in space"; Stars 1 dropped "watched from two places" (two buildings in one city also count) and says "in all". |
| Note 7 (titles that are live wonders) | Library 3 "The House of Wisdom" keeps its title; `BUILDING_HOUSE_OF_WISDOM` (core World Wonder, Theology x42, obsolete at Scientific Method x55, no successors) is an extra entry, and the quest line says "(the House of Wisdom also counts)". |
| Note 9 (style) | Quest lines read "The Library (3 of 6): The House of Wisdom[PARAGRAPH:1]..." like SB's; fail texts "The city that carried the saga of the Library has been lost to us, and the saga ends there."; follow-up notices "The saga of the Library continues in your quest log: <title>." |

New guards: `gen_sa.py` checks that every World Wonder in a goal list is named in its quest line and that only crowns
carry the capture sentence; `verify_sa.py` checks the "(k of n)" numbering and one saga name per saga, SB's fail
wording, the capture sentence on crowns (and its absence on relics); `test_verify_sa.py` plants three more defects
(18 in all) to prove those checks fire.

**After the install of round 5 (SA's four files are in the live mod since 2026-11-12 15:48):** the checkers treat SA's own
installed copy as SA, not as a collision. `verify_sa.py` reads the live text keys from every live GameText file except
`Assets\XML\GameText\Modules\Horizons\Horizons_SA_CIV4GameText.xml` (with the model's own parser); `gen_sa.py` no longer
counts a building defined in the live `Horizons_SA_CIV4BuildingInfos.xml` or SA's own name keys as taken.
`survey_sa.py` was rerun against the live mod with round 5 installed (`sa_model.pickle` refreshed; the self-check is
still OK). A 19th planted defect (a key of another live file added to SA's text) proves the live-key check still
fires. The installed copy differs from staging only by row R1's sentence: re-copy `Horizons_SA_CIV4GameText.xml`.

## Validator

```
(after re-check row R1, with round 5 installed in the live mod)
python HZ\staging\SA\_work\gen_sa.py          -> self-check OK
python HZ\staging\SA\_work\verify_sa.py       -> verify_sa: all checks passed
python HZ\staging\SA\_work\test_verify_sa.py <scratch>   -> 19 planted defects, 19 reported; real batch passes

python HZ\tools\hz_validate.py HZ\staging\SA
  files: 4 ... new buildings: 12; events: 72; triggers: 21; text keys: 165
  ERRORS: 3   WARNINGS: 12      (the 3 errors: "unknown building" BUILDING_HZ_NEBRA_SKY_DISC, _GUTENBERGS_PRESS,
                                 _ENCYCLOPEDIE - round-1 wonders, expected when SA is validated alone)

python HZ\tools\hz_validate.py HZ\staging\SA HZ\staging\HA HZ\staging\HR
  files: 8 ... new buildings: 48 (WW 31, regular 17); events: 72; triggers: 21; text keys: 273
  ERRORS: 0   WARNINGS: 12      (the 12 event-only buildings have no PrereqTech, by design, as QZ's memorials)

python HZ\tools\hz_validate.py HZ\staging      (whole tree, after row R1)
  files: 120 ... new buildings: 372; events: 703; triggers: 225; text keys: 3126
  ERRORS: 0   WARNINGS: 44      (2 known LD leader-name warnings + 42 "no PrereqTech": QZ 4, SA 12, SB 12, SR 14)
```

`hz_validate.py` walks every folder, `_work` included: a first whole-tree run happened to catch author-SR's temporary
mutation-test copy (`staging\SR\_work\_mut\13\`, since removed) and reported 3,920 "Type defined twice" errors, none
of them SA's. The same run over the 83 batch content folders without `_work` gave the result above, and so did the
plain run once the copy was gone. SA's own mutation copy lives in a scratch folder outside the tree.
