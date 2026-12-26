# Batch QC - Cabinets of curiosity (round 4 "Curiosities")

12 new buildings: 8 World Wonders, 3 ordinary buildings, 1 set National Wonder. New files only; nothing existing is
edited, no core-file change is needed.

| file | content |
|---|---|
| `Modules\Horizons\Horizons_QC_CIV4BuildingInfos.xml` | 12 `BUILDING_HZ_*` entries |
| `XML\GameText\Modules\Horizons\Horizons_QC_CIV4GameText.xml` | 36 keys (name, `_PEDIA`, `_STRATEGY`) |
| `art_requests_QC.tsv` | header + 21 rows: icon + splash for the 8 WW and the NW, icon only for the 3 ordinary buildings |
| `_work\gen_qc.py` | generator: all three files come from its one table - edit there, then `python gen_qc.py` (it also checks ASCII, banned characters, pedia 90-160 words, strategy without digits and at most two sentences, costs from the cost table, and the set rules below) |
| `_work\val_batch.txt`, `_work\val_tree.txt` | last validator output, batch alone and whole tree |
| `_work\env.py`, `paths.py`, `techs.py`, `list_staged.py` | read-only helpers used for the envelope survey (live entries by tag / era, live tag paths, tech columns, all staged Horizons buildings) |

## Validator

Batch alone (`python tools\hz_validate.py staging\QC`): `new buildings: 12 (WW 8, NW 1, regular 3) ... text keys: 36` /
**`ERRORS: 0   WARNINGS: 0`**.

Whole tree (`python tools\hz_validate.py staging`, 2026-11-12, with QA QH QZ staged by their authors): `new buildings:
322 (WW 161, NW 28, regular 133); events: 486; triggers: 155; text keys: 2459` / **`ERRORS: 0   WARNINGS: 6`** - two LD
leader-name notes (old) and four `no <PrereqTech>` on QZ's event-only memorial buildings; none in QC. No name clashes with
the base mod, rounds 1-3 or the staged round-4 batches.

## What was made

Costs are the validator's cost table (WW x6, NW x2, regular x1 of the tech column's base). All Earth-only, `iHurryCostModifier`
100; WW carry `iConquestProb` 100 and `bNukeImmune`; the NW `bNeverCapture`. Culture wonders carry the live
`CommerceChangeDoubleTimes` 1000 (culture doubles after 1000 game years). Commerce order gold / research / culture / espionage.

| name | class | era, tech (x) | cost | effect (one line) | gate | obsolete |
|---|---|---|---|---|---|---|
| Makapansgat Pebble | WW | Prehistoric, Gathering (2) | 90 | +1 happiness, +1 culture, +1 sight ("the pebble keeps watch") | city on a river or the coast (`bWater`+`bRiver`, the live Raft Landing shape) | Sculpture (26) |
| Phaistos Disc | WW | Ancient, Ideograms (20) | 708 | every Scientist (and settled Great Scientist) in the empire +1 culture; +3 culture, artist point 1, tourism 3 | Tablet Maker or its successor Antique Shop (as Library of Nineveh) | Universal Translator (108) |
| Ennigaldi-Nanna's Museum | WW | Ancient, Heritage (23) | 834 | +4 culture, 1 free Scientist (the curator), scientist point 1, education 10, tourism 4 | Stele, Funerary Services or High-Tech Cultural Enrichment (the Stele chain) | never |
| Hero's Automaton Theatre | WW | Classical, Ancient Machinery (34) | 1350 | +1 happiness in every city with a Puppet Theater, +1 with a Theatre (empire-wide); +3 culture, engineer points 2, tourism 4 | Puppet Theater or Theatre in the city | Motion Pictures (69) |
| Voynich Manuscript | WW | Medieval, Alchemy (44) | 1920 | +25 percent Great People rate in the city, Great Spy points 2, +2 research, +4 culture, education 10, tourism 5 | Library in the city | never (set anchor) |
| Museum Wormianum | WW | Renaissance, Critical Thought (54) | 2730 | +4 research, +4 culture, 2 Scientist posts, scientist points 2, education 15, tourism 4; +2 culture while the city has Ivory, +2 with Whale | Cabinet of Curiosities in the city | never (set anchor) |
| Kempelen's Chess Turk | WW | Renaissance, Enlightenment (56) | 2970 | 1 free Spy ("somebody is always inside"), +2 happiness, +4 culture, engineer points 2, tourism 6 | Watchmaker's Shop (or the Hypermarket that replaces it) | Computer Science (77) |
| Barnum's American Museum | WW | Industrial, Journalism (63) | 3930 | +8 gold, +4 culture, +2 happiness, merchant points 2, tourism 10; +1 happiness in every city with a Dime Museum (empire-wide) | Theatre in the city, city of 8+ to start building | never |
| Cabinet of Curiosities | ordinary | Renaissance, Humanism (51) | 410 | +2 culture, +1 happiness, education 3, tourism 1 | none | never |
| Dime Museum | ordinary | Industrial, Gas Lighting (64) | 680 | +2 gold, +1 culture, +1 happiness, tourism 2 | none | never |
| Escape Room | ordinary | Information, Online Community (90) | 2105 | +3 gold, +2 culture, +2 happiness, education 6 | none | never |
| The Kunstkammer | NW (set) | Renaissance, Enlightenment (56) | 990 | every Cabinet of Curiosities and every Museum in the empire +1 research +2 culture; host +4 culture, artist points 2, education 10, tourism 8 | own Voynich Manuscript + Museum Wormianum + Kempelen's Chess Turk; city of 7+ to start building | never |

Spread: Prehistoric 1, Ancient 2, Classical 1 (four of the eight wonders in the first three eras, which the player's
Ancient-era game will meet), Medieval 1, Renaissance 2 + set NW + Cabinet, Industrial 1 + Dime Museum, Information 1
(Escape Room). Mechanics vary on purpose: sight, empire-wide specialist commerce, a free specialist, empire-wide building
happiness, a city GP-rate modifier, bonus-dependent culture, a free Spy, gold, and an empire-wide building bonus.

### The jokes, for the guide writer (QG)

- Pebble: a natural "face" carried 3 million years ago -> it keeps watch (+1 sight); obsolete when sculptors can make faces.
- Phaistos Disc: nobody can read it, so scholars write about it instead (Scientists make culture); obsolete with the
  Universal Translator - the only thing that will ever read it.
- Ennigaldi: the earliest museum label known -> education and a free curator.
- Hero: puppets that pull their own strings make every puppet show and theatre better; retired by motion pictures.
- Voynich: draws every kind of genius (GP rate) and especially codebreakers (Great Spy points); never obsolete because
  nobody has read it yet.
- Museum Wormianum: Worm proved "unicorn horns" were narwhal tusks -> Ivory and Whales give culture ("the unicorns are
  optional").
- Chess Turk: a machine with a chess master hidden inside -> a free Spy in the city; obsolete with Computer Science, when
  real machines learn chess. Cartwright's power loom -> Great Engineer points.
- Barnum: the "To the Egress" sign -> gold; his imitators, the Dime Museums, get happier.
- Kunstkammer: the prince's chamber that swallowed other cabinets (Worm's whole museum went into the Danish royal
  Kunstkammer; Rudolf II is said to have bought the Voynich) lends its treasures to every local cabinet and museum.

## How the set wonder works

`BUILDING_HZ_KUNSTKAMMER` (`iMaxPlayerInstances` 1) carries `PrereqAmountBuildings` with the three World Wonders Voynich
Manuscript, Museum Wormianum and Kempelen's Chess Turk, `iNumBuildingNeeded` 1 each - the round-1 legacy-set shape (HL).
Facts it relies on (horizons-pack.md, REVIEW_LOG.md F8, DLL):

- The count is the owner's, empire-wide (`CvPlayer::canConstruct` / `getBuildingCount`): the three wonders may stand in
  any cities. World Wonders are exempt from world-size scaling, so it is 1 each on every map size.
- A member whose ObsoleteTech the builder's team knows is waived. The Chess Turk goes obsolete with Computer Science (77);
  the **Voynich Manuscript and the Museum Wormianum never go obsolete**, so the set always needs at least those two and
  can never become free for everyone. `gen_qc.py` stops if a set has no never-obsolete member.
- Completable: the NW unlocks at Enlightenment (56), the column of its latest member (the Turk, 56); no member goes obsolete
  before that (Turk at 77). Members unlock at 44, 54, 56.
- Requirements are checked at construction only; nothing is lost if a member is later captured or destroyed.
- Reward: `GlobalBuildingExtraCommerces` is player-wide (`CvCity::processBuilding` -> `owner.changeBuildingCommerceChange`,
  CvCity.cpp ~5125). Targets are this batch's Cabinet of Curiosities (never obsolete, never replaced) and the live Museum
  (never obsolete, never replaced), so the reward cannot die with a replaced building (the HL Megaliths lesson). It stacks
  with the live Rosetta Stone's Museum bonus (+3 research, +5 culture), which is a different wonder.

## Engine facts used (DLL source `engine\c2c\Sources`)

- `SpecialistCommerceChanges` is player-wide: `CvPlayer::processBuilding` -> `changeExtraSpecialistCommerce` (CvPlayer.cpp
  ~7612), applied per specialist in `CvCity::getExtraSpecialistCommerce` (CvCity.cpp 11672). Live users: House of Wisdom,
  Atomium, Bauhaus School (the path is used 5 times).
- `BuildingHappinessChanges` is player-wide: `CvPlayer::processBuilding` (7593) -> `changeExtraBuildingHappiness` (13653)
  updates every city that has the building. Live precedent: Baths of Caracalla (+1 per Bath House), Giverny, Yellowstone.
- `BonusCommercePercentChanges` is flat commerce in hundredths (200 = +2) while the city has the bonus (CvCity.cpp
  12219-12224). Ivory trades from Bone Working (8), Whale from Harpoon Making (15), both long before the Wormianum.
- `FreeSpecialistCounts` (CvCity 4764), `iGreatPeopleRateModifier` (4678) and `iLineOfSight` (4794) are city-local.
- `bWater` + `bRiver` together = coast (any water area, `iMinAreaSize` 0) OR river (`CvCity::isValidBuildingLocation`, 18295).
- Population gates are `ConstructCondition` / `Greater` on `ATTRIBUTE_POPULATION` (asked once at construction; allowed by
  the validator's ENGINE_OK list since round 3), not `iPrereqPopulation`, which switches a finished building off.
- Forward references inside the file are safe: `PrereqInCityBuildings` / `PrereqOrBuildings` / `PrereqAmountBuildings` /
  `BuildingHappinessChanges` / `GlobalBuildingExtraCommerces` are all read with delayed resolution (CvBuildingInfo.cpp 3075,
  3077, 3208, 3212; CvInfoUtil.h 432).
- In-city prerequisites need an ACTIVE building; every permanent gate is either never replaced (Library, Theatre, Cabinet
  of Curiosities) or lists its replacement chain (Stele -> Funerary Services -> High-Tech Cultural Enrichment; Tablet
  Maker -> Antique Shop; Watchmaker's Shop -> Hypermarket).

## Envelope (live content of the same era and class, `_work\env.py`)

- Prehistoric WW: culture 1-8, happiness 1-3; Divje Babe Flute (x4) +1 happiness +2 culture; Venus of Willendorf (x7) +1/+1;
  sight 1 on Tower of Jericho (WW).
- Ancient WW: Library of Nineveh (x20) research +7 percent and GP 2; Royal Game of Ur (x24) culture 3, tourism 3; Epic of
  Gilgamesh (x27) culture 6, education 5; free specialists 1-2 on 20+ Ancient/Classical WWs (Temple of Toth: 1 Scientist).
- Classical: Baths of Caracalla (x39) +1 happiness per Bath House; Theatre of Dionysus culture 6, education 10, tourism 6.
- GP-rate modifier on WWs 10-50 (Holy See Library x42: 25; The Royal Society x54: 20).
- Free Spy specialist: National Census, Reichstag, Bletchley Park.
- Ordinary Renaissance: Book Store / Art Gallery culture 1-2, happiness 1-2, education 2-5; Information-era entertainment
  happiness 1-4, culture 1-5, gold up to 5.

## Subject checks (no duplicates)

Checked against `survey\all_building_names.txt`, all live GameText and every staged batch (`_work\list_staged.py`):
- Live already: Antikythera Mechanism, Lascaux, Archimede's Workshop, Rosetta Stone, Louvre, Smithsonian Institution,
  Hermitage, Museum, Antique Shop, Magic Shop, Puppet Theater. None is redone. The Ishango bone appears only in a live tech
  pedia, the Kunstkamera of Peter the Great nowhere (it is told inside The Kunstkammer's pedia rather than made a wonder).
- Rounds 1-3 already have the Botanical Garden of Thutmose and the Naturalist's Specimen House (HA), so those were avoided;
  the Cabinet of Curiosities (culture / happiness / tourism) does not copy the Specimen House (research for gold) or the live
  Museum (research, scientist post).
- QG lists Ole Worm (Great Scientist) and Wolfgang von Kempelen (Great Engineer) as great-person names; the buildings are
  named Museum Wormianum and Kempelen's Chess Turk, so no display name repeats. No overlap with QA / QH / QZ subjects.
- "Mechanical Turk" is also the name of a current commercial web service, so the wonder is "Kempelen's Chess Turk" (the
  guide forbids brand names for items). "Escape Room" is the generic term; the trademark "Real Escape Game" is not used.

## Facts (checked 2026-11-12 against Wikipedia and the sources it cites; disputed details left out)

Makapansgat: 1925, Wilfred Eitzman (local teacher), dolomite cave in the Makapan Valley, jasperite 260 g / 8.3 cm, deposit
2.5-3 Ma with australopithecine bones, source 4.8 km (Oakley) or 32 km (Dart) away -> "kilometres"; Dart 1974; markings
natural (Bednarik 1998). Phaistos: 3 July 1908, Pernier, about 16 cm, 242 signs of 45 types, 61 groups, stamped; dating
disputed (1850-1600 BC to 14th century BC), so the text says "thousands of years before Gutenberg". Ennigaldi (corrected
after the fact-check, against Woolley's Excavations at Ur): half a dozen objects on one floor - a Kassite kudurru, a
fragment of a Shulgi statue, a clay foundation cone of a king of Larsa - and nearby ONE clay drum in Sumerian and
Babylonian copying old royal bricks "for the marvel of beholders", which Woolley called the earliest museum label known;
Nabonidus' "3,200 years" for Naram-Sin's deposit is out by about 1,500 (secondary sources). Hero: falling weight and cords on the axle, Dionysus with
wine and milk, dancing bacchantes, drums and cymbals, scene repeated, cart returns; "programmable" is Noel Sharkey's 2007
reading. Voynich: Arizona 2009, 1404-1438, about 240 pages; Baresch's 1639 letter to Kircher; Marci's letter (1665 or 1666,
hence "a later letter") with the Rudolf II / 600 ducats story; Voynich 1912; Newbold 1921 vs Manly; Friedman's groups; Kraus
gave it to Yale in 1969 after failing to sell it. Worm: 1638 dissertation, narwhal skull with tusk, died 1654 of plague
caught treating the sick, catalogue 1655 by his son, collection bought by Frederick III; Frederick III's throne of narwhal
tusk 1662-1671, presented as unicorn horn (Rosenborg). Turk: 1770 Schoenbrunn, shown over 84 years with long spells in
storage, Franklin (Paris 1783), Napoleon 1809 (told as a story), Poe 1836, Cartwright 1784, fire 5 July 1854, the last
owner's son (Silas Weir Mitchell) 1857. Barnum: bought 1841 on credit, 25 cents, 15 hours a day, up to 15,000 a day, Feejee
Mermaid rented from Moses Kimball at 12.50 dollars a week, "Dr. J. Griffin" played by Levi Lyman, one "To the Egress" sign
painted for a holiday crowd that would not leave (Barnum's own memoir), fires 1865 and 1868. Dime museums: heyday 1880s-90s,
Houdini worked their stages for years before vaudeville (the "Dime Museum Harry" nickname is fan lore, dropped), faded
after 1900. Cabinet: Pliny (NH 37.164) only reports the tongue stones falling from the sky during lunar eclipses and does
not believe it; Steno argued in 1667 that they were shark teeth. Escape rooms:
SCRAP, Kyoto, 2007 (most sources; one says 2008), inspired by online escape-the-room games. Kunstkammer: Rudolf II's
"unrivalled north of the Alps", Danish royal Kunstkammer (1650) took Worm's collection and was broken up in 1825 (National
Museum of Denmark), Peter's Kunstkamera 1714 with Seba (1716) and Ruysch (1717); the free coffee or vodka is told as a story.
Left out as unverified: the Babbage game against the Turk, a kayak in Worm's engraving, the exact contents of the Ur labels,
the Peter / Yaguzhinsky dialogue, Huber's closing year.

## Not sure / for the coordinator

1. **Phaistos Disc lasts until x108.** Its Scientist culture is empire-wide; late-game scientist counts can be large. It is
   +1 culture per Scientist and nothing else scales, so I judged it fine, but it is the longest-lived effect in the batch.
2. **Makapansgat Pebble's +1 sight** is a joke effect; harmless, but some players may find it odd until they read the pedia.
3. **Hero's Automaton Theatre gate.** The Puppet Theater needs Cloth and Wood (continuous) and the Theatre comes at Drama
   (39, after the wonder's 34); a city without Cloth has to wait for a Theatre.
4. **Kempelen's Chess Turk name.** Chosen to avoid the commercial "Mechanical Turk"; if the coordinator prefers the famous
   name, change `name` in `gen_qc.py` (Types stay). The figure's Ottoman costume is described plainly; the art note asks for
   a dignified mannequin, not a caricature.
5. **The Kunstkammer reward** stacks with the live Rosetta Stone on Museums (Museum +4 research +7 culture with both).
   Within the live range, but noted.
6. **Barnum's "To the Egress" sign** comes from Barnum's own memoir and is told as such ("Barnum later wrote").
9. **Fact-check of 2026-11-12 applied** (coordinator's helper, sources checked): Pliny only reported the tongue stones;
   Ennigaldi's find was half a dozen objects and one bilingual label; the Turk spent long spells in storage; Barnum bought
   on credit and painted one Egress sign for a holiday crowd; Houdini's nickname dropped; the narwhal throne came
   1662-71; Eitzman / Dart sentence split; Voynich plants "nobody has convincingly identified". The Ennigaldi splash
   request in `art_requests_QC.tsv` was corrected to match (one label, no snake on the boundary stone).
7. **Escape Room date**: most sources say 2007 in Kyoto, one says 2008; the pedia says 2007.
8. Not tested in the game (no launch allowed): AI interest in the set, and the help text for `SpecialistCommerceChanges`
   on a wonder this early (the tag is live on House of Wisdom, so the help line exists).
